
import os
import sys
import django
import pandas as pd
import matplotlib.pyplot as plt

# Django configuration
BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

sys.path.insert(0, BASE_DIR)

os.environ.setdefault(
    'DJANGO_SETTINGS_MODULE',
    'edusphere.settings'
)

django.setup()

from materials.models import Material

# Get real Oracle data
materials = Material.objects.select_related(
    'subject'
).values(
    'title',
    'subject__name',
    'language',
    'downloads',
    'is_approved'
)

df = pd.DataFrame(list(materials))

if df.empty:
    print("No material data available.")
    sys.exit()

df = df.rename(columns={
    'title': 'Title',
    'subject__name': 'Subject',
    'language': 'Language',
    'downloads': 'Downloads',
    'is_approved': 'Approved'
})

# 1. Materials by Subject
subject_data = df.groupby('Subject').size()

plt.figure(figsize=(9, 5))
subject_data.plot(kind='bar')
plt.title('EduSphere - Materials by Subject')
plt.xlabel('Subject')
plt.ylabel('Number of Materials')
plt.xticks(rotation=30, ha='right')
plt.tight_layout()
plt.savefig('materials_by_subject.png')
plt.show()

# 2. Most Downloaded Materials
popular = df.sort_values(
    by='Downloads',
    ascending=False
)

plt.figure(figsize=(10, 5))
plt.barh(popular['Title'], popular['Downloads'])
plt.title('EduSphere - Most Downloaded Materials')
plt.xlabel('Downloads')
plt.gca().invert_yaxis()
plt.tight_layout()
plt.savefig('most_downloaded_materials.png')
plt.show()

# 3. Approval Statistics
approval_data = df['Approved'].value_counts()

plt.figure(figsize=(6, 6))
plt.pie(
    approval_data,
    labels=approval_data.index.map({
        True: 'Approved',
        False: 'Pending'
    }),
    autopct='%1.1f%%'
)
plt.title('EduSphere - Approval Statistics')
plt.tight_layout()
plt.savefig('approval_statistics.png')
plt.show()

# 4. Materials by Language
language_data = df.groupby('Language').size()

plt.figure(figsize=(7, 5))
language_data.plot(kind='bar')
plt.title('EduSphere - Materials by Language')
plt.xlabel('Language')
plt.ylabel('Number of Materials')
plt.tight_layout()
plt.savefig('materials_by_language.png')
plt.show()

print("All charts generated successfully!")
