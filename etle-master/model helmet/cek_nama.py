import os
import glob
import xml.etree.ElementTree as ET

# Pastikan script jalan di folder yang benar
os.chdir(os.path.dirname(os.path.abspath(__file__)))

xml_files = glob.glob('annotations/*.xml')
found_classes = set()

print(f"Memeriksa {len(xml_files)} file XML...")

for xml_file in xml_files:
    try:
        tree = ET.parse(xml_file)
        root = tree.getroot()
        for obj in root.iter('object'):
            name = obj.find('name').text
            found_classes.add(name)
    except:
        pass

print("\n" + "="*40)
print("NAMA LABEL YANG DITEMUKAN DI XML:")
print("="*40)
for idx, name in enumerate(found_classes):
    print(f"{idx}. '{name}'")
print("="*40)
print("👉 Masukkan nama-nama di atas PERSIS ke dalam convert.py!")