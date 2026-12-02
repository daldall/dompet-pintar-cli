import datetime
import time

# Mengimpor konstanta dan fungsi dari 4 modul lainnya
from data_konstanta import (
    PROFIL_ANGGARAN, KATEGORI_KELUAR, bersihkan_layar, format_rupiah, tampilkan_header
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
            print(f"[INPUT SALAH] Masukkan angka ({min_angka}-{max_angka}), bukan huruf/simbol! ({err})")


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
            print(f"[INPUT SALAH] Masukkan bilangan bulat yang benar! ({err})")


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
            print(f"[INPUT SALAH] Masukkan angka yang valid! ({err})")


# Fungsi untuk meminta konfirmasi huruf tertentu (misalnya y/t atau y/u/b)
def tanya_ulang(pesan, pilihan_valid=("y", "t")):
    while True:
        jawab = input(pesan).strip().lower()
        if jawab in pilihan_valid:
            return jawab
        print(f"[INPUT SALAH] Ketik salah satu huruf berikut: {' / '.join(pilihan_valid)}")


# Fungsi Menu 1: mencatat pemasukan atau pengeluaran baru lalu menyimpannya ke file CSV
def menu_transaksi(daftar_transaksi):
    while True:
        bersihkan_layar()
        tampilkan_header("TAMBAH TRANSAKSI BARU")
        print("[1] Pemasukan    [2] Pengeluaran    [0] Batal / Kembali")
        pilih = input_menu("\nPilih jenis (0-2): ", 0, 2)

        if pilih == 0:
            return

        # Menentukan jenis dan kategori transaksi
        if pilih == 1:
            jenis = "Pemasukan"
            kategori = "Pemasukan"
        else:
            jenis = "Pengeluaran"
            print("\nKategori: [1] Kebutuhan Pokok  [2] Keinginan  [3] Tabungan  [0] Ulangi")
            kat = input_menu("Pilih kategori (0-3): ", 0, 3)
            if kat == 0:
                continue
            kategori = KATEGORI_KELUAR[kat - 1]

        ket = input("Keterangan transaksi (contoh: Gaji, Makan, Kopi) : ").strip()
        if ket == "":
            ket = "Transaksi"
        nom = input_nominal("Nominal uang (dalam Rupiah, contoh: 50000)      : ", boleh_nol=False)

        # Menampilkan ringkasan data untuk dicek ulang sebelum disimpan
        print("\n--- CEK ULANG DATA TRANSAKSI ---")
        print(f"Jenis      : {jenis}")
        print(f"Kategori   : {kategori}")
        print(f"Keterangan : {ket}")
        print(f"Nominal    : {format_rupiah(nom)}")
        cek = tanya_ulang("Data sudah benar? [y = Simpan | u = Ulangi | b = Batal]: ", ("y", "u", "b"))

        if cek == "u":
            continue
        elif cek == "b":
            print("[DIBATALKAN] Transaksi tidak jadi disimpan.")
            time.sleep(1)
            return

        # Mengambil waktu saat ini, menambahkan ke list, lalu simpan ke CSV
        tgl = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
        daftar_transaksi.append([tgl, jenis, kategori, ket, nom])
        simpan_csv(daftar_transaksi)
        print(f"[SUKSES] {jenis} '{ket}' ({format_rupiah(nom)}) tersimpan!")

        if tanya_ulang("\nIngin tambah transaksi lagi? (y/t): ", ("y", "t")) == "t":
            break


# Fungsi Menu 3: menjalankan 3 kalkulator simulasi (wishlist, cicilan aman 30%, dan dana darurat)
def menu_simulasi(daftar_transaksi):
    while True:
        bersihkan_layar()
        tampilkan_header("SIMULASI TABUNGAN & CICILAN")
        print("[1] Simulasi Target Tabungan (Wishlist)")
        print("[2] Hitung Cicilan & Cek Aman (Maksimal 30% Gaji)")
        print("[3] Simulasi Kondisi Darurat (Jika Pemasukan Turun)")
        print("[0] Kembali ke Menu Utama")
        sub = input_menu("\nPilih simulasi (0-3): ", 0, 3)

        if sub == 0:
            return

        while True:
            bersihkan_layar()
            # Sub-menu 1: Simulasi menabung untuk membeli barang impian
            if sub == 1:
                tampilkan_header("SIMULASI TARGET TABUNGAN (WISHLIST)")
                print("(Program akan menghitung berapa bulan target barang tercapai)\n")
                nama = input("Nama barang impian (contoh: Laptop Baru)              : ").strip()
                if nama == "":
                    nama = "Laptop Baru"
                harga = input_nominal("Total harga barang target (Rupiah, contoh: 8000000)  : ", boleh_nol=False)
                nabung = input_nominal("Sanggup nabung berapa per bulan (Rupiah)             : ", boleh_nol=False)
                awal = input_nominal("Saldo tabungan awal saat ini (Rupiah, Enter = 0)     : ", default=0, boleh_nol=True)
                bunga = input_nominal("Bunga tabungan per tahun dalam % (Enter = 4)         : ", default=4, boleh_nol=True, maksimal=100)

                print(f"\nCek Ulang -> Target: {format_rupiah(harga)} | Nabung: {format_rupiah(nabung)}/bln | Awal: {format_rupiah(awal)} | Bunga: {bunga}%/thn")
                cek = tanya_ulang("Hitung sekarang? [y = Ya | u = Ulangi angka | b = Batal]: ", ("y", "u", "b"))
                if cek == "u":
                    continue
                elif cek == "b":
                    break
                simulasi_wishlist(nama, harga, nabung, awal, bunga)

            # Sub-menu 2: Menghitung cicilan bulanan dan mengecek batas aman 30% dari pemasukan
            elif sub == 2:
                tampilkan_header("HITUNG CICILAN & CEK BATAS AMAN")
                print("(Cicilan per bulan akan dihitung otomatis oleh program)\n")
                pokok = input_nominal("Total harga barang / pinjaman (Rupiah)                    : ", boleh_nol=False)
                tenor = input_bulat("Lama cicilan / tenor (satuan BULAN, contoh: 12 = 1 tahun) : ", minimal=1, maksimal=360)
                bunga = input_nominal("Bunga pinjaman per tahun dalam % (contoh: 5, Enter = 5)   : ", default=5, boleh_nol=True, maksimal=100)

                print(f"\nCek Ulang -> Pinjaman: {format_rupiah(pokok)} | Lama: {tenor} bln ({tenor/12:.1f} thn) | Bunga: {bunga}%/thn")
                cek = tanya_ulang("Hitung cicilan per bulan sekarang? [y = Ya | u = Ulangi | b = Batal]: ", ("y", "u", "b"))
                if cek == "u":
                    continue
                elif cek == "b":
                    break
                masuk, _, _, _ = hitung_rekap(daftar_transaksi)
                hitung_cicilan(pokok, tenor, masuk, bunga)

            # Sub-menu 3: Simulasi ketahanan keuangan saat pemasukan berkurang
            elif sub == 3:
                tampilkan_header("SIMULASI KONDISI DARURAT")
                print("(Menguji ketahanan keuangan jika pemasukan berkurang)\n")
                turun = input_nominal("Skenario pemasukan turun berapa % (contoh: 25, Enter = 25) : ", default=25, boleh_nol=True, maksimal=100)
                darurat = input_nominal("Total uang dana darurat saat ini (Rupiah, Enter = 0)       : ", default=0, boleh_nol=True)

                print(f"\nCek Ulang -> Skenario turun: {turun}% | Dana darurat: {format_rupiah(darurat)}")
                cek = tanya_ulang("Hitung sekarang? [y = Ya | u = Ulangi angka | b = Batal]: ", ("y", "u", "b"))
                if cek == "u":
                    continue
                elif cek == "b":
                    break
                simulasi_dana_darurat(daftar_transaksi, turun, darurat)

            if tanya_ulang("\nIngin ulangi simulasi ini dengan angka lain? (y/t): ", ("y", "t")) == "t":
                break


# Fungsi Menu 4: menampilkan tabel transaksi, mencari data, menghapus data, ganti rasio, & muat data demo
def menu_kelola_data(daftar_transaksi, indeks_profil):
    while True:
        bersihkan_layar()
        tampilkan_tabel(daftar_transaksi)
        print("\n" + "-" * 62)
        print("Opsi: [1] Cari  [2] Hapus  [3] Ganti Rasio  [4] Muat Data Contoh  [0] Kembali")
        aksi = input_menu("Pilih opsi (0-4): ", 0, 4)

        if aksi == 0:
            return daftar_transaksi, indeks_profil

        # Opsi 1: Cari transaksi berdasarkan kata kunci
        elif aksi == 1:
            if len(daftar_transaksi) == 0:
                print("[INFO] Data transaksi masih kosong.")
                time.sleep(1)
            else:
                while True:
                    kata = input("\nMasukkan kata kunci (contoh: kopi, makan): ")
                    cari_transaksi(daftar_transaksi, kata)
                    if tanya_ulang("Cari kata kunci lain? (y/t): ", ("y", "t")) == "t":
                        break

        # Opsi 2: Hapus transaksi berdasarkan nomor indeks tabel
        elif aksi == 2:
            if len(daftar_transaksi) == 0:
                print("[INFO] Data transaksi masih kosong, tidak ada yang bisa dihapus.")
                time.sleep(1)
            else:
                while len(daftar_transaksi) > 0:
                    batas_idx = len(daftar_transaksi) - 1
                    idx = input_bulat(f"\nNomor indeks tabel yang akan dihapus (0-{batas_idx}): ", minimal=0, maksimal=batas_idx)
                    target = daftar_transaksi[idx]
                    print(f"Data terpilih -> [{idx}] {target[3]} ({target[2]}) sebesar {format_rupiah(target[4])}")
                    cek = tanya_ulang("Yakin hapus data ini? [y = Hapus | u = Pilih nomor lain | b = Batal]: ", ("y", "u", "b"))
                    if cek == "u":
                        continue
                    elif cek == "b":
                        print("[DIBATALKAN] Penghapusan dibatalkan.")
                        time.sleep(1)
                        break
                    hapus_transaksi(daftar_transaksi, idx)
                    if len(daftar_transaksi) == 0 or tanya_ulang("Hapus data lainnya? (y/t): ", ("y", "t")) == "t":
                        break

        # Opsi 3: Mengganti profil pembagian anggaran (Seimbang, Hemat, atau Fokus Nabung)
        elif aksi == 3:
            print("\nPilih Rasio Anggaran:")
            nomor = 1
            for p in PROFIL_ANGGARAN:
                print(f"  [{nomor}] {p[0]}")
                nomor += 1
            print("  [0] Batal")
            p = input_menu("Pilih rasio (0-3): ", 0, 3)
            if p != 0:
                indeks_profil = p - 1
                print(f"[SUKSES] Rasio diganti ke {PROFIL_ANGGARAN[indeks_profil][0]}!")
                time.sleep(1)

        # Opsi 4: Mengisi 16 data contoh otomatis untuk keperluan demo presentasi
        elif aksi == 4:
            if tanya_ulang("Isi dengan 16 data contoh untuk demo? (y/t): ", ("y", "t")) == "y":
                daftar_transaksi = isi_data_demo()
                print("[SUKSES] 16 data contoh berhasil dimuat!")
                time.sleep(1)


# Fungsi utama untuk menjalankan menu beranda dan mengatur perpindahan antar menu
def jalankan_program():
    # Membaca riwayat transaksi dari file CSV saat aplikasi pertama kali dijalankan
    daftar_transaksi = muat_csv()
    indeks_profil = 0

    # Perulangan utama agar aplikasi terus berjalan sampai pengguna memilih keluar (0)
    while True:
        bersihkan_layar()
        tampilkan_header("DOMPETPINTAR CLI - CATATAN KEUANGAN & SIMULASI")

        masuk, pokok, ingin, tabung = hitung_rekap(daftar_transaksi)
        sisa_kas = masuk - (pokok + ingin + tabung)

        print(f"Profil Aktif : {PROFIL_ANGGARAN[indeks_profil][0]}")
        print(f"Jumlah Data  : {len(daftar_transaksi)} transaksi | Sisa Uang: {format_rupiah(sisa_kas)}")
        print("-" * 62)
        print("1. Tambah Transaksi (Pemasukan / Pengeluaran)")
        print("2. Cek Laporan & Analisis Keuangan")
        print("3. Simulasi Tabungan & Cicilan")
        print("4. Kelola Data & Pengaturan (Tabel, Cari, Hapus, Data Contoh)")
        print("0. Keluar Program")
        print("=" * 62)

        pilihan = input_menu("Pilih menu (0-4): ", 0, 4)

        if pilihan == 1:
            menu_transaksi(daftar_transaksi)
        elif pilihan == 2:
            bersihkan_layar()
            tampilkan_laporan(daftar_transaksi, indeks_profil)
            input("\nTekan ENTER untuk kembali ke menu utama...")
        elif pilihan == 3:
            menu_simulasi(daftar_transaksi)
        elif pilihan == 4:
            daftar_transaksi, indeks_profil = menu_kelola_data(daftar_transaksi, indeks_profil)
        elif pilihan == 0:
            if tanya_ulang("Yakin ingin keluar dari program? (y/t): ", ("y", "t")) == "y":
                print("Menyimpan data & membersihkan layar...")
                time.sleep(1)
                bersihkan_layar()
                break

#tess

# Titik awal eksekusi program saat file main.py dijalankan langsung
if __name__ == "__main__":
    jalankan_program()
    