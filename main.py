import datetime
import time

# Mengimpor konstanta dan fungsi dari 4 modul lainnya
from data_konstanta import (
    PROFIL_ANGGARAN, KATEGORI_KELUAR, bersihkan_layar, format_rupiah,
    tampilkan_header, buka_kotak, isi_kotak, garis_kotak, tutup_kotak
)
from fitur_anggaran import hitung_rekap, tampilkan_laporan
from fitur_simulasi import simulasi_wishlist, hitung_cicilan, simulasi_dana_darurat
from modul_manajemen import (
    simpan_csv, muat_csv, isi_data_demo,
    tampilkan_tabel, cari_transaksi, hapus_transaksi
)


# Fungsi untuk memvalidasi input pilihan menu (hanya menerima angka bulat sesuai rentang)
def input_menu(pesan, min_angka, max_angka):
    while True:
        teks = input(pesan).strip()
        try:
            angka = int(teks)
            if angka < min_angka or angka > max_angka:
                raise ValueError(f"Pilih angka {min_angka} sampai {max_angka}!")
            return angka
        except ValueError as err:
            print(f"  ! Input salah: masukkan angka {min_angka}-{max_angka}. ({err})")


# Fungsi untuk memvalidasi input bilangan bulat (dipakai untuk tenor bulan & nomor indeks hapus)
def input_bulat(pesan, minimal=1, maksimal=360):
    while True:
        teks = input(pesan).strip()
        try:
            nilai = int(teks)
            if nilai < minimal or nilai > maksimal:
                raise ValueError(f"Angka harus antara {minimal} sampai {maksimal}!")
            return nilai
        except ValueError as err:
            print(f"  ! Input salah: masukkan bilangan bulat yang benar. ({err})")


# Fungsi untuk memvalidasi input nominal uang dan persen (menolak huruf, negatif, dan angka ekstrem)
def input_nominal(pesan, default=None, boleh_nol=False, maksimal=1000000000000):
    while True:
        teks = input(pesan).strip()
        # Jika user langsung tekan Enter dan ada nilai default, pakai nilai default
        if teks == "" and default is not None:
            return float(default)
        try:
            if teks.lower() in ("inf", "-inf", "nan"):
                raise ValueError("Bukan angka yang valid!")
            nilai = float(teks)
            if boleh_nol and nilai < 0:
                raise ValueError("Angka tidak boleh negatif!")
            if not boleh_nol and nilai <= 0:
                raise ValueError("Angka harus lebih dari 0!")
            if nilai > maksimal:
                raise ValueError("Angka terlalu besar!")
            return nilai
        except ValueError as err:
            print(f"  ! Input salah: masukkan angka tanpa titik/huruf. ({err})")


# Fungsi untuk meminta konfirmasi huruf tertentu (misalnya y/t atau y/u/b)
def tanya_ulang(pesan, pilihan_valid=("y", "t")):
    while True:
        jawab = input(pesan).strip().lower()
        if jawab in pilihan_valid:
            return jawab
        print(f"  ! Pilihan tidak dikenal, ketik: {' / '.join(pilihan_valid)}")


# Fungsi Menu 1: mencatat pemasukan atau pengeluaran baru lalu menyimpannya ke file CSV
def menu_transaksi(daftar_transaksi):
    while True:
        bersihkan_layar()
        tampilkan_header("TAMBAH TRANSAKSI BARU", "Catat pemasukan atau pengeluaran harian Anda")

        buka_kotak("PILIH JENIS TRANSAKSI")
        isi_kotak("[1]  Pemasukan      (Gaji, uang saku, bonus, hasil usaha)")
        isi_kotak("[2]  Pengeluaran    (Belanja pokok, jajan, tabungan)")
        isi_kotak("[0]  Kembali ke Menu Utama")
        tutup_kotak()

        pilih = input_menu("\n  Pilih jenis (0-2): ", 0, 2)
        if pilih == 0:
            return

        # Menentukan jenis dan kategori transaksi
        if pilih == 1:
            jenis = "Pemasukan"
            kategori = "Pemasukan"
        else:
            jenis = "Pengeluaran"
            print()
            buka_kotak("PILIH KATEGORI PENGELUARAN")
            isi_kotak("[1]  Kebutuhan Pokok  (Makan harian, kost, transport, tagihan)")
            isi_kotak("[2]  Keinginan        (Kopi, jajan, hiburan, belanja non-pokok)")
            isi_kotak("[3]  Tabungan         (Sisihkan ke rekening tabungan / darurat)")
            isi_kotak("[0]  Ulangi pilihan jenis")
            tutup_kotak()

            kat = input_menu("\n  Pilih kategori (0-3): ", 0, 3)
            if kat == 0:
                continue
            kategori = KATEGORI_KELUAR[kat - 1]

        print()
        ket = input("  Keterangan (contoh: Gaji, Makan Siang, Kopi) : ").strip()
        if ket == "":
            ket = "Transaksi"
        nom = input_nominal("  Nominal uang (Rupiah, contoh: 50000)         : ", boleh_nol=False)

        # Menampilkan ringkasan data dalam kotak untuk dicek ulang sebelum disimpan
        print()
        buka_kotak("CEK ULANG DATA TRANSAKSI")
        isi_kotak(f"Jenis       : {jenis}")
        isi_kotak(f"Kategori    : {kategori}")
        isi_kotak(f"Keterangan  : {ket}")
        isi_kotak(f"Nominal     : {format_rupiah(nom)}")
        tutup_kotak()

        cek = tanya_ulang("\n  Simpan data ini? [y = Simpan | u = Ulangi | b = Batal]: ", ("y", "u", "b"))
        if cek == "u":
            continue
        elif cek == "b":
            print("  > Transaksi dibatalkan.")
            time.sleep(1)
            return

        # Mengambil waktu saat ini, menambahkan ke list, lalu simpan ke CSV
        tgl = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
        daftar_transaksi.append([tgl, jenis, kategori, ket, nom])
        simpan_csv(daftar_transaksi)
        print(f"  > Tersimpan: {jenis} '{ket}' sebesar {format_rupiah(nom)}.")

        if tanya_ulang("\n  Tambah transaksi lain? (y/t): ", ("y", "t")) == "t":
            break


