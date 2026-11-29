import os

# Pilihan rasio anggaran: (Nama Profil, Pokok, Keinginan, Tabungan)
PROFIL_ANGGARAN = (
    ("50/30/20 (Standar)", 0.50, 0.30, 0.20),
    ("60/20/20 (Anak Kost)", 0.60, 0.20, 0.20),
    ("40/20/40 (Fokus Nabung)", 0.40, 0.20, 0.40)
)

KATEGORI_KELUAR = ("Kebutuhan Pokok", "Keinginan", "Tabungan")
NAMA_FILE = "laporan_keuangan.csv"


def bersihkan_layar():
    if os.name == "nt":
        os.system("cls")
    else:
        os.system("clear")


def format_rupiah(angka):
    return "Rp " + f"{angka:,.0f}".replace(",", ".")


def buat_progress_bar(persen, lebar=15):
    if persen < 0:
        batas = 0
    elif persen > 100:
        batas = 100
    else:
        batas = persen

    isi = int((batas / 100) * lebar)
    kosong = lebar - isi
    return "[" + ("#" * isi) + ("-" * kosong) + f"] {persen:.0f}%"


def tampilkan_header(judul):
    print("=" * 62)
    print(judul.center(62))
    print("=" * 62)