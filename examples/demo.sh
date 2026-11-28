#!/usr/bin/env bash
# Jalankan semua contoh di examples/README.md: bash examples/demo.sh
set -e
cd "$(dirname "$0")/.."
run() { echo "\$ python calc.py $*"; python3 calc.py "$@"; echo; }
run pph21 --bruto 12000000 --status K/1
run pph21-tahunan --bruto-setahun 150000000 --status TK/0 --iuran-pensiun 2400000 --dipotong 9000000
run pph21-bukan-pegawai --bruto 10000000
run ppn --harga 1000000
run ppn --harga 1110000 --termasuk-ppn
run umkm --omzet 80000000 --omzet-sebelumnya 450000000 --omzet-tahun-lalu 900000000 --jenis orang_pribadi --tahun-terdaftar 2021 --tahun 2026
run umkm --omzet 100000000 --omzet-sebelumnya 0 --omzet-tahun-lalu 5000000000 --jenis pt --tahun-terdaftar 2024 --tahun 2026
run pph23 --bruto 5000000 --jenis jasa --tanpa-npwp
