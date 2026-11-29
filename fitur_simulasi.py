import math
import datetime
from data_konstanta import buat_progress_bar, format_rupiah


# Fungsi simulasi menabung untuk barang impian (memakai default argument & perulangan while)
def simulasi_wishlist(nama_barang, harga_target, nabung_bulanan, saldo_awal=0, bunga_tahunan=4):
    # Simpan nama barang dan harga target ke dalam tuple agar nilainya tetap
    target = (nama_barang, harga_target)
    saldo = saldo_awal
    bulan = 0
    # Menghitung bunga per bulan dari bunga tahunan
    bunga_bln = (bunga_tahunan / 100.0) / 12

    # Mencegah perulangan tanpa henti (infinite loop) jika setoran bulanan Rp 0
    if saldo < target[1] and nabung_bulanan <= 0 and (saldo <= 0 or bunga_bln <= 0):
        print("\n[PERINGATAN] Target tidak akan tercapai jika setoran bulanan Rp 0.")
        return

    # Perulangan while untuk menghitung akumulasi tabungan + bunga tiap bulan sampai target tercapai
    while saldo < target[1]:
        bulan += 1
        saldo = saldo + nabung_bulanan + (saldo * bunga_bln)
        # Batas maksimal simulasi 600 bulan (50 tahun) agar program tidak macet
        if bulan >= 600:
            print("\n[PERINGATAN] Waktu menabung lebih dari 50 tahun. Perbesar tabungan bulanan!")
            return

    # Menghitung perkiraan bulan dan tahun tercapainya target memakai modul datetime
    sekarang = datetime.datetime.now()
    total_bln = sekarang.month + bulan
    tahun_jadi = sekarang.year + (total_bln - 1) // 12
    bulan_jadi = ((total_bln - 1) % 12) + 1
    waktu_str = datetime.date(tahun_jadi, bulan_jadi, 1).strftime("%B %Y")

    print("\n" + "-" * 62)
    print("HASIL SIMULASI TARGET TABUNGAN")
    print("-" * 62)
    print(f"Target Barang   : {target[0]} ({format_rupiah(target[1])})")
    print(f"Nabung / Bulan  : {format_rupiah(nabung_bulanan)} (Bunga {bunga_tahunan}%/tahun)")
    print(f"Estimasi Waktu  : {bulan} bulan (Tercapai pada {waktu_str})")
    print(f"Progres Akhir   : {buat_progress_bar(100)}")
    print("-" * 62)


# Fungsi menghitung cicilan per bulan (memakai math.pow) dan mengecek batas aman 30% pemasukan
def hitung_cicilan(pokok, tenor, pemasukan_bulanan, bunga_tahunan=5):
    # Blok try-except untuk mencegah error pembagian nol atau angka pangkat terlalu besar
    try:
        if tenor <= 0:
            raise ZeroDivisionError("Tenor cicilan tidak boleh 0 bulan.")

        r = (bunga_tahunan / 100.0) / 12
        if r > 0:
            # Menghitung pangkat (1 + r)^tenor menggunakan fungsi pow dari modul math
            faktor = math.pow(1 + r, tenor)
            cicilan = pokok * (r * faktor) / (faktor - 1)
        else:
            cicilan = pokok / tenor

        total_bayar = cicilan * tenor

        print("\n" + "-" * 62)
        print("HASIL PERHITUNGAN CICILAN & CEK BATAS AMAN")
        print("-" * 62)
        print(f"Cicilan / Bulan : {format_rupiah(cicilan)} (Selama {tenor} bulan)")
        print(f"Total Bayar     : {format_rupiah(total_bayar)}")

        # Mengecek rasio cicilan terhadap total pemasukan bulanan
        if pemasukan_bulanan <= 0:
            print("[INFO] Input data pemasukan dulu agar batas aman 30% bisa dicek.")
        else:
            rasio = (cicilan / pemasukan_bulanan) * 100
            batas_aman = pemasukan_bulanan * 0.30
            print(f"Batas Aman 30%  : {format_rupiah(batas_aman)} (dari pemasukan {format_rupiah(pemasukan_bulanan)})")
            print(f"Persentase Utang: {rasio:.1f}% dari pemasukan")

            # Batas sehat cicilan utang maksimal adalah 30% dari pemasukan
            if rasio > 30:
                print("[BAHAYA] Cicilan melebihi 30% pemasukan! Tidak disarankan.")
            else:
                print("[AMAN] Cicilan masih dalam batas sehat.")
        print("-" * 62)

    except ZeroDivisionError as err:
        print(f"[ERROR] {err}")
    except OverflowError:
        print("[ERROR] Angka tenor atau bunga terlalu besar! Gunakan tenor maksimal 360 bulan.")


# Fungsi simulasi ketahanan keuangan saat pemasukan berkurang & menghitung ketahanan dana darurat
def simulasi_dana_darurat(daftar_transaksi, persen_turun=25, dana_darurat=0):
    masuk = 0.0
    pokok = 0.0

    # Mengambil total pemasukan dan total pengeluaran kebutuhan pokok dari daftar transaksi
    for trx in daftar_transaksi:
        if trx[1] == "Pemasukan":
            masuk += float(trx[4])
        elif trx[1] == "Pengeluaran" and trx[2] == "Kebutuhan Pokok":
            pokok += float(trx[4])

    # Menghitung sisa pemasukan setelah dikurangi persentase penurunan
    masuk_baru = masuk * (1 - (persen_turun / 100.0))

    print("\n" + "-" * 62)
    print(f"HASIL SIMULASI KONDISI DARURAT (PEMASUKAN TURUN {persen_turun:.0f}%)")
    print("-" * 62)
    print(f"Pemasukan Baru  : {format_rupiah(masuk_baru)}")
    print(f"Kebutuhan Pokok : {format_rupiah(pokok)}")

    # Membandingkan pemasukan baru dengan biaya kebutuhan pokok wajib
    if masuk_baru >= pokok:
        print(f"Kondisi Bulanan : AMAN (Masih sisa {format_rupiah(masuk_baru - pokok)})")
    else:
        print(f"Kondisi Bulanan : KRITIS (Kurang {format_rupiah(pokok - masuk_baru)})")

    # Menghitung berapa bulan dana darurat bisa menutupi kebutuhan pokok jika tidak ada pemasukan
    if pokok > 0:
        tahan_bulan = dana_darurat / pokok
        print(f"Dana Darurat    : Bertahan {tahan_bulan:.1f} bulan jika tidak ada pemasukan.")
    else:
        print("Dana Darurat    : Belum ada catatan pengeluaran Kebutuhan Pokok.")
    print("-" * 62)