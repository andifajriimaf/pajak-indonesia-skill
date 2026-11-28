# Panduan Pembeli - Pajak Indonesia Skill

Terima kasih sudah membeli. Ikuti langkah ini sekali saja (±5 menit).

## 1. Yang dibutuhkan

- AI agent yang mendukung `SKILL.md`: Claude Code, Cursor, Codex CLI, Gemini CLI, GitHub Copilot, atau Windsurf.
- Python 3.8 atau lebih baru. Cek dengan `python --version` (Windows) atau `python3 --version` (Mac/Linux).
  Belum ada? Unduh di https://www.python.org/downloads/ (Windows: centang **Add Python to PATH**).

## 2. Pasang skill

1. Ekstrak ZIP. Hasilnya satu folder `pajak-indonesia/`.
2. Pindahkan folder itu ke folder skill agent kamu:

| Agent | Taruh di |
|---|---|
| Claude Code | `~/.claude/skills/pajak-indonesia/` (Windows: `C:\Users\NAMA\.claude\skills\pajak-indonesia\`) |
| Codex CLI | `~/.codex/skills/pajak-indonesia/` |
| Gemini CLI / lainnya | folder skills agent tersebut, atau folder proyek kamu |
| Cursor / Copilot / Windsurf | salin folder ke dalam proyek, lalu bilang ke agent: "pakai skill di folder pajak-indonesia" |

3. Buka ulang agent kamu.

## 3. Coba

Ketik ke agent, pakai bahasa biasa:

- "Hitung PPh 21 gaji 12 juta, status K/1, bulan Maret."
- "Freelancer saya dibayar 10 juta, berapa PPh 21-nya?"
- "Omzet toko online saya bulan ini 80 juta, Januari sampai bulan lalu 450 juta. Pajak UMKM-nya berapa?"
- "Harga barang 1 juta belum termasuk PPN, PPN-nya berapa?"

Kalau datanya kurang (misalnya status PTKP atau NPWP), agent akan bertanya dulu. Contoh hasil lengkap
ada di `examples/README.md`.

Mau tes tanpa agent? Buka terminal di folder skill lalu jalankan:

```bash
python calc.py pph21 --bruto 12000000 --status K/1
```

## 4. Kalau ada masalah

| Masalah | Solusi |
|---|---|
| `python` tidak dikenal | Instal Python (langkah 1), lalu buka ulang terminal. Di Mac/Linux pakai `python3`. |
| Agent tidak memakai skill | Pastikan `SKILL.md` ada langsung di dalam folder `pajak-indonesia/`, lalu buka ulang agent. |
| Hasil beda dengan hitungan kantor | Cek status PTKP, komponen bruto (tunjangan, BPJS yang dibayar kantor), dan NPWP. |

## 5. Update

Aturan pajak bisa berubah. Pembeli mendapat update gratis; hubungi penjual lewat kontak di halaman
pembelian. Tanggal cek tarif ada di `rates/*.json` (`terakhir_dicek`).

Ini alat bantu hitung, bukan nasihat pajak resmi. Lisensi: lihat `LICENSE` (pemakaian pribadi/satu
bisnis, tidak boleh disebar atau dijual ulang).