# Fungsi Menu 3: menjalankan 3 kalkulator simulasi (wishlist, cicilan aman 30%, dan dana darurat)
def menu_simulasi(daftar_transaksi):
    while True:
        bersihkan_layar()
        tampilkan_header("SIMULASI & KALKULATOR KEUANGAN", "Rencanakan target tabungan, cicilan, dan dana darurat")

        buka_kotak("PILIH JENIS SIMULASI")
        isi_kotak("[1]  Simulasi Target Tabungan    (Hitung lama menabung barang impian)")
        isi_kotak("[2]  Hitung Cicilan & Batas 30%  (Cek apakah cicilan aman bagi gaji)")
        isi_kotak("[3]  Simulasi Kondisi Darurat    (Uji ketahanan saat pemasukan turun)")
        isi_kotak("[0]  Kembali ke Menu Utama")
        tutup_kotak()

        sub = input_menu("\n  Pilih simulasi (0-3): ", 0, 3)
        if sub == 0:
            return

        while True:
            bersihkan_layar()
            # Sub-menu 1: Simulasi menabung untuk membeli barang impian
            if sub == 1:
                tampilkan_header("SIMULASI TARGET TABUNGAN (WISHLIST)", "Menghitung berapa bulan target barang tercapai")
                print()
                nama = input("  Nama barang impian (contoh: Laptop Baru)            : ").strip()
                if nama == "":
                    nama = "Laptop Baru"
                harga = input_nominal("  Total harga barang target (Rupiah, contoh: 8000000) : ", boleh_nol=False)
                nabung = input_nominal("  Sanggup nabung per bulan (Rupiah, contoh: 500000)   : ", boleh_nol=False)
                awal = input_nominal("  Saldo tabungan awal saat ini (Enter = 0)            : ", default=0, boleh_nol=True)
                bunga = input_nominal("  Bunga tabungan per tahun dalam % (Enter = 4)        : ", default=4, boleh_nol=True, maksimal=100)

                print()
                buka_kotak("CEK ULANG PARAMETER WISHLIST")
                isi_kotak(f"Barang : {nama} | Target : {format_rupiah(harga)}")
                isi_kotak(f"Nabung : {format_rupiah(nabung)}/bln | Awal : {format_rupiah(awal)} | Bunga : {bunga}%/thn")
                tutup_kotak()

                cek = tanya_ulang("\n  Hitung sekarang? [y = Ya | u = Ulangi | b = Batal]: ", ("y", "u", "b"))
                if cek == "u":
                    continue
                elif cek == "b":
                    break
                simulasi_wishlist(nama, harga, nabung, awal, bunga)

            # Sub-menu 2: Menghitung cicilan bulanan dan mengecek batas aman 30% dari pemasukan
            elif sub == 2:
                tampilkan_header("HITUNG CICILAN & CEK BATAS AMAN", "Cicilan sehat maksimal 30% dari total pemasukan")
                print()
                pokok = input_nominal("  Total harga barang / pinjaman (Rupiah)               : ", boleh_nol=False)
                tenor = input_bulat("  Lama cicilan / tenor (BULAN, contoh: 12 = 1 tahun)  : ", minimal=1, maksimal=360)
                bunga = input_nominal("  Bunga pinjaman per tahun dalam % (Enter = 5)         : ", default=5, boleh_nol=True, maksimal=100)

                print()
                buka_kotak("CEK ULANG PARAMETER CICILAN")
                isi_kotak(f"Pinjaman : {format_rupiah(pokok)} | Tenor : {tenor} bln ({tenor/12:.1f} thn) | Bunga : {bunga}%/thn")
                tutup_kotak()

                cek = tanya_ulang("\n  Hitung cicilan sekarang? [y = Ya | u = Ulangi | b = Batal]: ", ("y", "u", "b"))
                if cek == "u":
                    continue
                elif cek == "b":
                    break
                masuk, _, _, _ = hitung_rekap(daftar_transaksi)
                hitung_cicilan(pokok, tenor, masuk, bunga)

            # Sub-menu 3: Simulasi ketahanan keuangan saat pemasukan berkurang
            elif sub == 3:
                tampilkan_header("SIMULASI KONDISI DARURAT", "Menguji ketahanan keuangan jika pemasukan menurun")
                print()
                turun = input_nominal("  Skenario pemasukan turun berapa % (Enter = 25)       : ", default=25, boleh_nol=True, maksimal=100)
                darurat = input_nominal("  Total uang dana darurat saat ini (Enter = 0)         : ", default=0, boleh_nol=True)

                print()
                buka_kotak("CEK ULANG PARAMETER DARURAT")
                isi_kotak(f"Penurunan Pemasukan : {turun:.0f}% | Dana Darurat : {format_rupiah(darurat)}")
                tutup_kotak()

                cek = tanya_ulang("\n  Hitung simulasi sekarang? [y = Ya | u = Ulangi | b = Batal]: ", ("y", "u", "b"))
                if cek == "u":
                    continue
                elif cek == "b":
                    break
                simulasi_dana_darurat(daftar_transaksi, turun, darurat)

            if tanya_ulang("\n  Ulangi simulasi ini dengan angka lain? (y/t): ", ("y", "t")) == "t":
                break


