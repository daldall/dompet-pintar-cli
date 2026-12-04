import os

# Lebar standar tampilan layar terminal (80 karakter agar pas di semua terminal)
LEBAR_LAYAR = 80

# Tuple bertingkat untuk menyimpan pilihan profil anggaran (Nama Profil, Pokok, Keinginan, Tabungan)
PROFIL_ANGGARAN = (
    ("Seimbang (Standar)", 0.50, 0.30, 0.20),
    ("Hemat (Anak Kost)", 0.60, 0.20, 0.20),
    ("Fokus Nabung", 0.40, 0.20, 0.40)
)

# Tuple daftar kategori pengeluaran yang tersedia
KATEGORI_KELUAR = ("Kebutuhan Pokok", "Keinginan", "Tabungan")

# Tuple nama bulan dalam bahasa Indonesia untuk tampilan estimasi tanggal
NAMA_BULAN = (
    "Januari", "Februari", "Maret", "April", "Mei", "Juni",
    "Juli", "Agustus", "September", "Oktober", "November", "Desember"
)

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
    # Mengubah nilai negatif agar tanda minus berada di depan Rp (contoh: -Rp 50.000)
    if angka < 0:
        return "-Rp " + f"{abs(angka):,.0f}".replace(",", ".")
    return "Rp " + f"{angka:,.0f}".replace(",", ".")


# Fungsi untuk memotong teks panjang agar tidak merusak batas lebar tabel atau kotak
def potong_teks(teks, maks_panjang):
    teks_str = str(teks)
    if len(teks_str) <= maks_panjang:
        return teks_str
    return teks_str[:maks_panjang - 2] + ".."


# Fungsi untuk membuat grafik batang sederhana (progress bar) dari nilai persentase
def buat_progress_bar(persen, lebar=16):
    # Membatasi nilai persen agar tidak kurang dari 0 atau lebih dari 100
    if persen < 0:
        batas = 0
    elif persen > 100:
        batas = 100
    else:
        batas = persen

    # Menghitung jumlah blok penuh dan kosong sesuai persentase
    isi = int((batas / 100) * lebar)
    kosong = lebar - isi
    return ("█" * isi) + ("░" * kosong) + f" {persen:3.0f}%"


# Fungsi untuk menampilkan judul header berbingkai ganda di bagian atas setiap halaman
def tampilkan_header(judul, subjudul=""):
    lebar_dalam = LEBAR_LAYAR - 2
    print("╔" + ("═" * lebar_dalam) + "╗")
    print("║" + judul.center(lebar_dalam) + "║")
    if subjudul != "":
        print("║" + subjudul.center(lebar_dalam) + "║")
    print("╚" + ("═" * lebar_dalam) + "╝")


# Fungsi untuk membuka bingkai kotak bagian atas dengan judul opsional di tengah garis
def buka_kotak(judul=""):
    lebar_dalam = LEBAR_LAYAR - 2
    if judul == "":
        print("┌" + ("─" * lebar_dalam) + "┐")
    else:
        label = " " + judul + " "
        sisa = lebar_dalam - len(label)
        kiri = sisa // 2
        kanan = sisa - kiri
        print("┌" + ("─" * kiri) + label + ("─" * kanan) + "┐")


# Fungsi untuk mencetak satu baris teks yang rapi di dalam bingkai kotak
def isi_kotak(teks=""):
    lebar_teks = LEBAR_LAYAR - 4
    teks_rapi = potong_teks(teks, lebar_teks)
    print("│ " + teks_rapi.ljust(lebar_teks) + " │")


# Fungsi untuk mencetak garis pemisah horizontal di tengah bingkai kotak
def garis_kotak():
    lebar_dalam = LEBAR_LAYAR - 2
    print("├" + ("─" * lebar_dalam) + "┤")


# Fungsi untuk menutup bingkai kotak bagian bawah
def tutup_kotak():
    lebar_dalam = LEBAR_LAYAR - 2
    print("└" + ("─" * lebar_dalam) + "┘")
