import os
import shutil
import random

# Konfigurasi rasio pembagian (80% train, 20% val)
VAL_RATIO = 0.2 

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMAGES_DIR = os.path.join(BASE_DIR, 'images')
LABELS_DIR = os.path.join(BASE_DIR, 'labels')

# Folder tujuan
TRAIN_DIR = os.path.join(BASE_DIR, 'datasets', 'train')
VAL_DIR = os.path.join(BASE_DIR, 'datasets', 'val')

def move_files(files, source_img, source_lbl, dest_img, dest_lbl):
    if not os.path.exists(dest_img): os.makedirs(dest_img)
    if not os.path.exists(dest_lbl): os.makedirs(dest_lbl)
    
    for f in files:
        name = os.path.splitext(f)[0]
        
        # Pindahkan Gambar
        src_i = os.path.join(source_img, f)
        dst_i = os.path.join(dest_img, f)
        shutil.copy(src_i, dst_i)
        
        # Pindahkan Label (jika ada)
        src_l = os.path.join(source_lbl, name + '.txt')
        dst_l = os.path.join(dest_lbl, name + '.txt')
        if os.path.exists(src_l):
            shutil.copy(src_l, dst_l)

def main():
    # Ambil semua gambar
    images = [f for f in os.listdir(IMAGES_DIR) if f.endswith(('.jpg', '.png', '.jpeg'))]
    random.shuffle(images)
    
    val_count = int(len(images) * VAL_RATIO)
    val_files = images[:val_count]
    train_files = images[val_count:]
    
    print(f"Total Gambar: {len(images)}")
    print(f"Train: {len(train_files)} | Val: {len(val_files)}")
    print("Sedang memindahkan file...")
    
    move_files(train_files, IMAGES_DIR, LABELS_DIR, 
               os.path.join(TRAIN_DIR, 'images'), os.path.join(TRAIN_DIR, 'labels'))
    
    move_files(val_files, IMAGES_DIR, LABELS_DIR, 
               os.path.join(VAL_DIR, 'images'), os.path.join(VAL_DIR, 'labels'))
    
    print("Selesai! Struktur folder baru ada di dalam folder 'datasets'.")

if __name__ == '__main__':
    main()