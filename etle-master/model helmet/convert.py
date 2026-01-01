from pathlib import Path
import xml.etree.ElementTree as ET
import shutil
import random
import time
import os

# ================= KONFIGURASI =================
# Pastikan ini SAMA PERSIS dengan yang ada di XML (Huruf besar/kecil berpengaruh!)
CLASSES = ["With Helmet", "Without Helmet"] 

# Rasio pembagian data (80% training, 20% validation)
TRAIN_SPLIT = 0.8 
# ===============================================

BASE_DIR = Path(__file__).parent
IMG_DIR = BASE_DIR / "images"
XML_DIR = BASE_DIR / "annotations"

OUT_DIR = BASE_DIR / "datasets"  
IMAGES_OUT = OUT_DIR / "images"
LABELS_OUT = OUT_DIR / "labels"

def find_image_file(xml_stem):
    """
    Mencari file gambar yang sesuai dengan nama XML.
    """
    supported_exts = [".jpg", ".jpeg", ".png", ".bmp", ".JPG", ".JPEG", ".PNG"]
    for ext in supported_exts:
        img_path = IMG_DIR / (xml_stem + ext)
        if img_path.exists():
            return img_path
    return None

def parse_voc(xml_path):
    try:
        root = ET.parse(xml_path).getroot()
        
        size = root.find("size")
        if size is None:
            return None, []
            
        w = int(size.find("width").text)
        h = int(size.find("height").text)

        if w == 0 or h == 0:
            print(f"[SKIP] {xml_path.name}: Width/Height adalah 0")
            return None, []

        boxes = []
        for obj in root.findall("object"):
            name = (obj.find("name").text or "").strip()
            
            if name not in CLASSES:
                continue
            
            cls_id = CLASSES.index(name)

            b = obj.find("bndbox")
            xmin = float(b.find("xmin").text)
            ymin = float(b.find("ymin").text)
            xmax = float(b.find("xmax").text)
            ymax = float(b.find("ymax").text)

            cx = ((xmin + xmax) / 2.0) / w
            cy = ((ymin + ymax) / 2.0) / h
            bw = (xmax - xmin) / w
            bh = (ymax - ymin) / h
            
            cx = max(0, min(1, cx))
            cy = max(0, min(1, cy))
            bw = max(0, min(1, bw))
            bh = max(0, min(1, bh))

            boxes.append((cls_id, cx, cy, bw, bh))

        return True, boxes

    except Exception as e:
        print(f"[ERROR] Parsing {xml_path.name}: {e}")
        return None, []

def main():
    if OUT_DIR.exists():
        try:
            shutil.rmtree(OUT_DIR)
            time.sleep(1)
        except:
            pass

    for p in [IMAGES_OUT/"train", IMAGES_OUT/"val", LABELS_OUT/"train", LABELS_OUT/"val"]:
        p.mkdir(parents=True, exist_ok=True)

    xml_files = sorted(XML_DIR.glob("*.xml"))
    total = len(xml_files)
    
    if total == 0:
        print(f"[ERROR] Tidak ada file XML ditemukan di: {XML_DIR}")
        print("Pastikan nama foldernya benar 'annotations'.")
        return

    print(f"Ditemukan {total} file XML. Memulai konversi...")
    print(f"Target Classes: {CLASSES}")

    random.shuffle(xml_files)
    split = int(total * TRAIN_SPLIT)
    train_xml = xml_files[:split]
    val_xml = xml_files[split:]

    stats = {"success": 0, "missing_img": 0, "empty_lbl": 0}

    def process(group, tag):
        print(f"\nMemproses {tag} data ({len(group)} file)...")
        for i, xml_path in enumerate(group, start=1):
            
            img_path = find_image_file(xml_path.stem)
            
            if img_path is None:
                stats["missing_img"] += 1
                continue

            valid, yolo_boxes = parse_voc(xml_path)
            
            if not valid:
                continue

            if len(yolo_boxes) == 0:
                stats["empty_lbl"] += 1
                continue

            target_img = IMAGES_OUT / tag / img_path.name
            shutil.copy2(img_path, target_img)

            label_path = LABELS_OUT / tag / (xml_path.stem + ".txt")
            with open(label_path, "w", encoding="utf-8") as f:
                for (cls_id, cx, cy, bw, bh) in yolo_boxes:
                    f.write(f"{cls_id} {cx:.6f} {cy:.6f} {bw:.6f} {bh:.6f}\n")
            
            stats["success"] += 1

            if i % 50 == 0 or i == len(group):
                pct = (i / len(group)) * 100
                print(f"   Progress: {i}/{len(group)} ({pct:.0f}%)")

    process(train_xml, "train")
    process(val_xml, "val")

    yaml_path = BASE_DIR / "data.yaml"
    
    yaml_content = (
        f"path: {OUT_DIR.as_posix()}\n"
        f"train: images/train\n"
        f"val: images/val\n"
        f"nc: {len(CLASSES)}\n"
        f"names: {CLASSES}\n"
    )
    
    with open(yaml_path, "w", encoding="utf-8") as f:
        f.write(yaml_content)

    print("\n" + "="*50)
    print("KONVERSI SELESAI!")
    print(f"Berhasil Convert : {stats['success']} gambar")
    print(f"Gambar Hilang    : {stats['missing_img']} (Cek folder images)")
    print(f"Label Kosong     : {stats['empty_lbl']} (Nama class di XML tidak cocok)")
    print("-" * 50)
    print(f"Dataset tersimpan di: {OUT_DIR}")
    print(f"Config tersimpan di : {yaml_path}")
    print("="*50)

if __name__ == "__main__":
    main()