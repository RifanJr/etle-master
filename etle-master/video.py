from ultralytics import YOLO
import cv2
import time
import os

# ================= KONFIGURASI =================
# Path Model & Video Input
model_path = r"C:\Users\rifan\Downloads\etle-master\etle-master\model helmet\runs\detect\train7\weights\best.pt"
video_path = r"C:\Users\rifan\Downloads\etle-master\etle-master\video\cctv.mp4"

# Path Output Video
output_folder = r"C:\Users\rifan\Downloads\etle-master\etle-master\output"
# Pastikan folder output ada, kalau belum ada kita buat otomatis
os.makedirs(output_folder, exist_ok=True)
save_path = os.path.join(output_folder, "hasil_deteksi.mp4")

# Load Model
print("Memuat model...")
model = YOLO(model_path)
class_names = ['With Helmet', 'Without Helmet'] 

# Buka Video Input
cap = cv2.VideoCapture(video_path)
if not cap.isOpened():
    print("❌ Error: Video tidak ditemukan.")
    exit()

# Ambil properti video asli untuk pengaturan penyimpanan
w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
fps_asli = cap.get(cv2.CAP_PROP_FPS)
if fps_asli == 0: fps_asli = 30

# Siapkan Penulis Video (VideoWriter)
print(f"🎥 Video akan disimpan ke: {save_path}")
writer = cv2.VideoWriter(save_path, cv2.VideoWriter_fourcc(*'mp4v'), fps_asli, (w, h))

delay_ms = int(1000 / fps_asli)

print("Mulai deteksi... (Tekan 'Q' untuk berhenti lebih awal)")

while True:
    start_time = time.time()
    ret, frame = cap.read()
    if not ret: break # Video habis

    # 1. Prediksi (High Res agar objek jauh terlihat)
    results = model.predict(frame, conf=0.25, imgsz=1280, verbose=False)
    
    # 2. Gambar Manual (Custom Label)
    boxes = results[0].boxes
    for box in boxes:
        x1, y1, x2, y2 = box.xyxy[0]
        x1, y1, x2, y2 = int(x1), int(y1), int(x2), int(y2)
        conf = float(box.conf[0])
        cls = int(box.cls[0])

        # === FILTER LOGIKA ===
        # Jika Without Helmet tapi ragu (<50%), skip (jangan dituduh)
        if cls == 1 and conf < 0.50:
            continue 

        # Tentukan Warna & Text Baru
        if cls == 1: # Without Helmet
            color = (0, 0, 255) # Merah
            label_text = f"Without Helmet {int(conf*100)}%"
        else: # With Helmet
            color = (0, 255, 0) # Hijau
            label_text = f"With Helmet {int(conf*100)}%"

        # Gambar Kotak di Frame Asli
        cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
        
        # Gambar Background Label (Biar tulisan terbaca jelas)
        (w_text, h_text), _ = cv2.getTextSize(label_text, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
        cv2.rectangle(frame, (x1, y1 - 25), (x1 + w_text, y1), color, -1)
        
        # Tulisan
        cv2.putText(frame, label_text, (x1, y1 - 5), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

    # 3. Simpan Frame ke File Video
    writer.write(frame)

    # 4. Tampilkan di Layar (Resize biar muat di monitor)
    tampilan = cv2.resize(frame, (1280, 720))
    cv2.imshow("ETLE Output Monitor", tampilan)

    # Penyesuaian FPS Tampilan
    process_time = (time.time() - start_time) * 1000
    wait_time = max(1, delay_ms - int(process_time))
    
    if cv2.waitKey(wait_time) & 0xFF == ord('q'):
        break

# Bersihkan
cap.release()
writer.release() # Penting: Simpan file video sampai tuntas
cv2.destroyAllWindows()
print("\n✅ Selesai! Video tersimpan di folder 'output'.")