from data_konstanta import (
    PROFIL_ANGGARAN, buat_progress_bar, format_rupiah, tampilkan_header,
    buka_kotak, isi_kotak, garis_kotak, tutup_kotak
)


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

    tampilkan_header("LAPORAN & ANALISIS KEUANGAN", f"Profil Anggaran: {nama_profil}")

    # Bagian 1: Ringkasan arus kas masuk, keluar, dan sisa saldo
    buka_kotak("RINGKASAN ARUS KAS")
    isi_kotak(f"Total Pemasukan    : {format_rupiah(masuk)}")
    isi_kotak(f"Total Pengeluaran  : {format_rupiah(total_keluar)}")
    isi_kotak(f"Sisa Uang (Saldo)  : {format_rupiah(sisa)}")
    garis_kotak()

    # Cek kondisi apakah pemasukan masih 0 atau sudah ada transaksi
    if masuk == 0:
        isi_kotak("Status Keuangan    : BELUM ADA DATA PEMASUKAN")
        tutup_kotak()
        print("\n  Catatan: Tambahkan data pemasukan dulu untuk melihat analisis rasio.")
        return

    # Menentukan status kesehatan keuangan berdasarkan sisa uang
    if sisa > 0:
        isi_kotak("Status Keuangan    : SURPLUS (Keuangan dalam kondisi aman)")
    elif sisa == 0:
        isi_kotak("Status Keuangan    : IMPAS (Pemasukan habis terpakai)")
    else:
        isi_kotak("Status Keuangan    : DEFISIT (Pengeluaran melebihi pemasukan!)")
    tutup_kotak()

    # Bagian 2: Perbandingan realisasi pengeluaran dengan batas maksimal profil
    print()
    buka_kotak("REALISASI ANGGARAN PER KATEGORI")
    # Menghitung batas maksimal anggaran (pemasukan dikali persentase rasio)
    rincian = [
        ("Kebutuhan Pokok", masuk * r_pokok, pokok, r_pokok * 100),
        ("Keinginan", masuk * r_ingin, ingin, r_ingin * 100),
        ("Tabungan", masuk * r_tabung, tabung, r_tabung * 100)
    ]

    isi_kotak(f"{'Kategori':<15} {'Terpakai':>13} / {'Batas':<13}  {'Progres':<17}  {'Ket'}")
    garis_kotak()

    # Menampilkan perbandingan uang terpakai dengan batas maksimal beserta progress bar
    for nama, batas, pakai, p_target in rincian:
        if batas > 0:
            persen = (pakai / batas) * 100
        else:
            persen = 0
        bar = buat_progress_bar(persen, lebar=12)

        # Percabangan untuk menandai apakah pengeluaran melebihi batas profil
        if nama == "Tabungan":
            if pakai >= batas:
                ket = "Tercapai"
            else:
                ket = "Kurang"
        else:
            if pakai > batas:
                ket = "Over!"
            else:
                ket = "Aman"

        isi_kotak(f"{nama:<15} {format_rupiah(pakai):>13} / {format_rupiah(batas):<13}  {bar}  {ket}")

    garis_kotak()
    isi_kotak(f"Target Rasio Aktif : Pokok {r_pokok*100:.0f}% | Keinginan {r_ingin*100:.0f}% | Tabungan {r_tabung*100:.0f}%")
    tutup_kotak()

    # Bagian 3: Analisis pengeluaran terbesar & deteksi jajan kecil (kebocoran mikro)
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

    print()
    buka_kotak("ANALISIS PENGELUARAN & KEBOCORAN MIKRO")
    if len(daftar_keluar) == 0:
        isi_kotak("Belum ada catatan pengeluaran.")
        tutup_kotak()
        return

    # Mengurutkan list pengeluaran dari nominal terbesar ke terkecil (descending)
    daftar_keluar.sort(reverse=True)
    isi_kotak("Top 3 Pengeluaran Terbesar:")
    nomor = 1
    for item in daftar_keluar[:3]:
        label_item = f"{nomor}. {item[1]} ({item[2]})"
        isi_kotak(f"  {label_item:<45} {format_rupiah(item[0]):>18}")
        nomor += 1

    garis_kotak()
    # Mengambil pengeluaran paling kecil (urutan terakhir) menggunakan indeks negatif [-1]
    terkecil = daftar_keluar[-1]
    isi_kotak(f"Pengeluaran Terkecil  : {terkecil[1]} ({format_rupiah(terkecil[0])})")
    isi_kotak(f"Jajan Kecil (< 50rb)  : {jajan_kecil} kali transaksi (Total {format_rupiah(total_jajan)})")
    garis_kotak()

    # Memberi peringatan jika frekuensi jajan kecil lebih dari 10 kali
    if jajan_kecil > 10:
        isi_kotak("Status Kebocoran      : WASPADA - Terlalu sering jajan kecil!")
    else:
        isi_kotak("Status Kebocoran      : AMAN - Pengeluaran kecil masih terkendali.")
    tutup_kotak()
