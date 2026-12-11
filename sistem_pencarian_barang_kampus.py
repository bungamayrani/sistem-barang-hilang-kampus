"""
SISTEM PENCARIAN BARANG HILANG DAN BARANG TEMUAN DI LINGKUNGAN KAMPUS
Versi 3 - penerapan Himpunan, Relasi, dan Logika Matematika (Matematika Diskrit)

MENU:
1. Cari barang (buat laporan kehilangan)
2. Masukkan barang ditemukan
3. Tandai barang sudah diambil
4. Demo analisis (himpunan, tabel kebenaran, uji skenario)
5. Keluar

================ MODEL MATEMATIKA ================
HIMPUNAN
  A = himpunan laporan kehilangan berstatus "Menunggu".
  B = himpunan barang temuan yang masih tersedia.
  An, Bn = himpunan JENIS (nama) barang pada A dan B.
  Operasi yang dihitung: An ∩ Bn, An − Bn, Bn − An, An ∪ Bn.

LOGIKA (proposisi untuk pasangan (a, b), a di A dan b di B)
  J : jenis/nama barang sama.
  W : warna sama.
  L : lokasi sama (sama persis atau salah satu memuat yang lain,
      misalnya "Parkiran" dan "Parkiran Hexagonal").
  T : 0 <= (tanggal temuan - tanggal hilang) <= 3 hari.
  C : minimal satu ciri khusus sama (irisan himpunan ciri tidak kosong).

  P(a,b) = J ∧ [ (W∧L) ∨ (W∧T) ∨ (W∧C) ∨ (L∧T) ∨ (L∧C) ∨ (T∧C) ]
  Artinya: jenis wajib sama DAN minimal dua dari empat kondisi lain benar.

RELASI
  R = {(a,b) ∈ A×B | P(a,b) benar}, R ⊆ A×B.
  Matriks relasi M berukuran |A| x |B|, M[i][j] = 1 jika (ai,bj) ∈ R.

CATATAN
- File JSON dibuat otomatis di folder yang sama dengan file Python.
- Nomor telepon penemu hanya ditampilkan pada kandidat yang cocok jika
  penemu menyetujui nomornya dibagikan.
- Hasil pencocokan adalah KANDIDAT, bukan bukti kepemilikan.
"""

from datetime import datetime
from itertools import product
from pathlib import Path
import json
import re


FOLDER_PROGRAM = Path(__file__).resolve().parent
FILE_KEHILANGAN = FOLDER_PROGRAM / "laporan_barang_hilang.json"
FILE_TEMUAN = FOLDER_PROGRAM / "barang_ditemukan.json"
FILE_DIAMBIL = FOLDER_PROGRAM / "barang_sudah_diambil.json"

BATAS_SELISIH_HARI = 3
GARIS = "=" * 62


# ============================================================
# 1. FUNGSI PENYIMPANAN JSON
# ============================================================

