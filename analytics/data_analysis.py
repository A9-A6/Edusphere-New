
import os
import sys
import django
import pandas as pd

# ==========================================
# 1. DJANGO CONFIGURATION
# ==========================================

BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

sys.path.insert(0, BASE_DIR)

os.environ.setdefault(
    'DJANGO_SETTINGS_MODULE',
    'edusphere.settings'
)

django.setup()

# ==========================================
# 2. IMPORT DATABASE MODELS
# ==========================================

from materials.models import Material


# ==========================================
# 3. FETCH REAL DATA FROM ORACLE DATABASE
# ==========================================

materials = Material.objects.select_related(
    'subject'
).values(
    'title',
    'subject__name',
    'language',
    'downloads',
    'is_approved'
)


# ==========================================
# 4. CONVERT DATA INTO PANDAS DATAFRAME
# ==========================================

df = pd.DataFrame(list(materials))

print("\n========================================")
print("       EDUSPHERE DATA ANALYSIS")
print("========================================")


if not df.empty:

    df = df.rename(columns={
        'title': 'Title',
        'subject__name': 'Subject',
        'language': 'Language',
        'downloads': 'Downloads',
        'is_approved': 'Approved'
    })

    # ======================================
    # 5. DISPLAY ALL MATERIALS
    # ======================================

    print("\n1. ALL MATERIALS")
    print("----------------------------------------")
    print(df.to_string(index=False))


    # ======================================
    # 6. MATERIALS BY SUBJECT
    # ======================================

    print("\n2. MATERIALS BY SUBJECT")
    print("----------------------------------------")

    subject_analysis = (
        df.groupby('Subject')
        .size()
        .sort_values(ascending=False)
    )

    print(subject_analysis)


    # ======================================
    # 7. MOST DOWNLOADED MATERIALS
    # ======================================

    print("\n3. MOST DOWNLOADED MATERIALS")
    print("----------------------------------------")

    popular_materials = df.sort_values(
        by='Downloads',
        ascending=False
    )

    print(
        popular_materials[
            ['Title', 'Downloads']
        ].to_string(index=False)
    )


    # ======================================
    # 8. APPROVAL STATISTICS
    # ======================================

    print("\n4. APPROVAL STATISTICS")
    print("----------------------------------------")

    approval_statistics = df['Approved'].value_counts()

    print(approval_statistics)


    # ======================================
    # 9. TOTAL DOWNLOADS
    # ======================================

    print("\n5. TOTAL DOWNLOADS")
    print("----------------------------------------")

    total_downloads = df['Downloads'].sum()

    print(f"Total Downloads: {total_downloads}")


    # ======================================
    # 10. MATERIALS BY LANGUAGE
    # ======================================

    print("\n6. MATERIALS BY LANGUAGE")
    print("----------------------------------------")

    language_analysis = (
        df.groupby('Language')
        .size()
        .sort_values(ascending=False)
    )

    print(language_analysis)


    # ======================================
    # 11. APPROVAL RATE
    # ======================================

    print("\n7. MATERIAL APPROVAL RATE")
    print("----------------------------------------")

    approved_count = df['Approved'].sum()
    total_count = len(df)

    approval_rate = (
        approved_count / total_count * 100
    )

    print(f"Approval Rate: {approval_rate:.1f}%")


    # ======================================
    # 12. SUMMARY
    # ======================================

    print("\n========================================")
    print("             SUMMARY")
    print("========================================")

    print(f"Total Materials: {len(df)}")
    print(f"Total Downloads: {total_downloads}")
    print(f"Approved Materials: {approved_count}")
    print(f"Pending Materials: {total_count - approved_count}")
    print(f"Approval Rate: {approval_rate:.1f}%")

    print("\nAnalysis completed successfully!")


else:

    print("\nNo materials found in the database.")


print("\n========================================")
