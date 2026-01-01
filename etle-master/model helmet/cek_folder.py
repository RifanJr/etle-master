import os

# Ambil lokasi folder saat ini
current_folder = os.getcwd()
print("Lokasi Folder: " + current_folder)
print("-" * 50)

# Daftar semua file di sini
files = os.listdir(current_folder)
print("Daftar file yang ditemukan:")
for f in files:
    print("   - " + f)

print("-" * 50)

# 1. Cek apakah data.yaml ada
if "data.yaml" in files:
    print("STATUS: data.yaml DITEMUKAN! (Namanya sudah benar)")
    
    # Cek isinya sekalian
    try:
        with open("data.yaml", "r") as f:
            content = f.read()
            print("\nIsi data.yaml kamu:")
            print(content)
            
            if "yolo_dataset" in content:
                print("\nPERINGATAN: Di dalam data.yaml tertulis 'yolo_dataset'.")
                print("Padahal script split data kita membuat folder bernama 'datasets'.")
                print("Nanti ini akan error 'images not found' setelah training jalan.")
    except Exception as e:
        print("Gagal membaca isi file: " + str(e))

elif "data.yaml.txt" in files:
    print("ERROR: Ditemukan file bernama 'data.yaml.txt'.")
    print("SOLUSI: Rename file tersebut, hapus '.txt' di belakangnya.")

elif "data" in files:
    print("ERROR: Ditemukan file bernama 'data' (tanpa ekstensi).")
    print("SOLUSI: Rename file tersebut menjadi 'data.yaml'.")

else:
    print("ERROR FATAL: File 'data.yaml' TIDAK ADA di folder ini.")
    print("SOLUSI: Pastikan kamu menyimpan file tersebut tepat di folder 'model helmet'.")