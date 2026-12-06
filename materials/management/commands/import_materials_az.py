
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


# ZIP filename: (existing English subject name, Azerbaijani material title)
SUBJECT_MAP = {
    "ADNSU": {
        "01_Davranis_Iqtisadiyyati.pdf": (
            "Behavioral Economics", "Davranış İqtisadiyyatı"
        ),
        "02_Biznes_Informatikasi.pdf": (
            "Business Informatics", "Biznes İnformatikası"
        ),
        "03_Komputer_Sebekeleri.pdf": (
            "Computer Networks", "Kompüter Şəbəkələri"
        ),
        "04_Veredilenler_Strukturlari_ve_Alqoritmler.pdf": (
            "Data Structures and Algorithms",
            "Verilənlər Strukturları və Alqoritmlər"
        ),
        "05_Informasiya_Tehlukesizliyi.pdf": (
            "Information Security", "İnformasiya Təhlükəsizliyi"
        ),
        "06_Proqramlasdirma_Giris.pdf": (
            "Introduction to Programming", "Proqramlaşdırmaya Giriş"
        ),
        "07_IT_Layihelerinin_Idare_Edilmesi.pdf": (
            "IT Project Management", "İT Layihələrinin İdarə Edilməsi"
        ),
        "08_Emeliyyat_Sistemleri.pdf": (
            "Operating Systems", "Əməliyyat Sistemləri"
        ),
        "09_Idareetme_Prinsipleri.pdf": (
            "Principles of Management", "İdarəetmə Prinsipləri"
        ),
        "10_Veb_Proqramlasdirma.pdf": (
            "Web Programming", "Veb Proqramlaşdırma"
        ),
        "11_Proqram_Muhendisliyi.pdf": (
            "Software Engineering", "Proqram Mühəndisliyi"
        ),
        "12_Python_Proqramlasdirma.pdf": (
            "Python Programming", "Python Proqramlaşdırma"
        ),
    },

    "ADA": {
        "Suni_Intellekt_Tam_Azerbaycanca.pdf": (
            "Artificial Intelligence", "Süni İntellekt"
        ),
        "Melumat_Elmi_Tam_Azerbaycanca.pdf": (
            "Data Science", "Məlumat Elmi"
        ),
        "Iqtisadiyyatin_Esaslari_Tam_Azerbaycanca.pdf": (
            "Principles of Economics", "İqtisadiyyatın Əsasları"
        ),
        "Beynelxalq_Munasibetler_Tam_Azerbaycanca.pdf": (
            "International Relations", "Beynəlxalq Münasibətlər"
        ),
        "Huquqa_Giris_Tam_Azerbaycanca.pdf": (
            "Introduction to Law", "Hüquqa Giriş"
        ),
        "Psixologiya_Tam_Azerbaycanca.pdf": (
            "Psychology", "Psixologiya"
        ),
        "Incəsənət_Tarixi_Tam_Azerbaycanca.pdf": (
            "History of Art", "İncəsənət Tarixi"
        ),
        "Memarliq_ve_Dizayn_Tam_Azerbaycanca.pdf": (
            "Architecture and Design", "Memarlıq və Dizayn"
        ),
        "Etraf_Muhit_Dayanikliligi_Tam_Azerbaycanca.pdf": (
            "Environmental Sustainability",
            "Ətraf Mühitin Davamlılığı"
        ),
        "İctimai_Cixis_ve_Inandirma_Tam_Azerbaycanca.pdf": (
            "Public Speaking and Persuasion",
            "İctimai Çıxış və İnandırma"
        ),
    },

    "UNEC": {
        "Qrafik_Dizayn_Tam_Azerbaycanca.pdf": (
            "Graphic Design", "Qrafik Dizayn"
        ),
        "Maliyye_Ucotu_Tam_Azerbaycanca.pdf": (
            "Financial Accounting", "Maliyyə Uçotu"
        ),
        "Etraf_Muhit_Iqtisadiyyati_Tam_Azerbaycanca.pdf": (
            "Environmental Economics", "Ətraf Mühit İqtisadiyyatı"
        ),
        "Reqemsal_Marketinq_Tam_Azerbaycanca.pdf": (
            "Digital Marketing", "Rəqəmsal Marketinq"
        ),
        "Komputer_Proqramlasdirma_Tam_Azerbaycanca.pdf": (
            "Computer Programming", "Kompüter Proqramlaşdırması"
        ),
        "Biznes_Statistikasi_Tam_Azerbaycanca.pdf": (
            "Business Statistics", "Biznes Statistikası"
        ),
        "Siyasi_Elm_Tam_Azerbaycanca.pdf": (
            "Political Science", "Siyasi Elm"
        ),
        "Logistika_ve_Techizat_Zenciri_Tam_Azerbaycanca.pdf": (
            "Logistics and Supply Chain Management",
            "Logistika və Təchizat Zəncirinin İdarə Edilməsi"
        ),
        "Beynelxalq_Ticaret_Tam_Azerbaycanca.pdf": (
            "International Trade", "Beynəlxalq Ticarət"
        ),
        "Sosial_Is_Tam_Azerbaycanca.pdf": (
            "Social Work", "Sosial İş"
        ),
    },

    "BSU": {
        "01_Molekulyar_Biologiya.pdf": (
            "Molecular Biology", "Molekulyar Biologiya"
        ),
        "02_Orqanik_Kimya.pdf": (
            "Organic Chemistry", "Üzvi Kimya"
        ),
        "03_Kvant_Fizikasi.pdf": (
            "Quantum Physics", "Kvant Fizikası"
        ),
        "04_Cinayet_Huququ.pdf": (
            "Criminal Law", "Cinayət Hüququ"
        ),
        "05_Media_ve_Jurnalistika.pdf": (
            "Media and Journalism", "Media və Jurnalistika"
        ),
        "06_Dunya_Tarixi.pdf": (
            "World History", "Dünya Tarixi"
        ),
        "07_Koqnitiv_Psixologiya.pdf": (
            "Cognitive Psychology", "Koqnitiv Psixologiya"
        ),
        "08_Cografi_Informasiya_Sistemleri_GIS.pdf": (
            "Geographic Information Systems GIS",
            "Coğrafi İnformasiya Sistemləri (GIS)"
        ),
        "09_Hesablama_Riyaziyyati.pdf": (
            "Computational Mathematics", "Hesablama Riyaziyyatı"
        ),
        "10_Linqvistika_ve_Fonetika.pdf": (
            "Linguistics and Phonetics", "Linqvistika və Fonetika"
        ),
    },
}


