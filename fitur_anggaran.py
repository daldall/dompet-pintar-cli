from data_konstanta import PROFIL_ANGGARAN, buat_progress_bar, format_rupiah, tampilkan_header


# Fungsi untuk menjumlahkan total pemasukan dan pengeluaran berdasarkan 3 kategori anggaran
def hitung_rekap(daftar_transaksi):
    masuk = 0.0
    pokok = 0.0
    ingin = 0.0
    tabung = 0.0

    # Perulangan untuk membaca setiap baris transaksi di dalam list
    for trx in daftar_transaksi:
        jenis = trx[1]
        kategori = trx[2]
        nominal = float(trx[4])

        # Percabangan untuk mengelompokkan nominal ke masing-masing variabel
        if jenis == "Pemasukan":
            masuk += nominal
        elif kategori == "Kebutuhan Pokok":
            pokok += nominal
        elif kategori == "Keinginan":
            ingin += nominal
        elif kategori == "Tabungan":
            tabung += nominal

    return masuk, pokok, ingin, tabung


# Fungsi Menu 2: menampilkan laporan status keuangan, rasio anggaran, Top 3 pengeluaran, & deteksi kebocoran mikro
def tampilkan_laporan(daftar_transaksi, indeks_profil=0):
    # Mengambil data rasio dari tuple PROFIL_ANGGARAN sesuai indeks yang aktif
    profil = PROFIL_ANGGARAN[indeks_profil]
    nama_profil = profil[0]
    r_pokok = profil[1]
    r_ingin = profil[2]
    r_tabung = profil[3]

    # Memanggil fungsi hitung_rekap untuk mendapatkan total masing-masing pos
    masuk, pokok, ingin, tabung = hitung_rekap(daftar_transaksi)
    total_keluar = pokok + ingin + tabung
    sisa = masuk - total_keluar

    tampilkan_header(f"LAPORAN KEUANGAN - PROFIL {nama_profil}")
    print(f"Total Pemasukan   : {format_rupiah(masuk)}")
    print(f"Total Pengeluaran : {format_rupiah(total_keluar)}")
    print(f"Sisa Uang         : {format_rupiah(sisa)}")

    # Cek kondisi apakah pemasukan masih 0 atau sudah ada transaksi
    if masuk == 0:
        print("Status Keuangan   : BELUM ADA DATA PEMASUKAN")
        return

    # Menentukan status kesehatan keuangan berdasarkan sisa uang
    if sisa > 0:
        print("Status Keuangan   : SURPLUS (Keuangan Aman)")
    elif sisa == 0:
        print("Status Keuangan   : IMPAS (Pas-pasan)")
    else:
        print("Status Keuangan   : DEFISIT (Pengeluaran Lebih Besar!)")

    print("-" * 62)
    # Menghitung batas maksimal anggaran (pemasukan dikali persentase rasio)
    rincian = [
        ("Kebutuhan Pokok", masuk * r_pokok, pokok),
        ("Keinginan", masuk * r_ingin, ingin),
        ("Tabungan", masuk * r_tabung, tabung)
    ]

    # Menampilkan perbandingan uang terpakai dengan batas maksimal beserta progress bar
    for nama, batas, pakai in rincian:
        if batas > 0:
            persen = (pakai / batas) * 100
        else:
            persen = 0
        bar = buat_progress_bar(persen)
        ket = " -> MELEBIHI BATAS!" if pakai > batas else ""
        print(f"{nama:<16} | {format_rupiah(pakai):<13} / {format_rupiah(batas):<13} {bar}{ket}")

    # Bagian analisis pengeluaran terbesar & deteksi jajan kecil (Kebocoran mikro) untuk kategori Keinginan
    print("\n" + "=" * 62)
    print("ANALISIS PENGELUARAN & DETEKSI KEBOCORAN MIKRO".center(62))
    print("=" * 62)

    daftar_keluar = []
    jajan_kecil = 0
    total_jajan = 0.0

    # Mengumpulkan khusus transaksi pengeluaran dan menghitung frekuensi jajan < Rp 50.000
    for trx in daftar_transaksi:
        if trx[1] == "Pengeluaran":
            nom = float(trx[4])
            daftar_keluar.append([nom, trx[3], trx[2]])
            if trx[2] == "Keinginan" and nom < 50000:
                jajan_kecil += 1
                total_jajan += nom

    if len(daftar_keluar) == 0:
        print("Belum ada catatan pengeluaran.")
        return

    # Mengurutkan list pengeluaran dari nominal terbesar ke terkecil (descending)
    daftar_keluar.sort(reverse=True)
    print("Top 3 Pengeluaran Terbesar:")
    nomor = 1
    for item in daftar_keluar[:3]:
        print(f"  {nomor}. {item[1]} ({item[2]}) - {format_rupiah(item[0])}")
        nomor += 1

    # Mengambil pengeluaran paling kecil (urutan terakhir) menggunakan indeks negatif [-1]
    terkecil = daftar_keluar[-1]
    print(f"\nPengeluaran Paling Kecil : {terkecil[1]} ({format_rupiah(terkecil[0])})")
    print(f"Jajan Kecil (< Rp 50rb)  : {jajan_kecil} kali (Total {format_rupiah(total_jajan)})")
    print("-" * 62)

    # Memberi peringatan jika frekuensi jajan kecil lebih dari 10 kali
    if jajan_kecil > 10:
        print("[PERINGATAN] Kebocoran Mikro Terdeteksi! Terlalu sering jajan kecil.")
    else:
        print("[AMAN] Frekuensi jajan kecil masih terkendali.")