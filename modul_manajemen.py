import csv
import os
import datetime
from data_konstanta import NAMA_FILE, format_rupiah, tampilkan_header

try:
    import pandas as pd
    PANDAS_ADA = True
except ImportError:
    PANDAS_ADA = False


def simpan_csv(daftar_transaksi):
    with open(NAMA_FILE, mode="w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["Tanggal", "Jenis", "Kategori", "Keterangan", "Nominal"])
        for trx in daftar_transaksi:
            writer.writerow(trx)


def muat_csv():
    if not os.path.exists(NAMA_FILE):
        return []

    data = []
    with open(NAMA_FILE, mode="r", newline="", encoding="utf-8") as file:
        reader = csv.reader(file)
        next(reader, None)
        for row in reader:
            if len(row) == 5:
                data.append([row[0], row[1], row[2], row[3], float(row[4])])
    return data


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


def tampilkan_tabel(daftar_transaksi):
    tampilkan_header(f"DAFTAR RIWAYAT TRANSAKSI ({len(daftar_transaksi)} DATA)")
    if len(daftar_transaksi) == 0:
        print("Data transaksi masih kosong. Gunakan opsi [4] untuk muat data contoh.")
        return

    if PANDAS_ADA:
        baris = []
        for t in daftar_transaksi:
            baris.append([t[0], t[1], t[2], t[3], format_rupiah(t[4])])
        df = pd.DataFrame(baris, columns=["Tanggal", "Jenis", "Kategori", "Keterangan", "Nominal"])
        print(df.to_string())
    else:
        print(f"{'No':<4} | {'Tanggal':<16} | {'Jenis':<11} | {'Kategori':<15} | {'Keterangan':<20} | {'Nominal'}")
        print("-" * 86)
        indeks = 0
        for t in daftar_transaksi:
            print(f"{indeks:<4} | {t[0]:<16} | {t[1]:<11} | {t[2]:<15} | {t[3]:<20} | {format_rupiah(t[4])}")
            indeks += 1


def cari_transaksi(daftar_transaksi, kata_kunci):
    kunci = kata_kunci.lower().strip()
    ketemu = False
    print(f"\nHasil pencarian '{kata_kunci}':")

    indeks = 0
    for t in daftar_transaksi:
        if kunci in t[3].lower() or kunci in t[2].lower():
            print(f"  [{indeks}] {t[3]} ({t[2]}) - {format_rupiah(t[4])}")
            ketemu = True
        indeks += 1

    if not ketemu:
        print("  Tidak ada transaksi yang cocok.")


def hapus_transaksi(daftar_transaksi, indeks):
    try:
        hapus = daftar_transaksi.pop(indeks)
        simpan_csv(daftar_transaksi)
        print(f"[SUKSES] '{hapus[3]}' berhasil dihapus.")
    except IndexError:
        print("[ERROR] Nomor indeks tidak ditemukan.")