# Fungsi Menu 4: menampilkan tabel transaksi, mencari data, menghapus data, ganti rasio, & muat data demo
def menu_kelola_data(daftar_transaksi, indeks_profil):
    while True:
        bersihkan_layar()
        tampilkan_tabel(daftar_transaksi)

        print()
        buka_kotak("MENU KELOLA DATA & PENGATURAN")
        isi_kotak("[1] Cari Transaksi   [2] Hapus Transaksi   [3] Ganti Rasio Anggaran")
        isi_kotak("[4] Muat Data Contoh (16 transaksi demo)   [0] Kembali ke Menu Utama")
        tutup_kotak()

        aksi = input_menu("\n  Pilih opsi (0-4): ", 0, 4)
        if aksi == 0:
            return daftar_transaksi, indeks_profil

        # Opsi 1: Cari transaksi berdasarkan kata kunci
        elif aksi == 1:
            if len(daftar_transaksi) == 0:
                print("  > Data transaksi masih kosong.")
                time.sleep(1)
            else:
                while True:
                    kata = input("\n  Masukkan kata kunci (contoh: kopi, makan, kost): ")
                    cari_transaksi(daftar_transaksi, kata)
                    if tanya_ulang("\n  Cari kata kunci lain? (y/t): ", ("y", "t")) == "t":
                        break

        # Opsi 2: Hapus transaksi berdasarkan nomor indeks tabel
        elif aksi == 2:
            if len(daftar_transaksi) == 0:
                print("  > Data transaksi masih kosong, tidak ada yang bisa dihapus.")
                time.sleep(1)
            else:
                while len(daftar_transaksi) > 0:
                    batas_idx = len(daftar_transaksi) - 1
                    idx = input_bulat(f"\n  Masukkan No indeks tabel yang akan dihapus (0-{batas_idx}): ", minimal=0, maksimal=batas_idx)
                    target = daftar_transaksi[idx]

                    print()
                    buka_kotak("KONFIRMASI HAPUS DATA")
                    isi_kotak(f"No Indeks  : [{idx}] | Tanggal: {target[0]}")
                    isi_kotak(f"Data       : {target[3]} ({target[2]}) sebesar {format_rupiah(target[4])}")
                    tutup_kotak()

                    cek = tanya_ulang("\n  Yakin hapus? [y = Hapus | u = Pilih nomor lain | b = Batal]: ", ("y", "u", "b"))
                    if cek == "u":
                        continue
                    elif cek == "b":
                        print("  > Penghapusan dibatalkan.")
                        time.sleep(1)
                        break
                    hapus_transaksi(daftar_transaksi, idx)
                    if len(daftar_transaksi) == 0 or tanya_ulang("  Hapus data lainnya? (y/t): ", ("y", "t")) == "t":
                        break

        # Opsi 3: Mengganti profil pembagian anggaran (Seimbang, Hemat, atau Fokus Nabung)
        elif aksi == 3:
            print()
            buka_kotak("PILIH PROFIL RASIO ANGGARAN")
            nomor = 1
            for p in PROFIL_ANGGARAN:
                ket_rasio = f"Pokok {p[1]*100:.0f}% | Keinginan {p[2]*100:.0f}% | Tabungan {p[3]*100:.0f}%"
                isi_kotak(f"[{nomor}] {p[0]:<20} ({ket_rasio})")
                nomor += 1
            isi_kotak("[0] Batal")
            tutup_kotak()

            p = input_menu("\n  Pilih profil rasio (0-3): ", 0, 3)
            if p != 0:
                indeks_profil = p - 1
                print(f"  > Profil anggaran diganti ke '{PROFIL_ANGGARAN[indeks_profil][0]}'.")
                time.sleep(1)

        # Opsi 4: Mengisi 16 data contoh otomatis untuk keperluan demo presentasi
        elif aksi == 4:
            if tanya_ulang("\n  Timpa data dengan 16 data contoh untuk demo? (y/t): ", ("y", "t")) == "y":
                daftar_transaksi = isi_data_demo()
                print("  > 16 data contoh berhasil dimuat dan disimpan ke CSV.")
                time.sleep(1)


