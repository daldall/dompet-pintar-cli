import csv
import os
import datetime
from data_konstanta import (
    LEBAR_LAYAR, NAMA_FILE, format_rupiah, potong_teks, tampilkan_header
)

# Mengecek apakah library pandas terinstal; jika tidak ada, gunakan tampilan tabel list biasa
try:
    import pandas as pd
    PANDAS_ADA = True
except ImportError:
    PANDAS_ADA = False


# Fungsi untuk menyimpan seluruh daftar transaksi dari list ke dalam file CSV
def simpan_csv(daftar_transaksi):
    with open(NAMA_FILE, mode="w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        # Menulis baris judul kolom (header) paling atas
        writer.writerow(["Tanggal", "Jenis", "Kategori", "Keterangan", "Nominal"])
        for trx in daftar_transaksi:
            writer.writerow(trx)


# Fungsi untuk membaca data transaksi dari file CSV saat aplikasi pertama kali dibuka
def muat_csv():
    # Jika file CSV belum ada, kembalikan list kosong agar tidak error FileNotFoundError
    if not os.path.exists(NAMA_FILE):
        return []

    data = []
    with open(NAMA_FILE, mode="r", newline="", encoding="utf-8") as file:
        reader = csv.reader(file)
        # Melewati baris pertama (header kolom) agar tidak ikut dibaca sebagai data
        next(reader, None)
        for row in reader:
            if len(row) == 5:
                try:
                    # Mengubah kolom nominal (indeks ke-4) kembali menjadi tipe data float
                    data.append([row[0], row[1], row[2], row[3], float(row[4])])
                except ValueError:
                    # Melewati baris jika format angka nominal pada file CSV rusak
                    continue
    return data


# Fungsi untuk membuat 16 data contoh otomatis (termasuk >10 jajan kecil untuk demo kebocoran mikro)
def isi_data_demo():
    tgl = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    demo = [
        [tgl, "Pemasukan", "Pemasukan", "Gaji Bulanan", 5000000.0],
        [tgl, "Pengeluaran", "Kebutuhan Pokok", "Bayar Kost & Listrik", 1500000.0],
        [tgl, "Pengeluaran", "Kebutuhan Pokok", "Makan & Sembako", 900000.0],
        [tgl, "Pengeluaran", "Tabungan", "Tabungan Dana Darurat", 1000000.0],
        [tgl, "Pengeluaran", "Keinginan", "Nonton & Makan Luar", 250000.0],
        [tgl, "Pengeluaran", "Keinginan", "Kopi Susu", 25000.0],
        [tgl, "Pengeluaran", "Keinginan", "Boba & Snack", 30000.0],
        [tgl, "Pengeluaran", "Keinginan", "Gorengan & Es Teh", 15000.0],
        [tgl, "Pengeluaran", "Keinginan", "Kopi Kekinian", 28000.0],
        [tgl, "Pengeluaran", "Keinginan", "Jajan Minimarket", 22000.0],
        [tgl, "Pengeluaran", "Keinginan", "Checkout Barang Lucu", 35000.0],
        [tgl, "Pengeluaran", "Keinginan", "Martabak Mini", 20000.0],
        [tgl, "Pengeluaran", "Keinginan", "Kopi Pagi", 18000.0],
        [tgl, "Pengeluaran", "Keinginan", "Top Up Game", 40000.0],
        [tgl, "Pengeluaran", "Keinginan", "Minuman Boba", 27000.0],
        [tgl, "Pengeluaran", "Keinginan", "Seblak & Cilok", 20000.0],
    ]
    simpan_csv(demo)
    return demo


# Fungsi pembantu untuk mencetak satu baris tabel berbingkai dengan lebar 80 karakter
def cetak_baris_tabel(no, tgl, jenis, kat, ket, nom):
    print(f"│ {str(no):>3} │ {tgl:<10} │ {jenis:<6} │ {kat:<15} │ {ket:<14} │ {nom:>13} │")


# Fungsi untuk menampilkan riwayat transaksi dalam tabel rapi memakai pandas DataFrame
def tampilkan_tabel(daftar_transaksi):
    tampilkan_header("DAFTAR RIWAYAT TRANSAKSI", f"Total Data Tersimpan: {len(daftar_transaksi)} Transaksi")
    if len(daftar_transaksi) == 0:
        print("┌" + ("─" * (LEBAR_LAYAR - 2)) + "┐")
        print("│ " + "Data transaksi masih kosong. Pilih opsi [4] untuk muat data contoh.".ljust(LEBAR_LAYAR - 4) + " │")
        print("└" + ("─" * (LEBAR_LAYAR - 2)) + "┘")
        return

    # Menyiapkan baris data untuk tabel dan menghitung total masuk/keluar
    baris = []
    total_masuk = 0.0
    total_keluar = 0.0
    indeks = 0

    for t in daftar_transaksi:
        if t[1] == "Pemasukan":
            jenis_singkat = "Masuk"
            total_masuk += float(t[4])
        else:
            jenis_singkat = "Keluar"
            total_keluar += float(t[4])

        baris.append([
            indeks,
            potong_teks(t[0][:10], 10),
            jenis_singkat,
            potong_teks(t[2], 15),
            potong_teks(t[3], 14),
            format_rupiah(t[4])
        ])
        indeks += 1

    # Garis bingkai tabel dengan lebar kolom pas 80 karakter (3 + 10 + 6 + 15 + 14 + 13 + 19 = 80)
    garis_atas = "┌─────┬────────────┬────────┬─────────────────┬────────────────┬───────────────┐"
    garis_tengah = "├─────┼────────────┼────────┼─────────────────┼────────────────┼───────────────┤"
    garis_bawah = "└─────┴────────────┴────────┴─────────────────┴────────────────┴───────────────┘"

    print(garis_atas)
    cetak_baris_tabel("No", "Tanggal", "Jenis", "Kategori", "Keterangan", "Nominal")
    print(garis_tengah)

    if PANDAS_ADA:
        # Menyimpan data ke DataFrame pandas lalu menampilkan tiap barisnya dalam bingkai tabel
        df = pd.DataFrame(baris, columns=["No", "Tanggal", "Jenis", "Kategori", "Keterangan", "Nominal"])
        for i in range(len(df)):
            row = df.iloc[i]
            cetak_baris_tabel(row["No"], row["Tanggal"], row["Jenis"], row["Kategori"], row["Keterangan"], row["Nominal"])
    else:
        # Cadangan perulangan list biasa jika library pandas belum terinstal
        for row in baris:
            cetak_baris_tabel(row[0], row[1], row[2], row[3], row[4], row[5])

    print(garis_bawah)
    ringkas = f"  Pemasukan: {format_rupiah(total_masuk)}  |  Pengeluaran: {format_rupiah(total_keluar)}"
    print(ringkas)


# Fungsi untuk mencari transaksi berdasarkan kata kunci pada keterangan atau kategori
def cari_transaksi(daftar_transaksi, kata_kunci):
    kunci = kata_kunci.lower().strip()
    hasil = []

    indeks = 0
    for t in daftar_transaksi:
        # Pencarian dibuat huruf kecil semua (.lower()) agar tidak sensitif huruf besar/kecil
        if kunci in t[3].lower() or kunci in t[2].lower():
            if t[1] == "Pemasukan":
                jenis_singkat = "Masuk"
            else:
                jenis_singkat = "Keluar"
            hasil.append([
                indeks,
                potong_teks(t[0][:10], 10),
                jenis_singkat,
                potong_teks(t[2], 15),
                potong_teks(t[3], 14),
                format_rupiah(t[4])
            ])
        indeks += 1

    print(f"\n  Hasil pencarian untuk '{kata_kunci}' ({len(hasil)} ditemukan):")
    if len(hasil) == 0:
        print("  > Tidak ada transaksi yang cocok dengan kata kunci tersebut.")
        return

    print("┌─────┬────────────┬────────┬─────────────────┬────────────────┬───────────────┐")
    cetak_baris_tabel("No", "Tanggal", "Jenis", "Kategori", "Keterangan", "Nominal")
    print("├─────┼────────────┼────────┼─────────────────┼────────────────┼───────────────┤")
    for row in hasil:
        cetak_baris_tabel(row[0], row[1], row[2], row[3], row[4], row[5])
    print("└─────┴────────────┴────────┴─────────────────┴────────────────┴───────────────┘")


# Fungsi untuk menghapus satu data transaksi berdasarkan nomor indeks menggunakan metode pop()
def hapus_transaksi(daftar_transaksi, indeks):
    try:
        hapus = daftar_transaksi.pop(indeks)
        # Menyimpan ulang perubahan list ke file CSV agar data yang terhapus tidak muncul lagi
        simpan_csv(daftar_transaksi)
        print(f"  > Transaksi '{hapus[3]}' ({format_rupiah(hapus[4])}) berhasil dihapus.")
    except IndexError:
        print("  ! Nomor indeks tidak ditemukan.")
