import os

# Tuple bertingkat untuk menyimpan pilihan rasio anggaran (Nama Profil, Pokok, Keinginan, Tabungan)
PROFIL_ANGGARAN = (
    ("50/30/20 (Standar)", 0.50, 0.30, 0.20),
    ("60/20/20 (Anak Kost)", 0.60, 0.20, 0.20),
    ("40/20/40 (Fokus Nabung)", 0.40, 0.20, 0.40)
)

# Tuple daftar kategori pengeluaran yang tersedia
KATEGORI_KELUAR = ("Kebutuhan Pokok", "Keinginan", "Tabungan")

# Konstanta nama file CSV untuk menyimpan riwayat transaksi
NAMA_FILE = "laporan_keuangan.csv"


# Fungsi untuk membersihkan layar terminal agar tampilan menu tetap rapi
def bersihkan_layar():
    # Cek sistem operasi: 'nt' untuk Windows (cls), selain itu Linux/Mac (clear)
    if os.name == "nt":
        os.system("cls")
    else:
        os.system("clear")


# Fungsi untuk mengubah angka biasa menjadi format mata uang Rupiah (contoh: Rp 50.000)
def format_rupiah(angka):
    return "Rp " + f"{angka:,.0f}".replace(",", ".")


# Fungsi untuk membuat grafik batang sederhana (progress bar) dari nilai persentase
def buat_progress_bar(persen, lebar=15):
    # Membatasi nilai persen agar tidak kurang dari 0 atau lebih dari 100
    if persen < 0:
        batas = 0
    elif persen > 100:
        batas = 100
    else:
        batas = persen

    # Menghitung jumlah karakter pagar (#) dan strip (-) sesuai persentase
    isi = int((batas / 100) * lebar)
    kosong = lebar - isi
    return "[" + ("#" * isi) + ("-" * kosong) + f"] {persen:.0f}%"


# Fungsi untuk menampilkan judul header yang rata tengah di bagian atas setiap menu
def tampilkan_header(judul):
    print("=" * 62)
    print(judul.center(62))
    print("=" * 62)