# Contoh pemakaian

Tiap contoh: pertanyaan user ke agent, perintah yang dijalankan agent, dan hasil `calc.py`.
Jalankan ulang semuanya dengan `bash examples/demo.sh`.

Angka di bawah memakai tarif di folder `rates/` saat contoh dibuat. Bantuan hitung, bukan nasihat pajak resmi.

## 1. Gaji bulanan karyawan tetap

> Hitung PPh 21 gaji 12 juta sebulan, status K/1, bulan Maret.

```bash
python calc.py pph21 --bruto 12000000 --status K/1
```

```text
PPh 21 pegawai tetap, masa Januari-November (TER bulanan)
  bruto_sebulan: 12000000
  status_ptkp: K/1
  punya_npwp: True
Rincian:
  kategori_ter: B
  lapisan: Rp11.600.001 - Rp12.600.000
  tarif_efektif: 3%
HASIL pph21_terutang: Rp360.000
Dasar hukum: PP 58/2023 Pasal 4, PMK 168/2023
* Bruto = gaji + semua tunjangan + bonus/THR/lembur bulan itu + premi JKK/JKM/BPJS Kesehatan yang dibayar pemberi kerja.
* Masa pajak terakhir (Desember atau bulan keluar kerja) dihitung ulang dengan perintah pph21-tahunan.
Bantuan hitung, bukan nasihat pajak resmi. Tarif terakhir dicek: 2026-11-28 (lihat folder rates/).
```

## 2. Hitung ulang Desember

> Gaji setahun 150 juta, TK/0, iuran pensiun 2,4 juta, Januari-November sudah dipotong 9 juta. PPh 21 Desember berapa?

```bash
python calc.py pph21-tahunan --bruto-setahun 150000000 --status TK/0 --iuran-pensiun 2400000 --dipotong 9000000
```

```text
PPh 21 pegawai tetap, masa pajak terakhir (hitung ulang setahun, tarif Pasal 17)
  bruto_setahun: 150000000
  status_ptkp: TK/0
  iuran_pensiun_setahun: 2400000
  zakat_setahun: 0
  sudah_dipotong_masa_sebelumnya: 9000000
  bulan_kerja: 12
  punya_npwp: True
Rincian:
  biaya_jabatan: Rp6.000.000
  penghasilan_neto: Rp141.600.000
  ptkp: Rp54.000.000
  pkp_dibulatkan: Rp87.600.000
  lapisan_pasal17:
    - lapisan Rp60.000.000, tarif 5%, pajak Rp3.000.000
    - lapisan Rp27.600.000, tarif 15%, pajak Rp4.140.000
  pph21_setahun: Rp7.140.000
HASIL pph21_terutang: -Rp1.860.000
Dasar hukum: UU PPh Pasal 17 ayat (1) huruf a sebagaimana diubah UU 7/2021 (HPP); PMK 168/2023 (sebelumnya PMK 250/PMK.03/2008)
* Hasil negatif: kelebihan potong Rp1.860.000 dikembalikan pemberi kerja ke pegawai.
* Iuran pensiun = iuran JHT/JP/DPLK yang dibayar pegawai sendiri.
Bantuan hitung, bukan nasihat pajak resmi. Tarif terakhir dicek: 2026-11-28 (lihat folder rates/).
```

## 3. Freelancer / bukan pegawai

> Saya bayar desainer freelance 10 juta, dia punya NPWP. Potong PPh 21 berapa?

```bash
python calc.py pph21-bukan-pegawai --bruto 10000000
```

```text
PPh 21 bukan pegawai (freelancer, tenaga ahli, konsultan orang pribadi)
  bruto: 10000000
  punya_npwp: True
Rincian:
  dpp: Rp5.000.000
  dpp_persen: 50%
  lapisan_pasal17:
    - lapisan Rp5.000.000, tarif 5%, pajak Rp250.000
HASIL pph21_terutang: Rp250.000
Dasar hukum: PMK 168/2023
* DPP = 50% x bruto per pembayaran, lalu dikali tarif Pasal 17 (tidak dikumulatifkan).
* Terverifikasi PMK 168/2023 Lampiran IV: tarif Pasal 17 x 50% bruto per masa pajak/saat terutang, tanpa kumulatif.
Bantuan hitung, bukan nasihat pajak resmi. Tarif terakhir dicek: 2026-11-28 (lihat folder rates/).
```

