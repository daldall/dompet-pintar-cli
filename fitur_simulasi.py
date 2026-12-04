import math
import datetime
from data_konstanta import (
    NAMA_BULAN, buat_progress_bar, format_rupiah,
    buka_kotak, isi_kotak, garis_kotak, tutup_kotak
)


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
        print("\n  ! Target tidak akan tercapai jika setoran bulanan Rp 0.")
        return

    # Perulangan while untuk menghitung akumulasi tabungan + bunga tiap bulan sampai target tercapai
    while saldo < target[1]:
        bulan += 1
        saldo = saldo + nabung_bulanan + (saldo * bunga_bln)
        # Batas maksimal simulasi 600 bulan (50 tahun) agar program tidak macet
        if bulan >= 600:
            print("\n  ! Waktu menabung lebih dari 50 tahun. Perbesar setoran bulanan!")
            return

    # Menghitung perkiraan bulan dan tahun tercapainya target memakai modul datetime & tuple NAMA_BULAN
    sekarang = datetime.datetime.now()
    total_bln = sekarang.month + bulan
    tahun_jadi = sekarang.year + (total_bln - 1) // 12
    bulan_jadi = ((total_bln - 1) % 12) + 1
    waktu_str = f"{NAMA_BULAN[bulan_jadi - 1]} {tahun_jadi}"

    print()
    buka_kotak("HASIL SIMULASI TARGET TABUNGAN")
    isi_kotak(f"Barang Impian   : {target[0]}")
    isi_kotak(f"Harga Target    : {format_rupiah(target[1])}")
    isi_kotak(f"Saldo Awal      : {format_rupiah(saldo_awal)}")
    isi_kotak(f"Setoran / Bulan : {format_rupiah(nabung_bulanan)} (Bunga {bunga_tahunan}% / tahun)")
    garis_kotak()
    isi_kotak(f"Estimasi Waktu  : {bulan} bulan (Tercapai pada {waktu_str})")
    isi_kotak(f"Perkiraan Saldo : {format_rupiah(saldo)}")
    isi_kotak(f"Progres Target  : {buat_progress_bar(100)}")
    tutup_kotak()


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
        total_bunga = total_bayar - pokok

        print()
        buka_kotak("HASIL PERHITUNGAN CICILAN")
        isi_kotak(f"Pokok Pinjaman  : {format_rupiah(pokok)}")
        isi_kotak(f"Tenor / Bunga   : {tenor} bulan ({tenor/12:.1f} tahun) | Bunga {bunga_tahunan}% / tahun")
        garis_kotak()
        isi_kotak(f"Cicilan / Bulan : {format_rupiah(cicilan)}")
        isi_kotak(f"Total Bayar     : {format_rupiah(total_bayar)} (Bunga: {format_rupiah(total_bunga)})")
        garis_kotak()

        # Mengecek rasio cicilan terhadap total pemasukan bulanan
        if pemasukan_bulanan <= 0:
            isi_kotak("Cek Batas 30%   : Input pemasukan dulu agar batas aman bisa dihitung.")
        else:
            rasio = (cicilan / pemasukan_bulanan) * 100
            batas_aman = pemasukan_bulanan * 0.30
            bar_utang = buat_progress_bar(rasio)

            isi_kotak(f"Pemasukan Aktif : {format_rupiah(pemasukan_bulanan)}")
            isi_kotak(f"Batas Aman 30%  : {format_rupiah(batas_aman)} / bulan")
            isi_kotak(f"Rasio Cicilan   : {bar_utang} ({rasio:.1f}% dari pemasukan)")

            # Batas sehat cicilan utang maksimal adalah 30% dari pemasukan
            if rasio > 30:
                isi_kotak("Status Cicilan  : BERISIKO - Cicilan melebihi batas aman 30%!")
            else:
                isi_kotak("Status Cicilan  : AMAN - Cicilan masih dalam batas sehat.")
        tutup_kotak()

    except ZeroDivisionError as err:
        print(f"\n  ! Error: {err}")
    except OverflowError:
        print("\n  ! Error: Angka tenor atau bunga terlalu besar! Gunakan tenor maksimal 360 bulan.")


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

    print()
    buka_kotak(f"HASIL SIMULASI DARURAT (PEMASUKAN TURUN {persen_turun:.0f}%)")
    isi_kotak(f"Pemasukan Awal  : {format_rupiah(masuk)}")
    isi_kotak(f"Pemasukan Baru  : {format_rupiah(masuk_baru)}")
    isi_kotak(f"Kebutuhan Pokok : {format_rupiah(pokok)}")
    garis_kotak()

    # Membandingkan pemasukan baru dengan biaya kebutuhan pokok wajib
    if masuk_baru >= pokok:
        isi_kotak(f"Kondisi Bulanan : AMAN (Masih sisa {format_rupiah(masuk_baru - pokok)})")
    else:
        isi_kotak(f"Kondisi Bulanan : KRITIS (Kurang {format_rupiah(pokok - masuk_baru)})")

    # Menghitung berapa bulan dana darurat bisa menutupi kebutuhan pokok jika tidak ada pemasukan
    if pokok > 0:
        tahan_bulan = dana_darurat / pokok
        persen_ideal = (tahan_bulan / 6.0) * 100
        isi_kotak(f"Dana Darurat    : {format_rupiah(dana_darurat)} (Bertahan {tahan_bulan:.1f} bulan)")
        isi_kotak(f"Ideal (6 Bulan) : {buat_progress_bar(persen_ideal)}")
    else:
        isi_kotak("Dana Darurat    : Belum ada catatan pengeluaran Kebutuhan Pokok.")
    tutup_kotak()