UNIVERSITIES = {
    "ADNSU": {
        "name": "Azerbaijan State Oil and Industry University",
        "zip": "ADNSU_AZ.zip",
    },
    "ADA": {
        "name": "ADA University",
        "zip": "ADA_AZ.zip",
    },
    "UNEC": {
        "name": "Azerbaijan State University of Economics",
        "zip": "UNEC_AZ.zip",
    },
    "BSU": {
        "name": "Baku State University",
        "zip": "BSU_AZ.zip",
    },
}


class Command(BaseCommand):
    help = "Import Azerbaijani PDF materials from ZIP archives"

    def add_arguments(self, parser):
        parser.add_argument(
            "--commit",
            action="store_true",
            help="Save materials to the database",
        )
        parser.add_argument(
            "--admin-id",
            type=int,
            default=21,
            help="User ID assigned as uploaded_by",
        )

    def handle(self, *args, **options):
        commit = options["commit"]
        admin_id = options["admin_id"]

        zip_dir = Path(settings.BASE_DIR) / "import_zips"

        if not zip_dir.is_dir():
            raise CommandError(f"ZIP folder not found: {zip_dir}")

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

        self.stdout.write(
            self.style.WARNING(
                "IMPORT MODE" if commit
                else "DRY RUN MODE - NO DATABASE CHANGES"
            )
        )

        for code, config in UNIVERSITIES.items():
            self.stdout.write("\n" + "=" * 55)
            self.stdout.write(f"University: {config['name']}")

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

                    if filename not in SUBJECT_MAP[code]:
                        self.stdout.write(
                            self.style.WARNING(
                                f"SKIPPED - No subject mapping: {filename}"
                            )
                        )
                        total_skipped += 1
                        continue

                    subject_name, az_title = SUBJECT_MAP[code][filename]

                    subject = Subject.objects.filter(
                        university=university,
                        name__iexact=subject_name,
                    ).first()

                    if subject is None:
                        self.stdout.write(
                            self.style.ERROR(
                                f"SUBJECT NOT FOUND: {subject_name}"
                            )
                        )
                        total_skipped += 1
                        continue

                    pdf_bytes = archive.read(info)

                    if not pdf_bytes.startswith(b"%PDF"):
                        self.stdout.write(
                            self.style.WARNING(
                                f"INVALID PDF: {filename}"
                            )
                        )
                        total_skipped += 1
                        continue

                    existing = Material.objects.filter(
                        subject=subject,
                        title__iexact=az_title,
                        language="AZ",
                    ).first()

                    if existing and existing.file:
                        self.stdout.write(
                            f"SKIPPED - AZ material already exists: {az_title}"
                        )
                        total_skipped += 1
                        continue

                    if not commit:
                        action = (
                            "ATTACH PDF TO EXISTING AZ MATERIAL"
                            if existing
                            else "NEW AZ MATERIAL"
                        )
                        self.stdout.write(
                            f"PREVIEW: {az_title} [{action}]"
                        )
                        continue

                    if existing:
                        material = existing
                        total_updated += 1
                        action = "UPDATED"
                    else:
                        material = Material(
                            title=az_title,
                            material_type="PDF",
                            description=(
                                f"{az_title} fənni üzrə "
                                "Azərbaycan dilində tədris materialı."
                            ),
                            language="AZ",
                            subject=subject,
                            uploaded_by=uploader,
                            is_approved=True,
                        )
                        total_new += 1
                        action = "CREATED"

                    material.material_type = "PDF"
                    material.language = "AZ"
                    material.is_approved = True

                    if not material.description:
                        material.description = (
                            f"{az_title} fənni üzrə "
                            "Azərbaycan dilində tədris materialı."
                        )

                    folder = slugify(code)
                    file_path = f"{folder}/az/{slugify(az_title)}.pdf"

                    material.file.save(
                        file_path,
                        ContentFile(pdf_bytes),
                        save=True,
                    )

                    self.stdout.write(
                        self.style.SUCCESS(
                            f"{action}: {az_title}"
                        )
                    )

        self.stdout.write("\n" + "=" * 55)
        self.stdout.write(self.style.SUCCESS("PROCESS FINISHED"))
        self.stdout.write(f"New AZ materials: {total_new}")
        self.stdout.write(f"Updated AZ materials: {total_updated}")
        self.stdout.write(f"Skipped files: {total_skipped}")

        if not commit:
            self.stdout.write(
                self.style.WARNING(
                    "\nDRY RUN COMPLETE. No database changes were made."
                )
            )