## 4. PPN harga belum termasuk PPN

> Barang biasa (bukan mewah) harganya 1 juta, PPN-nya berapa?

```bash
python calc.py ppn --harga 1000000
```

```text
PPN keluaran atas penyerahan barang/jasa non-mewah
  harga: 1000000
  harga_termasuk_ppn: False
  barang_mewah: False
Rincian:
  harga_jual: Rp1.000.000
  dpp: Rp916.666
  dpp_rumus: 11/12 x harga jual
  tarif: 12%
  tarif_efektif: 11%
  total_dibayar_pembeli: Rp1.110.000
HASIL ppn_terutang: Rp110.000
Dasar hukum: UU PPN Pasal 7 sebagaimana diubah UU 7/2021 (HPP); PMK 131/2024
* Barang/jasa non-mewah: DPP = 11/12 x harga jual/penggantian, sehingga PPN efektif 11%. Barang mewah (objek PPnBM): DPP = harga jual, PPN 12%.
* PPN yang disetor per masa = PPN keluaran - PPN masukan yang bisa dikreditkan.
* Wajib jadi PKP kalau omzet setahun > Rp4.800.000.000.
Bantuan hitung, bukan nasihat pajak resmi. Tarif terakhir dicek: 2026-11-28 (lihat folder rates/).
```

## 5. PPN harga sudah termasuk PPN

> Harga jual 1.110.000 sudah termasuk PPN. DPP dan PPN-nya berapa?

```bash
python calc.py ppn --harga 1110000 --termasuk-ppn
```

```text
PPN keluaran atas penyerahan barang/jasa non-mewah
  harga: 1110000
  harga_termasuk_ppn: True
  barang_mewah: False
Rincian:
  harga_jual: Rp1.000.000
  dpp: Rp916.666
  dpp_rumus: 11/12 x harga jual
  tarif: 12%
  tarif_efektif: 11%
  total_dibayar_pembeli: Rp1.110.000
HASIL ppn_terutang: Rp110.000
Dasar hukum: UU PPN Pasal 7 sebagaimana diubah UU 7/2021 (HPP); PMK 131/2024
* Barang/jasa non-mewah: DPP = 11/12 x harga jual/penggantian, sehingga PPN efektif 11%. Barang mewah (objek PPnBM): DPP = harga jual, PPN 12%.
* PPN yang disetor per masa = PPN keluaran - PPN masukan yang bisa dikreditkan.
* Wajib jadi PKP kalau omzet setahun > Rp4.800.000.000.
Bantuan hitung, bukan nasihat pajak resmi. Tarif terakhir dicek: 2026-11-28 (lihat folder rates/).
```

## 6. UMKM orang pribadi melewati Rp500 juta

> Saya pedagang online, terdaftar 2021. Omzet bulan ini 80 juta, Januari sampai bulan lalu 450 juta, tahun lalu 900 juta.

```bash
python calc.py umkm --omzet 80000000 --omzet-sebelumnya 450000000 --omzet-tahun-lalu 900000000 --jenis orang_pribadi --tahun-terdaftar 2021 --tahun 2026
```

