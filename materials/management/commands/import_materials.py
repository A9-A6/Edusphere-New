
from pathlib import Path
from zipfile import ZipFile, BadZipFile

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.core.files.base import ContentFile
from django.contrib.auth.models import User
from django.utils.text import slugify

from universities.models import University
from subjects.models import Subject
from materials.models import Material


# University configurations
UNIVERSITIES = {
    "ADNSU": {
        "name": "Azerbaijan State Oil and Industry University",
        "zip": "ADNSU.zip",
        "prefix": "ADNSU_",
    },
    "ADA": {
        "name": "ADA University",
        "zip": "ADA.zip",
        "prefix": "ADA_",
    },
    "UNEC": {
        "name": "Azerbaijan State University of Economics",
        "zip": "UNEC.zip",
        "prefix": "UNEC_",
    },
    "BSU": {
        "name": "Baku State University",
        "zip": "BSU.zip",
        "prefix": "BSU_",
    },
}


class Command(BaseCommand):

    help = "Import university PDF materials from ZIP archives"

    def add_arguments(self, parser):

        parser.add_argument(
            "--commit",
            action="store_true",
            help="Save PDF materials to the database"
        )

        parser.add_argument(
            "--admin-id",
            type=int,
            default=21,
            help="User ID assigned as uploaded_by"
        )

    def handle(self, *args, **options):

        commit = options["commit"]
        admin_id = options["admin_id"]

        zip_dir = Path(settings.BASE_DIR) / "import_zips"

        # Check ZIP directory
        if not zip_dir.is_dir():
            raise CommandError(
                f"ZIP folder not found: {zip_dir}"
            )

        # Check admin user
        try:
            uploader = User.objects.get(pk=admin_id)

        except User.DoesNotExist:
            raise CommandError(
                f"User with ID {admin_id} does not exist"
            )

        if not uploader.is_superuser:
            raise CommandError(
                f"User {uploader.username} is not a superuser"
            )

        total_new = 0
        total_updated = 0
        total_skipped = 0
        total_subjects = 0

        if commit:
            self.stdout.write(
                self.style.WARNING(
                    "IMPORT MODE - DATABASE WILL BE MODIFIED"
                )
            )
        else:
            self.stdout.write(
                self.style.SUCCESS(
                    "DRY RUN MODE - NO DATABASE CHANGES"
                )
            )

        # Process each university
        for code, config in UNIVERSITIES.items():

            self.stdout.write("\n" + "=" * 55)

            self.stdout.write(
                self.style.HTTP_INFO(
                    f"University: {config['name']}"
                )
            )

            university = University.objects.filter(
                name=config["name"]
            ).first()

            if university is None:
                raise CommandError(
                    f"University not found: {config['name']}"
                )

            zip_path = zip_dir / config["zip"]

            if not zip_path.is_file():
                raise CommandError(
                    f"ZIP file not found: {zip_path}"
                )

            # Open ZIP archive
            try:
                archive = ZipFile(zip_path, "r")

            except BadZipFile:
                raise CommandError(
                    f"Invalid ZIP archive: {zip_path}"
                )

            with archive:

                bad_file = archive.testzip()

                if bad_file:
                    raise CommandError(
                        f"Corrupted file inside ZIP: {bad_file}"
                    )

                pdf_files = [
                    info for info in archive.infolist()
                    if not info.is_dir()
                    and info.filename.lower().endswith(".pdf")
                    and not Path(info.filename).name.startswith("._")
                ]

                self.stdout.write(
                    f"PDF files found: {len(pdf_files)}"
                )

                for info in pdf_files:

                    filename = Path(info.filename).name
                    stem = Path(filename).stem

                    # Check filename prefix
                    if not stem.startswith(config["prefix"]):

                        self.stdout.write(
                            self.style.WARNING(
                                f"SKIPPED - Unexpected filename: {filename}"
                            )
                        )

                        total_skipped += 1
                        continue

                    # Extract subject name
                    title_part = stem[len(config["prefix"]):]

                    if title_part.endswith("_50_Pages"):

                        title_part = title_part[
                            :-len("_50_Pages")
                        ]

                    title = title_part.replace(
                        "_", " "
                    ).strip()

                    if not title:

                        total_skipped += 1
                        continue

                    # Read and validate PDF
                    pdf_bytes = archive.read(info)

                    if not pdf_bytes.startswith(b"%PDF"):

                        self.stdout.write(
                            self.style.WARNING(
                                f"INVALID PDF: {filename}"
                            )
                        )

                        total_skipped += 1
                        continue

                    # Find existing subject
                    subject = Subject.objects.filter(
                        university=university,
                        name__iexact=title
                    ).first()

                    # Find existing material
                    existing_material = None

                    if subject:

                        existing_material = Material.objects.filter(
                            subject=subject,
                            title__iexact=title
                        ).first()

                    # Avoid duplicate PDFs
                    if (
                        existing_material
                        and existing_material.file
                    ):

                        self.stdout.write(
                            f"SKIPPED - Already exists: {title}"
                        )

                        total_skipped += 1
                        continue

                    if not commit:

                        if subject is None:
                            action = "NEW SUBJECT + MATERIAL"

                        elif existing_material:
                            action = "ATTACH PDF TO EXISTING MATERIAL"

                        else:
                            action = "NEW MATERIAL"

                        self.stdout.write(
                            f"PREVIEW: {title} [{action}]"
                        )

                        continue

                    # Create subject if necessary
                    if subject is None:

                        subject = Subject.objects.create(
                            university=university,
                            name=title
                        )

                        total_subjects += 1

                        self.stdout.write(
                            f"CREATED SUBJECT: {title}"
                        )

                    # Create or update material
                    if existing_material:

                        material = existing_material

                        total_updated += 1

                        action = "UPDATED"

                    else:

                        material = Material(
                            title=title,
                            material_type="PDF",
                            description=(
                                f"English-language study material "
                                f"for {title}."
                            ),
                            language="EN",
                            subject=subject,
                            uploaded_by=uploader,
                            is_approved=True
                        )

                        total_new += 1

                        action = "CREATED"

                    material.material_type = "PDF"
                    material.language = "EN"
                    material.is_approved = True

                    if not material.description:

                        material.description = (
                            f"English-language study material "
                            f"for {title}."
                        )

                    # upload_to='materials/' already adds this prefix.
                    # Therefore only university/title go here.
                    folder = slugify(code)

                    file_path = (
                        f"{folder}/{slugify(title)}.pdf"
                    )

                    # Save PDF to MEDIA_ROOT/materials/
                    material.file.save(
                        file_path,
                        ContentFile(pdf_bytes),
                        save=True
                    )

                    self.stdout.write(
                        self.style.SUCCESS(
                            f"{action}: {title}"
                        )
                    )

        # Final report
        self.stdout.write("\n" + "=" * 55)

        self.stdout.write(
            self.style.SUCCESS(
                "PROCESS FINISHED"
            )
        )

        self.stdout.write(
            f"New materials: {total_new}"
        )

        self.stdout.write(
            f"Updated materials: {total_updated}"
        )

        self.stdout.write(
            f"New subjects: {total_subjects}"
        )

        self.stdout.write(
            f"Skipped files: {total_skipped}"
        )

        if not commit:

            self.stdout.write(
                self.style.WARNING(
                    "\nDRY RUN COMPLETE."
                    "\nNo database changes were made."
                    "\nReview the results before using --commit."
                )
            )
