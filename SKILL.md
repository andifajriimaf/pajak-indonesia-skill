---
name: pajak-indonesia
description: Hitung pajak Indonesia dengan kalkulator deterministik - PPh 21 (TER bulanan PP 58/2023, hitung ulang Desember, harian, bukan pegawai/freelancer), PPN 12% dengan DPP 11/12, PPh final UMKM 0,5% (PP 55/2022 jo. PP 20/2026), dan PPh 23. Pakai saat user minta hitung/cek pajak gaji, potongan PPh 21, PPN faktur, pajak UMKM, atau PPh 23 jasa/sewa di Indonesia.
---

# Pajak Indonesia

Skill ini membantu menghitung pajak Indonesia. **Semua angka wajib dihitung dengan `calc.py`,
jangan dihitung di kepala.** Tarif dan dasar hukumnya ada di folder `rates/`.

## Aturan utama

1. **Jangan menebak angka.** Jalankan `python calc.py ...` dari folder skill ini. Kalau Python
   tidak tersedia, bilang ke user. Jangan hitung manual tanpa memberi tahu.
2. **Tanya data yang kurang dulu** (lihat daftar per jenis pajak di bawah). Jangan mengarang
   status PTKP, NPWP, atau omzet.
3. **Selalu tampilkan rincian**: dasar pengenaan, kategori/tarif, hasil, dasar hukum, dan
   catatan dari kalkulator.
4. **Selalu tutup dengan disclaimer**: "Ini bantuan hitung, bukan nasihat pajak resmi. Cek ke
   DJP (pajak.go.id / Kring Pajak 1500200) atau konsultan pajak untuk kepastian."
5. **Cek tanggal tarif.** Baca `terakhir_dicek` di `rates/*.json`. Kalau tahun pajak yang ditanya
   lebih baru dari tanggal itu, atau ada item berstatus `CEK`, beri tahu user bahwa aturan bisa
   sudah berubah.
6. **Kasus di luar cakupan → rujuk ke konsultan**: pesangon, pensiun/JHT sekaligus, WNA/ekspatriat,
   PPh 26, tax treaty, PPh badan, restitusi, sengketa, pemeriksaan pajak.
7. Data user (gaji, NPWP, NIK) jangan dikirim ke mana pun dan jangan disimpan di file.

## Perintah

Semua perintah mendukung `--json` sebelum nama perintah, misalnya
`python calc.py --json pph21 --bruto 12000000 --status K/1`.

### PPh 21 pegawai tetap, Januari-November (TER)

Tanya: bruto sebulan (gaji + semua tunjangan + bonus/THR/lembur + premi JKK/JKM/BPJS Kesehatan
yang dibayar perusahaan), status PTKP (TK/0..TK/3, K/0..K/3), punya NPWP/NIK terpadan atau tidak,
dan bulan berapa.

```bash
python calc.py pph21 --bruto 12000000 --status K/1 [--tanpa-npwp]
```

Kalau bulannya Desember atau bulan terakhir kerja, pakai perintah berikut.

### PPh 21 masa pajak terakhir (Desember / keluar kerja)

Tanya: total bruto Januari-Desember, status PTKP per 1 Januari, punya NPWP/NIK terpadan, iuran pensiun/JHT/JP yang dibayar
pegawai setahun, zakat lewat pemberi kerja, total PPh 21 yang sudah dipotong Januari-November,
jumlah bulan bekerja.

```bash
python calc.py pph21-tahunan --bruto-setahun 150000000 --status TK/0 \
  --iuran-pensiun 2400000 --dipotong 9000000 [--zakat 0] [--bulan-kerja 12] [--tanpa-npwp]
```

Hasil negatif = kelebihan potong yang dikembalikan ke pegawai.

### PPh 21 pegawai tidak tetap (harian)

Tanya: upah sehari dan punya NPWP/NIK terpadan atau tidak.

```bash
python calc.py pph21-harian --bruto-harian 600000 [--tanpa-npwp]
```

### PPh 21 bukan pegawai (freelancer, tenaga ahli)

Tanya: bruto pembayaran dan punya NPWP/NIK terpadan atau tidak. Dihitung per pembayaran.

```bash
python calc.py pph21-bukan-pegawai --bruto 10000000 [--tanpa-npwp]
```

### PPN

