import pandas as pd
import sqlite3
import os

def init_database():
    """
    Inisialisasi database SQLite dari file Excel
    File Excel memiliki 3 tabel dalam 1 sheet:
    - Tabel Gejala (kolom F-I, baris 1-58)
    - Tabel Kerusakan (kolom A-D, baris 1-33)
    - Tabel Rules (kolom A-C, baris 36-68)
    """

    # Path ke file Excel
    excel_file = "Basis Pengetahuan Sistem Pakar.xlsx"

    # Cek apakah file Excel ada
    if not os.path.exists(excel_file):
        print(f"Error: File {excel_file} tidak ditemukan!")
        return

    try:
        # Baca file Excel (semua data dalam 1 sheet)
        df_full = pd.read_excel(excel_file, sheet_name="Data", header=None)
        print(f"File Excel berhasil dibaca. Ukuran dataframe: {df_full.shape}")

        # 1. Extract Tabel Gejala (kolom F-I, baris 1-58)
        # Kolom F-I = indeks 5,6,7,8 (0-based indexing)
        # Baris 1-58 = indeks 0-57 (0-based indexing)
        df_gejala_raw = df_full.iloc[0:58, 5:9].copy()
        df_gejala_raw.columns = ['Kode', 'Kategori', 'Gejala', 'CF_Pakar']

        # Debug: Tampilkan beberapa baris pertama untuk verifikasi
        print("\nDEBUG: Raw gejala data (first 5 rows):")
        print(df_gejala_raw.head())

        # Hapus baris yang kosong/NaN dan reset index
        df_gejala = df_gejala_raw.dropna().reset_index(drop=True)

        # Debug: Tampilkan setelah dropna
        print("\nDEBUG: After dropna (first 5 rows):")
        print(df_gejala.head())

        # Hapus baris pertama jika masih berisi header text
        df_gejala = df_gejala[~df_gejala['Kode'].astype(str).str.contains('Kode|CF_Pakar', na=False)]
        df_gejala = df_gejala.reset_index(drop=True)

        # Konversi CF_Pakar ke numeric, jika error jadikan 0
        df_gejala['CF_Pakar'] = pd.to_numeric(df_gejala['CF_Pakar'], errors='coerce').fillna(0.0)

        # Debug: Tampilkan data final
        print("\nDEBUG: Final gejala data (first 5 rows):")
        print(df_gejala.head())
        print(f"Tabel Gejala: {len(df_gejala)} data")

        # 2. Extract Tabel Kerusakan (kolom A-D, baris 1-33)
        # Kolom A-D = indeks 0,1,2,3
        # Baris 1-33 = indeks 0-32
        df_kerusakan_raw = df_full.iloc[0:33, 0:4].copy()
        df_kerusakan_raw.columns = ['Kode', 'Kategori', 'Kerusakan', 'Solusi']

        # Hapus baris yang kosong/NaN dan reset index
        df_kerusakan = df_kerusakan_raw.dropna().reset_index(drop=True)

        # Hapus baris pertama jika masih berisi header text
        df_kerusakan = df_kerusakan[~df_kerusakan['Kode'].astype(str).str.contains('Kode', na=False)]
        df_kerusakan = df_kerusakan.reset_index(drop=True)
        print(f"Tabel Kerusakan: {len(df_kerusakan)} data")

        # 3. Extract Tabel Rules (kolom A-C, baris 36-68)
        # Kolom A-C = indeks 0,1,2
        # Baris 36-68 = indeks 35-67
        df_rules_raw = df_full.iloc[35:68, 0:3].copy()
        df_rules_raw.columns = ['Rule', 'Kerusakan', 'Aturan_Produksi']

        # Hapus baris yang kosong/NaN dan reset index
        df_rules = df_rules_raw.dropna().reset_index(drop=True)

        # Hapus baris pertama jika masih berisi header text
        df_rules = df_rules[~df_rules['Rule'].astype(str).str.contains('Rule|Aturan', na=False)]
        df_rules = df_rules.reset_index(drop=True)
        print(f"Tabel Rules: {len(df_rules)} data")

        # Buat koneksi ke database SQLite
        conn = sqlite3.connect('sistempakar.db')
        cursor = conn.cursor()

        # Buat tabel-tabel
        # Tabel Gejala
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS gejala (
            Kode TEXT PRIMARY KEY,
            Kategori TEXT,
            Gejala TEXT,
            CF_Pakar REAL
        )
        ''')

        # Tabel Kerusakan
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS kerusakan (
            Kode TEXT PRIMARY KEY,
            Kategori TEXT,
            Kerusakan TEXT,
            Solusi TEXT
        )
        ''')

        # Tabel Rules
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS rules (
            Rule TEXT PRIMARY KEY,
            Kerusakan TEXT,
            Aturan_Produksi TEXT
        )
        ''')

        # Insert data ke tabel
        # Insert data gejala
        for _, row in df_gejala.iterrows():
            cursor.execute('''
            INSERT OR REPLACE INTO gejala (Kode, Kategori, Gejala, CF_Pakar)
            VALUES (?, ?, ?, ?)
            ''', (str(row['Kode']), str(row['Kategori']), str(row['Gejala']), float(row['CF_Pakar'])))

        # Insert data kerusakan
        for _, row in df_kerusakan.iterrows():
            cursor.execute('''
            INSERT OR REPLACE INTO kerusakan (Kode, Kategori, Kerusakan, Solusi)
            VALUES (?, ?, ?, ?)
            ''', (row['Kode'], row['Kategori'], row['Kerusakan'], row['Solusi']))

        # Insert data rules
        for _, row in df_rules.iterrows():
            cursor.execute('''
            INSERT OR REPLACE INTO rules (Rule, Kerusakan, Aturan_Produksi)
            VALUES (?, ?, ?)
            ''', (row['Rule'], row['Kerusakan'], row['Aturan_Produksi']))

        # Commit dan tutup koneksi
        conn.commit()
        conn.close()

        print("Database sistempakar.db berhasil dibuat!")

        # Tampilkan preview data
        print("\n=== PREVIEW DATA ===")
        print("\nData Gejala (5 pertama):")
        print(df_gejala.head())

        print("\nData Kerusakan (5 pertama):")
        print(df_kerusakan.head())

        print("\nData Rules (5 pertama):")
        print(df_rules.head())

    except Exception as e:
        print(f"Error terjadi: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    init_database()