def simpan_json(nama_file, data):
    """Menyimpan data ke JSON dengan format yang mudah dibaca."""
    with nama_file.open("w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=4)


def muat_json(nama_file):
    """Membaca file JSON. Jika belum ada, membuat file berisi list kosong."""
    if not nama_file.exists():
        simpan_json(nama_file, [])
        return []

    try:
        with nama_file.open("r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, list):
            print(f"Peringatan: isi {nama_file.name} bukan daftar data.")
            return []

        return data

    except (json.JSONDecodeError, OSError):
        print(
            f"Peringatan: {nama_file.name} tidak dapat dibaca. "
            "File akan dimulai dengan data kosong."
        )
        return []


def muat_semua_data():
    """Memuat ketiga kelompok data dari file JSON."""
    return (
        muat_json(FILE_KEHILANGAN),
        muat_json(FILE_TEMUAN),
        muat_json(FILE_DIAMBIL),
    )


# ============================================================
# 2. FUNGSI INPUT DAN VALIDASI
# ============================================================

def normalisasi(teks):
    return str(teks).strip().casefold()


def input_teks(pesan):
    while True:
        nilai = input(pesan).strip()
        if nilai:
            return nilai
        print("Data tidak boleh kosong. Silakan isi kembali.")


def input_tanggal():
    while True:
        tanggal = input("Tanggal kejadian (YYYY-MM-DD): ").strip()
        try:
            datetime.strptime(tanggal, "%Y-%m-%d")
            return tanggal
        except ValueError:
            print("Format tanggal salah. Contoh yang benar: 2026-12-04")


def input_ciri_khusus():
    teks = input(
        "Ciri khusus (pisahkan dengan koma, boleh dikosongkan): "
    ).strip()

    if not teks:
        return []

    return [bagian.strip() for bagian in teks.split(",") if bagian.strip()]


def input_nomor_telepon():
    while True:
        nomor = input("Nomor telepon/WhatsApp yang bisa dihubungi: ").strip()
        jumlah_angka = len(re.sub(r"\D", "", nomor))

        if jumlah_angka < 8 or jumlah_angka > 15:
            print("Nomor telepon harus memiliki 8 sampai 15 angka.")
            continue

        if not re.fullmatch(r"[0-9+()\- ]+", nomor):
            print("Nomor hanya boleh berisi angka, spasi, +, tanda kurung, atau -.")
            continue

        return nomor


def input_persetujuan_nomor():
    while True:
        jawaban = input(
            "Apakah nomor boleh ditampilkan kepada pencari jika ada "
            "kecocokan? (y/n): "
        ).strip().lower()

        if jawaban in ("y", "ya"):
            return True
        if jawaban in ("n", "tidak"):
            return False

        print("Masukkan y untuk ya atau n untuk tidak.")


def input_data_barang(jenis_laporan):
    """Mengambil atribut barang dari pengguna."""
    print(f"\n--- INPUT {jenis_laporan.upper()} ---")

    return {
        "nama": input_teks("Nama barang: "),
        "warna": input_teks("Warna barang: "),
        "lokasi": input_teks("Lokasi kejadian (contoh: kantin): "),
        "tanggal": input_tanggal(),
        "ciri": input_ciri_khusus(),
    }


# ============================================================
# 3. PENERAPAN LOGIKA MATEMATIKA
# ============================================================

def lokasi_sama(lokasi_1, lokasi_2):
    """
    Lokasi dianggap sama jika identik atau salah satu memuat yang lain
    (contoh: 'Parkiran' dan 'Parkiran Hexagonal').
    """
    a = normalisasi(lokasi_1)
    b = normalisasi(lokasi_2)
    return a == b or a in b or b in a


def rumus_pencocokan(J, W, L, T, C):
    """
    P = J ∧ [(W∧L) ∨ (W∧T) ∨ (W∧C) ∨ (L∧T) ∨ (L∧C) ∨ (T∧C)]
    """
    return J and (
        (W and L) or (W and T) or (W and C)
        or (L and T) or (L and C) or (T and C)
    )


def periksa_kecocokan(barang_hilang, barang_ditemukan):
    """
    Menghitung nilai J, W, L, T, C untuk satu pasangan (a, b),
    lalu menentukan kecocokan dengan rumus P.
    """
    J = (
        normalisasi(barang_hilang["nama"])
        == normalisasi(barang_ditemukan["nama"])
    )
    W = (
        normalisasi(barang_hilang["warna"])
        == normalisasi(barang_ditemukan["warna"])
    )
    L = lokasi_sama(barang_hilang["lokasi"], barang_ditemukan["lokasi"])

    tanggal_hilang = datetime.strptime(
        barang_hilang["tanggal"], "%Y-%m-%d"
    ).date()
    tanggal_ditemukan = datetime.strptime(
        barang_ditemukan["tanggal"], "%Y-%m-%d"
    ).date()
    # Barang tidak mungkin ditemukan sebelum hilang: 0 <= selisih <= 3
    selisih_hari = (tanggal_ditemukan - tanggal_hilang).days
    T = 0 <= selisih_hari <= BATAS_SELISIH_HARI

    ciri_hilang = {normalisasi(c) for c in barang_hilang.get("ciri", [])}
    ciri_ditemukan = {normalisasi(c) for c in barang_ditemukan.get("ciri", [])}
    C = bool(ciri_hilang & ciri_ditemukan)

    jumlah_kondisi = sum((W, L, T, C))
    cocok = bool(rumus_pencocokan(J, W, L, T, C))

    return {
        "J": J, "W": W, "L": L, "T": T, "C": C,
        "selisih_hari": selisih_hari,
        "jumlah_kondisi": jumlah_kondisi,
        "cocok": cocok,
    }


def tampilkan_tabel_kebenaran():
    """
    Tabel kebenaran P untuk J = 1 (jika J = 0, P selalu 0).
    16 kombinasi nilai (W, L, T, C).
    """
    print("\n" + GARIS)
    print("           TABEL KEBENARAN ATURAN PENCOCOKAN")
    print(GARIS)
    print("P = J ∧ [(W∧L)∨(W∧T)∨(W∧C)∨(L∧T)∨(L∧C)∨(T∧C)]")
    print("Tabel di bawah untuk J = 1. Jika J = 0, maka P = 0 (tidak cocok).\n")
    print(" No | W L T C | Jumlah benar | P")
    print("----+---------+--------------+---")

    jumlah_benar_semua = 0
    for nomor, (W, L, T, C) in enumerate(
        product([1, 0], repeat=4), start=1
    ):
        jumlah = W + L + T + C
        P = int(bool(rumus_pencocokan(True, W, L, T, C)))
        # Pemeriksaan: rumus logika harus setara dengan "minimal dua benar".
        assert P == int(jumlah >= 2)
        jumlah_benar_semua += P
        print(f" {nomor:>2} | {W} {L} {T} {C} |      {jumlah}       | {P}")

    print(
        f"\nDari 16 kombinasi, {jumlah_benar_semua} bernilai P = 1 "
        f"dan {16 - jumlah_benar_semua} bernilai P = 0."
    )
    print("Hitungan kombinasi: C(4,2) + C(4,3) + C(4,4) = 6 + 4 + 1 = 11.")


# ============================================================
# 4. PENERAPAN HIMPUNAN DAN RELASI
# ============================================================

def himpunan_aktif(laporan_hilang, barang_ditemukan):
    """
    A = laporan kehilangan berstatus 'Menunggu'.
    B = barang temuan yang masih tersedia.
    """
    A = [
        laporan for laporan in laporan_hilang
        if laporan.get("status", "Menunggu") == "Menunggu"
    ]
    B = list(barang_ditemukan)
    return A, B


def himpunan_jenis(A, B):
    """An dan Bn: himpunan jenis (nama) barang, dinormalisasi."""
    An = {normalisasi(item["nama"]) for item in A}
    Bn = {normalisasi(item["nama"]) for item in B}
    return An, Bn


def format_himpunan(himpunan):
    if not himpunan:
        return "{ }  (himpunan kosong)"
    return "{" + ", ".join(sorted(himpunan)) + "}"


def tampilkan_operasi_himpunan(A, B):
    An, Bn = himpunan_jenis(A, B)

    print("\n--- OPERASI HIMPUNAN (berdasarkan jenis barang) ---")
    print(f"|A| = {len(A)} laporan aktif, |B| = {len(B)} barang temuan")
    print(f"An (jenis pada laporan)  = {format_himpunan(An)}")
    print(f"Bn (jenis pada temuan)   = {format_himpunan(Bn)}")
    print(f"An ∩ Bn (peluang cocok)  = {format_himpunan(An & Bn)}")
    print(f"An − Bn (belum ada temuan) = {format_himpunan(An - Bn)}")
    print(f"Bn − An (belum dicari)   = {format_himpunan(Bn - An)}")
    print(f"An ∪ Bn (semua jenis)    = {format_himpunan(An | Bn)}")


def bentuk_relasi(A, B):
    """
    Membentuk R = {(a,b) | P(a,b)} dan matriks M berukuran |A| x |B|.
    Mengembalikan (R, M, detail), detail[i][j] = hasil periksa_kecocokan.
    """
    R = []
    M = []
    detail = []

    for a in A:
        baris_M = []
        baris_detail = []
        for b in B:
            hasil = periksa_kecocokan(a, b)
            baris_detail.append(hasil)
            baris_M.append(1 if hasil["cocok"] else 0)
            if hasil["cocok"]:
                R.append((a, b))
        M.append(baris_M)
        detail.append(baris_detail)

    return R, M, detail


def tampilkan_matriks_relasi(A, B, M, tanda=None):
    """
    Menampilkan matriks relasi penuh |A| x |B|.
    'tanda' = indeks baris yang ditandai (laporan terbaru).
    """
    print("\n--- MATRIKS RELASI M (baris = laporan A, kolom = temuan B) ---")
    print("1 = (a,b) ∈ R (kandidat cocok), 0 = tidak berelasi")

    if not A or not B:
        print("Matriks belum dapat dibentuk karena A atau B masih kosong.")
        return

    print("\nKolom (anggota B):")
    for j, b in enumerate(B, start=1):
        print(f"  b{j} = {b['nama']} ({b['warna']}, {b['lokasi']})")

    print("\nBaris (anggota A):")
    for i, a in enumerate(A, start=1):
        penanda = "  <- laporan ini" if tanda == i - 1 else ""
        print(f"  a{i} = {a['nama']} ({a['warna']}, {a['lokasi']}){penanda}")

    judul = "      " + " ".join(f"b{j:<2}" for j in range(1, len(B) + 1))
    print("\n" + judul)
    for i, baris in enumerate(M, start=1):
        isi = " ".join(f" {nilai} " for nilai in baris)
        print(f"  a{i:<2} " + isi)

    total_pasangan = len(A) * len(B)
    total_relasi = sum(sum(baris) for baris in M)
    print(f"\n|A×B| = {total_pasangan}, |R| = {total_relasi}")


def tampilkan_kesesuaian(hasil):
    return (
        f"J={int(hasil['J'])} W={int(hasil['W'])} L={int(hasil['L'])} "
        f"T={int(hasil['T'])} C={int(hasil['C'])} "
        f"(kondisi W,L,T,C benar: {hasil['jumlah_kondisi']})"
    )


# ============================================================
# 5. MENU 1 - CARI BARANG HILANG
# ============================================================

def cari_barang(laporan_hilang, barang_ditemukan):
    print("\n" + GARIS)
    print("                    CARI BARANG HILANG")
    print(GARIS)

    barang_dicari = input_data_barang("LAPORAN BARANG HILANG")

    barang_dicari["status"] = "Menunggu"
    barang_dicari["waktu_laporan"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    laporan_hilang.append(barang_dicari)
    simpan_json(FILE_KEHILANGAN, laporan_hilang)
    print("\nLaporan kehilangan berhasil disimpan.")

    A, B = himpunan_aktif(laporan_hilang, barang_ditemukan)
    print(f"\nHimpunan A (laporan aktif): {len(A)} data, B (barang temuan): {len(B)} data")

    R, M, detail = bentuk_relasi(A, B)
    indeks_baru = len(A) - 1  # laporan terbaru selalu di akhir A
    tampilkan_matriks_relasi(A, B, M, tanda=indeks_baru)

    print("\n--- HASIL PENCARIAN ---")
    kandidat = [
        (j, B[j]) for j, nilai in enumerate(M[indeks_baru]) if nilai == 1
    ]

    if not kandidat:
        print("Maaf, belum ditemukan barang yang memenuhi kriteria.")
        print("Laporan kehilangan tetap tersimpan dan dapat diperiksa kembali.")
        return

    print(f"Ditemukan {len(kandidat)} kandidat barang:\n")

    for nomor, (j, barang_temu) in enumerate(kandidat, start=1):
        hasil = detail[indeks_baru][j]

        print(f"KANDIDAT {nomor}  (b{j + 1})")
        print(f"Nama barang       : {barang_temu['nama']}")
        print(f"Warna             : {barang_temu['warna']}")
        print(f"Lokasi ditemukan  : {barang_temu['lokasi']}")
        print(f"Tanggal ditemukan : {barang_temu['tanggal']}")
        print(
            "Ciri khusus       : "
            + (", ".join(barang_temu.get("ciri", [])) or "Tidak dicantumkan")
        )
        print(f"Kesesuaian        : {tampilkan_kesesuaian(hasil)}")

        if barang_temu.get("boleh_bagikan_nomor", False):
            print(
                "Nomor penghubung  : "
                f"{barang_temu.get('telepon', 'Tidak tersedia')}"
            )
        else:
            print(
                "Nomor penghubung  : Tidak dibagikan oleh pelapor. "
                "Silakan hubungi petugas kampus."
            )
        print("-" * 62)

    print(
        "PENTING: Kandidat yang muncul belum membuktikan kepemilikan. "
        "Lakukan verifikasi ciri khusus dengan petugas."
    )


# ============================================================
# 6. MENU 2 - MASUKKAN BARANG DITEMUKAN
# ============================================================

def masukkan_barang_ditemukan(barang_ditemukan):
    print("\n" + GARIS)
    print("                MASUKKAN BARANG DITEMUKAN")
    print(GARIS)

    barang = input_data_barang("BARANG DITEMUKAN")

    print("\n--- INFORMASI PENGHUBUNG ---")
    barang["telepon"] = input_nomor_telepon()
    barang["boleh_bagikan_nomor"] = input_persetujuan_nomor()
    barang["waktu_input"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    barang_ditemukan.append(barang)
    simpan_json(FILE_TEMUAN, barang_ditemukan)

    print("\nBarang temuan berhasil disimpan.")
    print("Barang sekarang dapat dicari melalui menu 'Cari barang'.")


# ============================================================
# 7. MENU 3 - LIHAT DAFTAR BARANG DITEMUKAN
# ============================================================

def lihat_daftar_barang_ditemukan(barang_ditemukan):
    print("\n" + GARIS)
    print("                 DAFTAR BARANG DITEMUKAN")
    print(GARIS)

    if not barang_ditemukan:
        print("Belum ada barang yang dilaporkan ditemukan.")
        return

    for nomor, barang in enumerate(barang_ditemukan, start=1):
        print(f"\n{nomor}. {barang['nama']}")
        print(f"   Warna             : {barang['warna']}")
        print(f"   Lokasi ditemukan  : {barang['lokasi']}")
        print(f"   Tanggal ditemukan : {barang['tanggal']}")
        print(
            "   Ciri khusus       : "
            + (", ".join(barang.get("ciri", [])) or "Tidak dicantumkan")
        )
        print("   Kontak            : Ditampilkan jika ada kandidat yang cocok.")


# ============================================================
# 8. MENU 4 - TANDAI BARANG SUDAH DIAMBIL
# ============================================================

def tandai_barang_sudah_diambil(laporan_hilang, barang_ditemukan, barang_diambil):
    print("\n" + GARIS)
    print("                    BARANG SUDAH DIAMBIL")
    print(GARIS)

    if not barang_ditemukan:
        print("Tidak ada barang temuan yang masih tersedia.")
        return

    lihat_daftar_barang_ditemukan(barang_ditemukan)

    while True:
        pilihan = input(
            "\nPilih nomor barang yang sudah diambil (0 untuk batal): "
        ).strip()

        if pilihan == "0":
            print("Proses dibatalkan.")
            return

        if pilihan.isdigit() and 1 <= int(pilihan) <= len(barang_ditemukan):
            indeks = int(pilihan) - 1
            break

        print("Nomor tidak valid. Silakan pilih sesuai daftar.")

    barang = barang_ditemukan[indeks]

    print("\nBarang yang akan ditandai sudah diambil:")
    print(f"{barang['nama']} - {barang['warna']} ({barang['lokasi']})")

    konfirmasi = input("Yakin barang sudah diserahkan kepada pemilik? (y/n): ")
    if konfirmasi.strip().lower() not in ("y", "ya"):
        print("Proses dibatalkan.")
        return

    # Laporan kehilangan yang berelasi dengan barang ini, yaitu (a, b) ∈ R.
    kandidat_laporan = [
        laporan for laporan in laporan_hilang
        if laporan.get("status", "Menunggu") == "Menunggu"
        and periksa_kecocokan(laporan, barang)["cocok"]
    ]

    laporan_yang_selesai = None

    if kandidat_laporan:
        print("\nLaporan kehilangan yang mungkin terkait:")
        for nomor, laporan in enumerate(kandidat_laporan, start=1):
            print(
                f"{nomor}. {laporan['nama']} - {laporan['warna']} "
                f"({laporan['lokasi']}, {laporan['tanggal']})"
            )

        print("0. Tidak memilih laporan tertentu")
        while True:
            pilihan_laporan = input(
                "Pilih laporan yang sudah terselesaikan: "
            ).strip()

            if pilihan_laporan == "0":
                break

            if (
                pilihan_laporan.isdigit()
                and 1 <= int(pilihan_laporan) <= len(kandidat_laporan)
            ):
                laporan_yang_selesai = kandidat_laporan[
                    int(pilihan_laporan) - 1
                ]
                laporan_yang_selesai["status"] = "Sudah ditemukan"
                laporan_yang_selesai["waktu_selesai"] = (
                    datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                )
                break

            print("Pilihan tidak valid.")

    # Pindahkan barang dari B (aktif) ke arsip.
    barang_diarsipkan = barang_ditemukan.pop(indeks)
    barang_diarsipkan["status"] = "Sudah diambil"
    barang_diarsipkan["tanggal_diambil"] = (
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    )
    barang_diambil.append(barang_diarsipkan)

    simpan_json(FILE_TEMUAN, barang_ditemukan)
    simpan_json(FILE_DIAMBIL, barang_diambil)
    simpan_json(FILE_KEHILANGAN, laporan_hilang)

    print("\nBarang berhasil dipindahkan ke arsip barang sudah diambil.")
    print("Barang tidak lagi muncul dalam daftar barang temuan aktif.")

    if laporan_yang_selesai:
        print("Laporan kehilangan terkait juga ditandai sudah ditemukan.")


# ============================================================
# 9. MENU 5 - LIHAT LAPORAN BARANG HILANG
# ============================================================

def lihat_laporan_barang_hilang(laporan_hilang):
    print("\n" + GARIS)
    print("                   LAPORAN BARANG HILANG")
    print(GARIS)

    if not laporan_hilang:
        print("Belum ada laporan kehilangan.")
        return

    for nomor, barang in enumerate(laporan_hilang, start=1):
        print(f"\n{nomor}. {barang['nama']} - {barang['warna']}")
        print(f"   Lokasi  : {barang['lokasi']}")
        print(f"   Tanggal : {barang['tanggal']}")
        print(f"   Status  : {barang.get('status', 'Menunggu')}")


# ============================================================
# 10. MENU 3 - LIHAT DAFTAR (GABUNGAN)
# ============================================================

def lihat_daftar(laporan_hilang, barang_ditemukan):
    lihat_daftar_barang_ditemukan(barang_ditemukan)
    lihat_laporan_barang_hilang(laporan_hilang)


# ============================================================
# 11. MENU 5 - DEMO ANALISIS (DATA CONTOH, TIDAK MENGUBAH JSON)
# ============================================================

DATA_UJI_TEMUAN = [
    {"nama": "Dompet", "warna": "Hitam", "lokasi": "Kantin FST",
     "tanggal": "2026-12-03", "ciri": ["gantungan kecil", "logo SI"]},
    {"nama": "Tumbler", "warna": "Pink", "lokasi": "Parkiran",
     "tanggal": "2026-12-03", "ciri": ["merk rosca", "penyok bawah"]},
    {"nama": "Tas", "warna": "Merah", "lokasi": "Parkiran Hexagonal",
     "tanggal": "2026-12-01", "ciri": ["logo Adidas", "resleting rusak"]},
    {"nama": "Kunci motor", "warna": "Silver", "lokasi": "Taman",
     "tanggal": "2026-12-03", "ciri": ["motor honda beat"]},
]

DATA_UJI_HILANG = [
    ("S1", "Semua kondisi cocok",
     {"nama": "Dompet", "warna": "Hitam", "lokasi": "Kantin FST",
      "tanggal": "2026-12-02", "ciri": ["logo SI"]}),
    ("S2", "Warna berbeda tetapi 3 kondisi lain cocok",
     {"nama": "Tumbler", "warna": "Biru", "lokasi": "Parkiran",
      "tanggal": "2026-12-02", "ciri": ["penyok bawah"]}),
    ("S3", "Jenis sama, tidak ada kondisi lain cocok",
     {"nama": "Tas", "warna": "Hitam", "lokasi": "Perpustakaan",
      "tanggal": "2026-11-20", "ciri": []}),
    ("S4", "Batas minimum: tepat dua kondisi cocok",
     {"nama": "Tas", "warna": "Merah", "lokasi": "Kantin FST",
      "tanggal": "2026-11-30", "ciri": []}),
    ("S5", "Jenis sama, hanya satu kondisi cocok",
     {"nama": "Dompet", "warna": "Coklat", "lokasi": "Taman",
      "tanggal": "2026-12-03", "ciri": []}),
    ("S6", "Jenis berbeda (J salah), atribut lain cocok",
     {"nama": "Buku", "warna": "Hitam", "lokasi": "Kantin FST",
      "tanggal": "2026-12-03", "ciri": ["logo SI"]}),
]


def jalankan_uji_skenario():
    print("\n" + GARIS)
    print("                    UJI SKENARIO (DATA CONTOH)")
    print(GARIS)
    print("Data contoh ini tidak disimpan ke file JSON.\n")

    B = DATA_UJI_TEMUAN
    A = [item for _, _, item in DATA_UJI_HILANG]

    print("Himpunan B (barang temuan):")
    for j, b in enumerate(B, start=1):
        print(f"  b{j} = {b['nama']}, {b['warna']}, {b['lokasi']}, {b['tanggal']}")

    print("\nHimpunan A (skenario laporan hilang):")
    for kode, ket, item in DATA_UJI_HILANG:
        print(
            f"  {kode} = {item['nama']}, {item['warna']}, {item['lokasi']}, "
            f"{item['tanggal']}  -> {ket}"
        )

    tampilkan_operasi_himpunan(A, B)

    R, M, detail = bentuk_relasi(A, B)

    print("\n--- RINCIAN PENGUJIAN PER SKENARIO ---")
    for i, (kode, _, item) in enumerate(DATA_UJI_HILANG):
        print(f"\n{kode}: {item['nama']} ({item['warna']})")
        for j, b in enumerate(B, start=1):
            hasil = detail[i][j - 1]
            status = "COCOK" if hasil["cocok"] else "tidak"
            print(f"   vs b{j} {b['nama']:<12}: {tampilkan_kesesuaian(hasil)} -> {status}")

    print("\n--- MATRIKS RELASI M (baris S1..S6, kolom b1..b4) ---")
    print("      " + " ".join(f"b{j:<2}" for j in range(1, len(B) + 1)))
    for (kode, _, _), baris in zip(DATA_UJI_HILANG, M):
        print(f"  {kode}  " + " ".join(f" {nilai} " for nilai in baris))

    print(f"\n|A×B| = {len(A) * len(B)}, |R| = {len(R)}")
    harapan = {("S1", 0), ("S2", 1), ("S4", 2)}
    sesuai = sum(
        (M[i][j] == 1) == ((kode, j) in harapan)
        for i, (kode, _, _) in enumerate(DATA_UJI_HILANG)
        for j in range(len(B))
    )
    print(f"Kesesuaian dengan harapan manual: {sesuai}/{len(A) * len(B)} "
          f"pasangan ({sesuai / (len(A) * len(B)):.0%})")
    print("Pasangan pada R:")
    for kode, baris in zip([k for k, _, _ in DATA_UJI_HILANG], M):
        for j, nilai in enumerate(baris):
            if nilai:
                print(f"  ({kode}, b{j + 1})  ->  {B[j]['nama']} {B[j]['warna']}")


def demo_analisis():
    """Tabel kebenaran + uji skenario (untuk presentasi/poster)."""
    tampilkan_tabel_kebenaran()
    jalankan_uji_skenario()


# ============================================================
# 12. MENU UTAMA
# ============================================================

def tampilkan_menu():
    print("\n" + GARIS)
    print("        SISTEM PENCARIAN BARANG HILANG KAMPUS")
    print(GARIS)
    print("1. Cari barang")
    print("2. Masukkan barang ditemukan")
    print("3. Tandai barang sudah diambil")
    print("4. Demo analisis (untuk presentasi)")
    print("5. Keluar")
    print(GARIS)


def main():
    laporan_hilang, barang_ditemukan, barang_diambil = muat_semua_data()

    while True:
        tampilkan_menu()
        pilihan = input("Pilih menu (1-5): ").strip()

        try:
            if pilihan == "1":
                cari_barang(laporan_hilang, barang_ditemukan)
            elif pilihan == "2":
                masukkan_barang_ditemukan(barang_ditemukan)
            elif pilihan == "3":
                tandai_barang_sudah_diambil(
                    laporan_hilang, barang_ditemukan, barang_diambil
                )
            elif pilihan == "4":
                demo_analisis()
            elif pilihan == "5":
                print("\nTerima kasih telah menggunakan Sistem Pencarian Barang.")
                break
            else:
                print("\nPilihan tidak tersedia. Silakan pilih angka 1 sampai 5.")

        except (ValueError, KeyError) as error:
            print(f"\nData tidak dapat diproses: {error}")
            print("Periksa kembali data yang dimasukkan.")


if __name__ == "__main__":
    main()