```text
PPh final UMKM 0,5% (bulan ini)
  omzet_bulan_ini: 80000000
  omzet_kumulatif_sebelumnya: 450000000
  jenis_wp: orang_pribadi
  tahun_terdaftar: 2021
  tahun_pajak: 2026
  omzet_tahun_lalu: 900000000
  pekerjaan_bebas: False
  pernah_lewat_batas: False
Rincian:
  berhak_tarif_final: True
  omzet_tidak_kena_pajak: Rp500.000.000
  omzet_kena_pajak_bulan_ini: Rp30.000.000
  tarif: 0,5%
  tenggat_setor: tanggal 15 bulan berikutnya
HASIL pph_final_terutang: Rp150.000
Dasar hukum: PP 55/2022 sebagaimana diubah PP 20/2026 (berlaku 22 April 2026)
* Orang pribadi & PT perorangan: tarif 0,5% tanpa batas waktu (Pasal 59 dihapus PP 20/2026). Omzet dihitung gabungan dengan semua PT perorangan milik orang yang sama (dan suami-istri).
Bantuan hitung, bukan nasihat pajak resmi. Tarif terakhir dicek: 2026-11-28 (lihat folder rates/).
```

## 7. UMKM yang tidak berhak tarif 0,5%

> PT saya omzet tahun lalu 5 miliar, bulan ini 100 juta. Masih bisa pakai 0,5%?

```bash
python calc.py umkm --omzet 100000000 --omzet-sebelumnya 0 --omzet-tahun-lalu 5000000000 --jenis pt --tahun-terdaftar 2024 --tahun 2026
```

```text
PPh final UMKM 0,5% (bulan ini)
  omzet_bulan_ini: 100000000
  omzet_kumulatif_sebelumnya: 0
  jenis_wp: pt
  tahun_terdaftar: 2024
  tahun_pajak: 2026
  omzet_tahun_lalu: 5000000000
  pekerjaan_bebas: False
  pernah_lewat_batas: False
Rincian:
  berhak_tarif_final: False
  omzet_tidak_kena_pajak: Rp0
  omzet_kena_pajak_bulan_ini: Rp100.000.000
  tarif: 0,5%
  tenggat_setor: tanggal 15 bulan berikutnya
HASIL: TIDAK BERHAK PPh final 0,5% - hitung dengan tarif umum (lihat catatan).
Dasar hukum: PP 55/2022 sebagaimana diubah PP 20/2026 (berlaku 22 April 2026)
* Omzet tahun lalu Rp5.000.000.000 melewati Rp4.800.000.000: tidak boleh pakai PPh final 0,5% lagi untuk tahun ini. Pakai tarif umum (pembukuan/NPPN).
Bantuan hitung, bukan nasihat pajak resmi. Tarif terakhir dicek: 2026-11-28 (lihat folder rates/).
```

## 8. PPh 23 vendor tanpa NPWP

> Bayar jasa servis AC 5 juta ke CV yang tidak punya NPWP. PPh 23-nya?

```bash
python calc.py pph23 --bruto 5000000 --jenis jasa --tanpa-npwp
```

```text
PPh 23 atas jasa
  bruto: 5000000
  jenis: jasa
  punya_npwp: False
Rincian:
  dpp: Rp5.000.000
  tarif: 4%
HASIL pph23_terutang: Rp200.000
Dasar hukum: UU PPh Pasal 23 sebagaimana diubah UU 36/2008 dan UU 7/2021 (HPP); PMK 141/PMK.03/2015
* Tanpa NPWP: tarif jadi 2x (100% lebih tinggi).
* DPP = penghasilan bruto, tidak termasuk PPN.
* Bukan objek PPh 23: sewa tanah/bangunan -> PPh final Pasal 4 ayat (2) 10%; jasa konstruksi -> PPh final Pasal 4 ayat (2), tarif sesuai PP 9/2022; dividen ke orang pribadi dalam negeri -> PPh final 10% Pasal 4 ayat (2) atau dikecualikan bila diinvestasikan kembali; dividen antarbadan dalam negeri -> umumnya dikecualikan dari objek PPh (UU HPP); hadiah ke orang pribadi -> PPh 21 (hadiah undian: PPh final 25% Pasal 4 ayat 2); penerima luar negeri tanpa BUT di Indonesia -> PPh 26 (BUT di Indonesia tetap PPh 23).
Bantuan hitung, bukan nasihat pajak resmi. Tarif terakhir dicek: 2026-11-28 (lihat folder rates/).
```
