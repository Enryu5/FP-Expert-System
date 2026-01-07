# Sistem Pakar Diagnosa Kerusakan Komputer

Aplikasi Sistem Pakar untuk mendiagnosa kerusakan komputer menggunakan metode **Certainty Factor (CF)** dengan **Dynamic Question Pruning**.

## 🚀 Cara Penggunaan

### 1. Setup Environment
```bash
# Install dependencies
pip install -r requirements.txt
```

### 2. Inisialisasi Database
```bash
# Jalankan script untuk membaca Excel dan membuat database
python init_db.py
```

### 3. Jalankan Aplikasi Streamlit
```bash
streamlit run app.py
```

## 📁 Struktur File

```
├── "Basis Pengetahuan Sistem Pakar.xlsx"  # File Excel dengan data knowledge base
├── init_db.py                             # Script untuk inisialisasi database
├── app.py                                 # Aplikasi Streamlit utama
├── requirements.txt                       # Python dependencies
├── sistempakar.db                        # Database SQLite (generated)
└── README.md                              # File ini
```

## 📊 Struktur Data Excel

File Excel harus memiliki struktur sebagai berikut dalam **1 sheet** bernama **"Data"**:

### Tabel Gejala (Kolom F-I, Baris 1-58)
- **Kode**: Kode unik gejala (contoh: G001, G002)
- **Kategori**: Kategori gejala
- **Gejala**: Deskripsi gejala/evidence
- **CF Pakar**: Nilai Certainty Factor dari pakar (0-1)

### Tabel Kerusakan (Kolom A-D, Baris 1-33)
- **Kode**: Kode unik kerusakan (contoh: K001, K002)
- **Kategori**: Kategori kerusakan
- **Kerusakan**: Deskripsi kerusakan/hipotesis
- **Solusi**: Solusi perbaikan

### Tabel Rules (Kolom A-C, Baris 36-68)
- **Rule**: Nama rule
- **Kerusakan (H)**: Kode kerusakan yang terkait
- **Aturan Produksi**: Format IF G001 AND G002 AND... THEN K001

## 🧠 Metodologi

### Certainty Factor (CF)
Aplikasi menggunakan metode CF untuk menghitung tingkat kepercayaan:
- **CF Pakar**: Nilai kepercayaan dari pakar untuk setiap gejala
- **CF User**: Input kepercayaan dari pengguna (0-1)
- **CF Kombinasi**: `CF_new = CF_old + CF_current × (1 - CF_old)`

### Dynamic Question Pruning
1. **Pruning saat jawaban "No"**: Lanjut ke gejala berikutnya
2. **Pruning saat jawaban "Yes"**:
   - Identifikasi kerusakan yang memiliki gejala tersebut
   - Filter pertanyaan berikutnya hanya untuk gejala yang relevan
   - Prioritaskan berdasarkan kerusakan yang paling mungkin

## 🎯 Fitur Utama

- ✅ **Interface interaktif** dengan Streamlit
- ✅ **Pertanyaan adaptif** berdasarkan jawaban sebelumnya
- ✅ **Perhitungan CF real-time**
- ✅ **Visualisasi hasil diagnosa**
- ✅ **Ringkasan jawaban dan perhitungan**
- ✅ **Threshold CF** untuk menentukan hasil diagnosa

## 📝 Contoh Penggunaan

1. Buka aplikasi di browser
2. Jawab pertanyaan gejala yang muncul
3. Untuk jawaban "Yes", tentukan tingkat kepercayaan (0-1)
4. Sistem akan melakukan pruning pertanyaan yang tidak relevan
5. Lihat hasil diagnosa dengan solusi yang direkomendasikan

## ⚙️ Konfigurasi

- **CF Threshold**: 0.3 (minimal kepercayaan untuk diagnosa)
- **Minimal Evidence**: 3 jawaban "Yes" untuk dapat memberikan diagnosa

## 🐞 Troubleshooting

### Error: File Excel tidak ditemukan
- Pastikan file "Basis Pengetahuan Sistem Pakar.xlsx" ada di folder yang sama
- Nama sheet harus "Data"

### Error: Database tidak ditemukan
- Jalankan `python init_db.py` terlebih dahulu
- Pastikan file Excel memiliki struktur yang benar

### Hasil diagnosa tidak akurat
- Periksa data aturan produksi di file Excel
- Pastikan kode gejala dan kerusakan konsisten

## 🔧 Teknologi

- **Python 3.x**
- **Streamlit** - UI Framework
- **SQLite** - Database
- **Pandas** - Data Processing
- **OpenPyXL** - Excel Reader