Tanya: harga, sudah termasuk PPN atau belum, barang mewah (objek PPnBM) atau bukan.

```bash
python calc.py ppn --harga 1000000 [--termasuk-ppn] [--mewah]
```

Kalau user minta cek faktur, cocokkan: DPP, PPN (= DPP x 12%), NPWP 16 digit/NIK pembeli, dan
total. Jelaskan selisihnya.

### PPh final UMKM 0,5%

Tanya: omzet bulan ini, omzet Januari s.d. bulan lalu, omzet setahun tahun lalu (untuk orang pribadi/PT
perorangan: **gabungan** omzet pemilik + semua PT perorangan miliknya, dan suami-istri kalau pisah harta/NPWP;
isi totalnya ke `--omzet-tahun-lalu`), apakah omzet gabungan **pernah** melewati Rp4,8 M di tahun pajak **sebelumnya** (`--pernah-lewat-batas`;
jangan dipakai kalau batasnya baru terlewati tahun ini: sisa tahun ini tetap 0,5%, mulai tahun depan tarif umum), jenis WP
(`orang_pribadi`, `cv`, `firma`, `koperasi`, `bumdes`, `pt_perorangan` (PT 1 orang), `pt`), tahun mulai terdaftar, tahun pajak,
dan **apakah omzetnya dari jasa pekerjaan bebas** (dokter, konsultan, pengacara, kreator konten/influencer, agen, dll.;
tambahkan `--pekerjaan-bebas`). Aturan PP 20/2026 (berlaku 22 April 2026):
- Orang pribadi & PT perorangan: 0,5% tanpa batas waktu. Koperasi: 4 tahun (koperasi lama s.d. 2029).
- CV, firma, PT biasa, BUMDes: tidak lagi termasuk; yang sudah memakai hanya lanjut sampai jangka waktu lamanya habis.
- Penghasilan jasa pekerjaan bebas tidak boleh pakai 0,5%.
- Omzet tahun lalu > Rp4,8 M: tidak boleh 0,5% lagi untuk seterusnya.

```bash
python calc.py umkm --omzet 80000000 --omzet-sebelumnya 450000000 --omzet-tahun-lalu 900000000 \
  --jenis orang_pribadi --tahun-terdaftar 2021 --tahun 2026
```

Kalau hasilnya `TIDAK BERHAK`, jelaskan bahwa WP harus pakai tarif umum dan sarankan konsultan.

### PPh 23

Tanya: bruto (tanpa PPN), jenis (`jasa`, `sewa`, `dividen`, `bunga`, `royalti`, `hadiah`), NPWP,
dan **siapa penerimanya** (badan dalam negeri / orang pribadi dalam negeri / luar negeri).

Jangan pakai `pph23` untuk:
- dividen ke orang pribadi dalam negeri (PPh final 10% Pasal 4 ayat 2, atau dikecualikan kalau
  diinvestasikan kembali) dan dividen antarbadan dalam negeri (umumnya dikecualikan);
- hadiah/penghargaan ke orang pribadi (PPh 21, atau PPh final 25% untuk hadiah undian);
- penerima luar negeri tanpa bentuk usaha tetap (BUT) di Indonesia (PPh 26). BUT di Indonesia
  tetap dipotong PPh 23.

```bash
python calc.py pph23 --bruto 5000000 --jenis jasa [--tanpa-npwp]
```

Sewa tanah/bangunan dan jasa konstruksi **bukan** PPh 23 (PPh final Pasal 4 ayat 2). Bilang ke user.

## Format jawaban

```
**PPh 21 Maret - K/1, bruto Rp12.000.000**
| Item | Nilai |
|---|---|
| Kategori TER | B |
| Tarif efektif | 3% |
| **PPh 21 dipotong** | **Rp360.000** |

Dasar hukum: PP 58/2023, PMK 168/2023.
Catatan: ...
Ini bantuan hitung, bukan nasihat pajak resmi. ...
```

Jawab dalam bahasa user. Kalau user pakai bahasa Inggris, jelaskan istilah (PTKP, TER, DPP).

## Memperbarui tarif

Kalau aturan berubah, ubah file di `rates/` (bukan `calc.py`), isi `dasar_hukum`, `berlaku_sejak`,
dan `terakhir_dicek`, lalu jalankan `python -m unittest discover -s tests`.
