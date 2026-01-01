import os
from ultralytics import YOLO

if __name__ == '__main__':
    # ================= BAGIAN ANTI-NYASAR =================
    # 1. Ambil lokasi di mana file script ini (train.py) berada
    script_dir = os.path.dirname(os.path.abspath(__file__))
    
    # 2. Paksa Python pindah ke lokasi script tersebut
    os.chdir(script_dir)
    
    print(f"📍 Memindah lokasi kerja ke: {os.getcwd()}")
    # ======================================================

    # Cek apakah data.yaml terdeteksi sekarang
    if not os.path.exists("data.yaml"):
        print("❌ ERROR: data.yaml masih tidak ditemukan!")
        print("Pastikan file 'train.py' dan 'data.yaml' ada di folder yang sama.")
    else:
        print("✅ data.yaml ditemukan! Memulai training...")

        # Load model
        model = YOLO('yolov8n.pt') 

        # Train
        # Kita pakai 'data.yaml' saja karena Python sudah ada di folder yang benar
        model.train(data='data.yaml', epochs=50, imgsz=640, workers=0)