# Fungsi utama untuk menjalankan menu beranda dan mengatur perpindahan antar menu
def jalankan_program():
    # Membaca riwayat transaksi dari file CSV saat aplikasi pertama kali dijalankan
    daftar_transaksi = muat_csv()
    indeks_profil = 0

    # Perulangan utama agar aplikasi terus berjalan sampai pengguna memilih keluar (0)
    while True:
        bersihkan_layar()
        tampilkan_header("DOMPET PINTAR", "Aplikasi Catatan Keuangan, Analisis Anggaran & Simulasi")

        masuk, pokok, ingin, tabung = hitung_rekap(daftar_transaksi)
        total_keluar = pokok + ingin + tabung
        sisa_kas = masuk - total_keluar

        if masuk == 0 and total_keluar == 0:
            status_kas = "Belum ada data"
        elif sisa_kas > 0:
            status_kas = "SURPLUS"
        elif sisa_kas == 0:
            status_kas = "IMPAS"
        else:
            status_kas = "DEFISIT"

        # Kartu ringkasan keuangan di halaman beranda
        profil_aktif = PROFIL_ANGGARAN[indeks_profil]
        rasio_str = f"{profil_aktif[1]*100:.0f}% Pokok / {profil_aktif[2]*100:.0f}% Ingin / {profil_aktif[3]*100:.0f}% Tabung"

        buka_kotak("RINGKASAN KEUANGAN SAAT INI")
        isi_kotak(f"Profil Aktif  : {profil_aktif[0]} ({rasio_str})")
        isi_kotak(f"Jumlah Data   : {len(daftar_transaksi)} transaksi tersimpan")
        garis_kotak()
        isi_kotak(f"Pemasukan     : {format_rupiah(masuk):<18}  Pengeluaran : {format_rupiah(total_keluar)}")
        isi_kotak(f"Sisa Saldo    : {format_rupiah(sisa_kas):<18}  Status Kas  : {status_kas}")
        tutup_kotak()

        # Kartu daftar menu utama
        print()
        buka_kotak("MENU UTAMA")
        isi_kotak("[1]  Tambah Transaksi       (Catat pemasukan & pengeluaran baru)")
        isi_kotak("[2]  Laporan Keuangan       (Analisis rasio anggaran & kebocoran mikro)")
        isi_kotak("[3]  Simulasi & Kalkulator  (Wishlist, cicilan 30%, dan dana darurat)")
        isi_kotak("[4]  Kelola Data & Profil   (Lihat tabel, cari, hapus, atur rasio)")
        isi_kotak("[0]  Keluar Program")
        tutup_kotak()

        pilihan = input_menu("\n  Pilih menu (0-4): ", 0, 4)

        if pilihan == 1:
            menu_transaksi(daftar_transaksi)
        elif pilihan == 2:
            bersihkan_layar()
            tampilkan_laporan(daftar_transaksi, indeks_profil)
            input("\n  Tekan ENTER untuk kembali ke menu utama...")
        elif pilihan == 3:
            menu_simulasi(daftar_transaksi)
        elif pilihan == 4:
            daftar_transaksi, indeks_profil = menu_kelola_data(daftar_transaksi, indeks_profil)
        elif pilihan == 0:
            if tanya_ulang("\n  Yakin ingin keluar dari program? (y/t): ", ("y", "t")) == "y":
                print("  > Menyimpan data dan menutup aplikasi...")
                time.sleep(1)
                bersihkan_layar()
                break


# Titik awal eksekusi program saat file main.py dijalankan langsung
if __name__ == "__main__":
    jalankan_program()
