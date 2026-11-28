# Pajak Indonesia - Agent Skill

Skill `SKILL.md` untuk AI agent (Claude Code, Cursor, Codex CLI, Gemini CLI, dll.) yang menghitung
pajak Indonesia pakai kalkulator Python yang pasti, bukan tebakan AI.

*Indonesian tax calculator skill for AI agents: PPh 21 (PP 58/2023 TER), VAT (12%, DPP 11/12),
SME final tax 0.5%, and PPh 23. Deterministic Python, no dependencies, no network access.*

## Fitur

- **PPh 21** pegawai tetap (TER bulanan kategori A/B/C), hitung ulang Desember (Pasal 17), pegawai
  harian, dan bukan pegawai/freelancer. Tarif 20% lebih tinggi tanpa NPWP.
- **PPN** 12% dengan DPP nilai lain 11/12 (efektif 11%) atau 12% penuh untuk barang mewah; harga
  sudah/belum termasuk PPN.
- **PPh final UMKM 0,5%**: omzet Rp500 juta pertama orang pribadi tidak kena pajak, batas Rp4,8 M,
  aturan PP 20/2026 (orang pribadi tanpa batas waktu, CV/PT hanya transisi, jasa pekerjaan bebas dikecualikan).
- **PPh 23**: jasa/sewa 2%, dividen/bunga/royalti/hadiah 15%, 2x tanpa NPWP.
- Tiap hasil disertai rincian, dasar hukum, dan catatan.

## Instalasi

Ekstrak ZIP, lalu pindahkan folder `pajak-indonesia/` ke folder skill agent kamu
(misalnya `~/.claude/skills/pajak-indonesia/`). Langkah lengkap per agent ada di
[PANDUAN-PEMBELI.md](PANDUAN-PEMBELI.md).

Butuh Python 3.8+. Tidak ada dependensi lain.

## Pemakaian

Cukup tanya ke agent: *"Hitung PPh 21 gaji 12 juta, status K/1, bulan Maret."*
Atau jalankan langsung:

```bash
python calc.py pph21 --bruto 12000000 --status K/1
python calc.py ppn --harga 1110000 --termasuk-ppn
python calc.py umkm --omzet 80000000 --omzet-sebelumnya 450000000
python calc.py --json pph23 --bruto 5000000 --jenis jasa
```

Contoh lengkap (pertanyaan, perintah, dan hasil) ada di [examples/README.md](examples/README.md). Jalankan semuanya dengan `bash examples/demo.sh`.

## File

| File | Isi |
|---|---|
| `PANDUAN-PEMBELI.md` | Cara instal & coba untuk pembeli |
| `SKILL.md` | Instruksi untuk agent |
| `calc.py` | Kalkulator (stdlib saja) |
| `rates/` | Tarif + dasar hukum + tanggal cek |
| `examples/` | Contoh kasus + `demo.sh` |
| `tests/` | Unit test (`python -m unittest discover -s tests`) |

## Sumber tarif

PP 58/2023 dan PMK 168/2023 (TER PPh 21), UU 7/2021 HPP (Pasal 17, PPN), PMK 131/2024 (DPP 11/12),
PP 55/2022 jo. PP 20/2026 (UMKM), PMK 101/2016 (PTKP), UU PPh Pasal 23. Terakhir dicek 28 November 2026.
Tabel TER, PPh 21 bukan pegawai, dan aturan UMKM dicocokkan ke teks resmi di JDIH Kemenkeu.

## Disclaimer

Ini alat bantu hitung, bukan nasihat pajak. Untuk kepastian, hubungi DJP (Kring Pajak 1500200)
atau konsultan pajak.

## Lisensi

Lisensi pembeli (pemakaian pribadi/satu bisnis, tidak boleh disebar atau dijual ulang). Lihat [LICENSE](LICENSE).
