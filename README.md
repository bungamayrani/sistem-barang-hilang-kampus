# Sistem Pencarian Barang Hilang dan Barang Temuan di Kampus

Proyek akhir Matematika Diskrit: penerapan **Himpunan, Relasi, dan Logika Matematika** untuk mencocokkan laporan kehilangan dengan barang temuan di lingkungan kampus.

- Nama: Bunga May Rani
- NIM: F1E126084
- Mata kuliah: Matematika Diskrit, Universitas Jambi
- Dosen pengampu: Ulfa Khaira, S.Komp., M.Kom.

## Latar Belakang

Barang yang hilang di kampus sulit dicari karena informasi barang temuan tidak terpusat. Program ini mencocokkan laporan kehilangan dengan barang temuan secara otomatis dan menampilkan kandidat yang cocok.

## Rumusan Masalah

1. Bagaimana menerapkan Himpunan, Logika, dan Relasi untuk mencocokkan laporan kehilangan dengan barang temuan?
2. Seberapa tepat hasil program dibandingkan perhitungan manual pada skenario uji?

## Cara Menjalankan

```
python sistem_pencarian_barang_kampus.py
```

Jika perintah di atas tidak berhasil, gunakan `python3 sistem_pencarian_barang_kampus.py`.

## Menu Program

| Menu | Fungsi |
|---|---|
| 1. Cari barang | Membuat laporan kehilangan, lalu menampilkan matriks relasi dan kandidat barang temuan yang cocok |
| 2. Masukkan barang ditemukan | Menyimpan barang temuan beserta kontak penemu |
| 3. Tandai barang sudah diambil | Memindahkan barang temuan ke arsip dan menandai laporan terkait selesai |
| 4. Demo analisis | Menampilkan tabel kebenaran dan uji 6 skenario dengan data contoh (tidak mengubah file JSON) |
| 5. Keluar | Menutup program |

Untuk melihat hasil analisis matematikanya, pilih **menu 4**.

## Model Matematika

**Himpunan**

- A = himpunan laporan kehilangan berstatus "Menunggu"
- B = himpunan barang temuan yang masih tersedia
- An dan Bn = himpunan jenis barang pada A dan B. Program menghitung An ∩ Bn, An − Bn, Bn − An, dan An ∪ Bn.

**Logika.** Untuk setiap pasangan (a, b) dengan a ∈ A dan b ∈ B:

| Proposisi | Arti |
|---|---|
| J | jenis barang sama |
| W | warna sama |
| L | lokasi sama (identik atau salah satu memuat yang lain, mis. "Parkiran" dan "Parkiran Hexagonal") |
| T | barang ditemukan 0 sampai 3 hari setelah tanggal kehilangan: 0 ≤ (tanggal temuan − tanggal hilang) ≤ 3 |
| C | minimal satu ciri khusus sama |

Aturan pencocokan:

```
P(a,b) = J ∧ [(W∧L) ∨ (W∧T) ∨ (W∧C) ∨ (L∧T) ∨ (L∧C) ∨ (T∧C)]
```

Artinya jenis barang wajib sama dan minimal dua dari empat kondisi lain (W, L, T, C) harus benar. Dari 2⁴ = 16 kombinasi nilai (W, L, T, C), terdapat C(4,2) + C(4,3) + C(4,4) = 6 + 4 + 1 = 11 kombinasi yang bernilai cocok. Jika J salah, P selalu salah (¬J → ¬P), sehingga jenis barang adalah syarat mutlak.

**Relasi**

```
R = {(a, b) ∈ A×B | P(a,b) benar},  R ⊆ A×B
```

A adalah daerah asal (domain) dan B adalah daerah tujuan (kodomain). Relasi disajikan sebagai matriks M berukuran |A|×|B|, dengan M[i][j] = 1 jika (aᵢ, bⱼ) ∈ R dan 0 jika tidak.

R bukan fungsi, karena sebagian laporan (S3, S5, S6) tidak memiliki pasangan di B, dan satu laporan dapat memiliki lebih dari satu kandidat. Karena R adalah relasi dari A ke B (bukan relasi pada satu himpunan), sifat refleksif, setangkup, dan menghantar tidak dibahas.

## Contoh Hasil (Menu 4)

Dengan 6 skenario laporan (S1–S6) dan 4 barang temuan (b1–b4):

- |A×B| = 6 × 4 = 24 pasangan
- |R| = 3 pasangan cocok, yaitu (S1,b1), (S2,b2), dan (S4,b3)
- 21 pasangan lain ditolak
- Kesesuaian dengan perhitungan manual: 24/24 pasangan (100%)

| Skenario | Keterangan | Hasil |
|---|---|---|
| S1 | Semua kondisi cocok | Cocok |
| S2 | Warna beda, tiga kondisi lain cocok | Cocok |
| S3 | Jenis sama, tidak ada kondisi lain cocok | Ditolak |
| S4 | Tepat dua kondisi cocok (batas minimum) | Cocok |
| S5 | Jenis sama, hanya satu kondisi cocok | Ditolak |
| S6 | Jenis beda, atribut lain cocok | Ditolak |

Operasi himpunan pada jenis barang:

- An ∩ Bn = {dompet, tas, tumbler}
- An − Bn = {buku}, belum ada temuannya
- Bn − An = {kunci motor}, belum ada yang mencari

## Struktur File

```
sistem_pencarian_barang_kampus.py   program utama
laporan_barang_hilang.json          data laporan kehilangan
barang_ditemukan.json               data barang temuan yang tersedia
barang_sudah_diambil.json           arsip barang yang sudah diambil
```

File JSON dibuat otomatis di folder yang sama dengan program jika belum ada.

## Catatan dan Keterbatasan

- Hasil pencocokan adalah **kandidat**, bukan bukti kepemilikan. Pemilik tetap perlu diverifikasi oleh petugas.
- Nomor telepon penemu hanya ditampilkan jika penemu menyetujui nomornya dibagikan.
- Jenis barang dicocokkan berdasarkan teks yang sama persis, dan lokasi berdasarkan kesamaan atau keterkandungan teks (substring).
- Pengujian ketepatan masih memakai data contoh, jadi hasilnya menunjukkan kesesuaian program dengan aturan yang dirumuskan, bukan akurasi pada data nyata kampus.
