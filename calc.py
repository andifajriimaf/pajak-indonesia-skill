#!/usr/bin/env python3
"""Kalkulator pajak Indonesia untuk agent skill. Hanya pakai standard library, tanpa akses jaringan.

Contoh:
  python calc.py pph21 --bruto 12000000 --status K/1
  python calc.py pph21-tahunan --bruto-setahun 150000000 --status TK/0 --iuran-pensiun 2400000 --dipotong 9000000
  python calc.py pph21-harian --bruto-harian 600000
  python calc.py pph21-bukan-pegawai --bruto 10000000
  python calc.py ppn --harga 1000000
  python calc.py umkm --omzet 80000000 --omzet-sebelumnya 450000000 --jenis orang_pribadi --tahun-terdaftar 2021 --tahun 2026
  python calc.py pph23 --bruto 5000000 --jenis jasa
Tambahkan --json untuk keluaran JSON.
"""
import argparse
import csv
import json
import math
import sys
from pathlib import Path

RATES = Path(__file__).resolve().parent / "rates"
STATUS = ["TK/0", "TK/1", "TK/2", "TK/3", "K/0", "K/1", "K/2", "K/3"]


def load(name):
    return json.loads((RATES / name).read_text(encoding="utf-8"))


PPH21 = load("pph21.json")


def rp(x):
    sign = "-" if x < 0 else ""
    return sign + "Rp" + f"{int(round(abs(x))):,}".replace(",", ".")


def pct(x):
    return f"{x * 100:.2f}".rstrip("0").rstrip(".").replace(".", ",") + "%"


def check_status(status):
    status = status.upper().replace(" ", "")
    if status not in STATUS:
        raise SystemExit(f"Status PTKP tidak dikenal: {status}. Pilih salah satu: {', '.join(STATUS)}")
    return status


def ptkp(status):
    p = PPH21["ptkp"]
    kawin, tanggungan = status.split("/")
    n = min(int(tanggungan), p["maks_tanggungan"])
    return p["wp_sendiri"] + (p["kawin"] if kawin == "K" else 0) + n * p["per_tanggungan"]


def ter_category(status):
    for cat in "ABC":
        if status in PPH21["kategori_ter"][cat]:
            return cat
    raise ValueError(status)


def ter_rate(bruto, cat):
    with open(RATES / PPH21["kategori_ter"]["tabel"], encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f) if r["kategori"] == cat]
    for r in rows:
        if r["batas_atas"] == "" or bruto <= int(r["batas_atas"]):
            return float(r["tarif"]), r
    raise ValueError(bruto)


def pasal17(pkp):
    """Pajak progresif Pasal 17 atas PKP; kembalikan (pajak, rincian per lapisan)."""
    tax, lower, detail = 0.0, 0, []
    for upper, rate in PPH21["pasal17"]["lapisan"]:
        if pkp <= lower:
            break
        part = (pkp if upper is None else min(pkp, upper)) - lower
        tax += part * rate
        detail.append({"lapisan": rp(part), "tarif": pct(rate), "pajak": math.floor(part * rate)})
        if upper is None or pkp <= upper:
            break
        lower = upper
    return math.floor(tax), detail


def no_npwp(tax, punya_npwp):
    if punya_npwp:
        return tax, []
    extra = PPH21["tanpa_npwp"]["tambahan"]
    return math.floor(tax * (1 + extra)), [
        f"Tanpa NPWP/NIK terpadan: tarif {pct(extra)} lebih tinggi ({PPH21['tanpa_npwp']['dasar_hukum']})."]


def floor_thousand(x):
    return max(0, int(x) // 1000 * 1000)


# ───────────────────────── PPh 21 ─────────────────────────

def pph21_bulanan(bruto, status, punya_npwp=True):
    status = check_status(status)
    cat = ter_category(status)
    rate, row = ter_rate(bruto, cat)
    tax, notes = no_npwp(math.floor(bruto * rate), punya_npwp)
    return {
        "jenis": "PPh 21 pegawai tetap, masa Januari-November (TER bulanan)",
        "input": {"bruto_sebulan": bruto, "status_ptkp": status, "punya_npwp": punya_npwp},
        "rincian": {
            "kategori_ter": cat,
            "lapisan": f"{rp(int(row['batas_bawah']))} - {rp(int(row['batas_atas'])) if row['batas_atas'] else 'ke atas'}",
            "tarif_efektif": pct(rate),
        },
        "pph21_terutang": tax,
        "dasar_hukum": PPH21["kategori_ter"]["dasar_hukum"],
        "catatan": notes + [
            "Bruto = gaji + semua tunjangan + bonus/THR/lembur bulan itu + premi JKK/JKM/BPJS Kesehatan yang dibayar pemberi kerja.",
            "Masa pajak terakhir (Desember atau bulan keluar kerja) dihitung ulang dengan perintah pph21-tahunan.",
        ],
    }


def pph21_tahunan(bruto_setahun, status, iuran_pensiun=0, zakat=0, dipotong=0, bulan_kerja=12,
                  punya_npwp=True):
    status = check_status(status)
    bj = PPH21["biaya_jabatan"]
    biaya_jabatan = min(bruto_setahun * bj["persen"], bj["maks_sebulan"] * bulan_kerja)
    neto = bruto_setahun - biaya_jabatan - iuran_pensiun - zakat
    p = ptkp(status)
    pkp = floor_thousand(neto - p)
    tax, layers = pasal17(pkp)
    tax, notes = no_npwp(tax, punya_npwp)
    kurang = tax - dipotong
    return {
        "jenis": "PPh 21 pegawai tetap, masa pajak terakhir (hitung ulang setahun, tarif Pasal 17)",
        "input": {"bruto_setahun": bruto_setahun, "status_ptkp": status, "iuran_pensiun_setahun": iuran_pensiun,
                  "zakat_setahun": zakat, "sudah_dipotong_masa_sebelumnya": dipotong, "bulan_kerja": bulan_kerja,
                  "punya_npwp": punya_npwp},
        "rincian": {
            "biaya_jabatan": math.floor(biaya_jabatan),
            "penghasilan_neto": math.floor(neto),
            "ptkp": p,
            "pkp_dibulatkan": pkp,
            "lapisan_pasal17": layers,
            "pph21_setahun": tax,
        },
        "pph21_terutang": kurang,
        "dasar_hukum": f"{PPH21['pasal17']['dasar_hukum']}; {PPH21['biaya_jabatan']['dasar_hukum']}",
        "catatan": notes + ([
            f"Hasil negatif: kelebihan potong {rp(-kurang)} dikembalikan pemberi kerja ke pegawai."] if kurang < 0 else [])
            + ["Iuran pensiun = iuran JHT/JP/DPLK yang dibayar pegawai sendiri."]
            + ([f"Pegawai bekerja {bulan_kerja} bulan; pegawai yang pindah ke luar negeri atau WNA baru perlu "
                "disetahunkan. Cek ke konsultan."] if bulan_kerja < 12 else []),
    }


def pph21_harian(bruto_harian, punya_npwp=True):
    h = PPH21["ter_harian"]
    if bruto_harian <= h["batas_nol"]:
        tax, how = 0, f"<= {rp(h['batas_nol'])}: 0%"
    elif bruto_harian <= h["batas_setengah_persen"]:
        tax, how = math.floor(bruto_harian * h["tarif_tengah"]), f"TER harian {pct(h['tarif_tengah'])}"
    else:
        tax, _ = pasal17(bruto_harian * 0.5)
        how = "di atas batas: tarif Pasal 17 x 50% bruto"
    tax, notes = no_npwp(tax, punya_npwp)
    return {
        "jenis": "PPh 21 pegawai tidak tetap, upah harian",
        "input": {"bruto_harian": bruto_harian, "punya_npwp": punya_npwp},
        "rincian": {"perlakuan": how},
        "pph21_terutang": tax,
        "dasar_hukum": h["dasar_hukum"],
        "catatan": notes + ["Kalau upah pegawai tidak tetap dibayar bulanan, pakai perintah pph21 (TER bulanan)."],
    }


def pph21_bukan_pegawai(bruto, punya_npwp=True):
    bp = PPH21["bukan_pegawai"]
    dpp = bruto * bp["dpp_persen"]
    tax, layers = pasal17(dpp)
    tax, notes = no_npwp(tax, punya_npwp)
    return {
        "jenis": "PPh 21 bukan pegawai (freelancer, tenaga ahli, konsultan orang pribadi)",
        "input": {"bruto": bruto, "punya_npwp": punya_npwp},
        "rincian": {"dpp": math.floor(dpp), "dpp_persen": pct(bp["dpp_persen"]), "lapisan_pasal17": layers},
        "pph21_terutang": tax,
        "dasar_hukum": bp["dasar_hukum"],
        "catatan": notes + [
            "DPP = 50% x bruto per pembayaran, lalu dikali tarif Pasal 17 (tidak dikumulatifkan).",
            bp["status"],
        ],
    }


# ───────────────────────── PPN ─────────────────────────

def ppn(harga, termasuk_ppn=False, mewah=False):
    r = load("ppn.json")
    rate = r["tarif"]
    num, den = (1, 1) if mewah else tuple(r["dpp_nilai_lain_non_mewah"])
    eff = rate * num / den
    if termasuk_ppn:
        harga_jual = harga / (1 + eff)
    else:
        harga_jual = harga
    dpp = harga_jual * num / den
    tax = math.floor(harga_jual * num * rate / den + 1e-6)
    return {
        "jenis": "PPN keluaran atas penyerahan " + ("barang mewah" if mewah else "barang/jasa non-mewah"),
        "input": {"harga": harga, "harga_termasuk_ppn": termasuk_ppn, "barang_mewah": mewah},
        "rincian": {
            "harga_jual": math.floor(harga_jual),
            "dpp": math.floor(dpp),
            "dpp_rumus": "harga jual" if mewah else f"{num}/{den} x harga jual",
            "tarif": pct(rate),
            "tarif_efektif": pct(eff),
            "total_dibayar_pembeli": math.floor(harga_jual) + tax,
        },
        "ppn_terutang": tax,
        "dasar_hukum": r["dasar_hukum"],
        "catatan": [
            r["catatan"],
            "PPN yang disetor per masa = PPN keluaran - PPN masukan yang bisa dikreditkan.",
            f"Wajib jadi PKP kalau omzet setahun > {rp(r['batas_pengusaha_kecil'])}.",
        ],
    }


# ───────────────────────── PPh final UMKM ─────────────────────────

def umkm(omzet, omzet_sebelumnya=0, jenis="orang_pribadi", tahun_terdaftar=None, tahun=None,
         omzet_tahun_lalu=None, pekerjaan_bebas=False, pernah_lewat_batas=False):
    r = load("umkm.json")
    jw = {k: v for k, v in r["jangka_waktu_tahun"].items() if not k.startswith("_")}
    notes, berhak = [], True
    if jenis not in jw:
        raise SystemExit(f"Jenis WP tidak dikenal: {jenis}. Pilih: {', '.join(jw)}")
    total = omzet_sebelumnya + omzet

    def tolak(msg):
        nonlocal berhak
        berhak = False
        notes.append(msg)

    if pekerjaan_bebas:
        tolak("Penghasilan dari jasa pekerjaan bebas (dokter, konsultan, pengacara, kreator konten/influencer, "
              "agen, dll.) tidak termasuk PPh final UMKM (PP 20/2026 Pasal 56 ayat 3-4). Pakai tarif Pasal 17 "
              "(pembukuan/NPPN).")
    if omzet_tahun_lalu is not None and omzet_tahun_lalu > r["batas_omzet_setahun"]:
        seterusnya = (" dan tahun-tahun berikutnya (Pasal 57 ayat 4)"
                      if jenis in ("orang_pribadi", "pt_perorangan") else "")
        tolak(f"Omzet tahun lalu {rp(omzet_tahun_lalu)} melewati {rp(r['batas_omzet_setahun'])}: tidak boleh "
              f"pakai PPh final 0,5% lagi untuk tahun ini{seterusnya}. Pakai tarif umum (pembukuan/NPPN).")
    if pernah_lewat_batas and jenis in ("orang_pribadi", "pt_perorangan"):
        tolak(f"Omzet pernah melewati {rp(r['batas_omzet_setahun'])} di tahun sebelumnya: sejak itu tidak boleh "
              "pakai PPh final 0,5% lagi (PP 20/2026 Pasal 57 ayat 4). Pakai tarif umum.")
    if jenis in ("orang_pribadi", "pt_perorangan") and tahun_terdaftar and tahun and tahun < r["tahun_pp_baru"]:
        akhir = max(tahun_terdaftar, 2018) + r["jangka_waktu_lama"][jenis] - 1
        if jenis == "orang_pribadi" and akhir == 2024:
            akhir = r["tahun_pp_baru"]
        if tahun > akhir:
            tolak(f"Tahun pajak {tahun} masih pakai batas waktu lama PP 55/2022: jangka waktu {jenis} habis di "
                  f"tahun {akhir}. Pakai tarif umum.")
    elif jenis in ("orang_pribadi", "pt_perorangan"):
        notes.append("Orang pribadi & PT perorangan: tarif 0,5% tanpa batas waktu (Pasal 59 dihapus PP 20/2026). "
                     "Omzet dihitung gabungan dengan semua PT perorangan milik orang yang sama (dan suami-istri).")
    if tahun_terdaftar and tahun:
        batas = jw[jenis]
        if jenis in r["hanya_transisi"] and tahun_terdaftar > r["tahun_pp_baru"]:
            tolak(f"{jenis} tidak lagi termasuk WP PPh final UMKM sejak PP 20/2026 (22 April 2026); hanya yang "
                  "sudah memakai sebelumnya boleh lanjut sampai jangka waktunya habis.")
        elif batas:
            if jenis in r["hanya_transisi"] and tahun_terdaftar == r["tahun_pp_baru"]:
                notes.append(f"{jenis} terdaftar 2026: hanya berhak kalau terdaftar dan sudah memakai PPh final "
                             "sebelum 22 April 2026 (PP 20/2026). Kalau sesudahnya, tidak berhak.")
            akhir = max(tahun_terdaftar, 2018) + batas - 1
            if jenis == "koperasi" and tahun_terdaftar < r["tahun_pp_baru"] and 2024 <= akhir <= r["koperasi_lama_sampai"]:
                akhir = r["koperasi_lama_sampai"]
            if tahun > akhir:
                tolak(f"Jangka waktu {jenis} habis di tahun {akhir}: tidak boleh pakai PPh final 0,5%. "
                      "Pakai tarif PPh badan (Pasal 17/31E).")
    elif jenis in r["hanya_transisi"]:
        notes.append(f"{jenis}: sejak PP 20/2026 hanya boleh lanjut sampai jangka waktu lamanya habis "
                     f"({jw[jenis]} tahun). Isi --tahun-terdaftar dan --tahun untuk cek.")
    if berhak and total > r["batas_omzet_setahun"]:
        notes.append(f"Omzet kumulatif {rp(total)} melewati {rp(r['batas_omzet_setahun'])}: "
                     "tahun ini tetap 0,5% sampai Desember, tahun pajak berikutnya tidak boleh lagi.")
    if omzet_tahun_lalu is None:
        notes.append("Omzet tahun lalu belum diisi (--omzet-tahun-lalu); kelayakan belum dicek penuh.")
    bebas = r["omzet_tidak_kena_pajak_op"] if jenis == "orang_pribadi" else 0
    kena = max(0, total - bebas) - max(0, omzet_sebelumnya - bebas)
    tax = math.floor(kena * r["tarif"]) if berhak else 0
    return {
        "jenis": "PPh final UMKM 0,5% (bulan ini)",
        "input": {"omzet_bulan_ini": omzet, "omzet_kumulatif_sebelumnya": omzet_sebelumnya, "jenis_wp": jenis,
                  "tahun_terdaftar": tahun_terdaftar, "tahun_pajak": tahun, "omzet_tahun_lalu": omzet_tahun_lalu,
                  "pekerjaan_bebas": pekerjaan_bebas,
                  "pernah_lewat_batas": pernah_lewat_batas},
        "rincian": {
            "berhak_tarif_final": berhak,
            "omzet_tidak_kena_pajak": bebas,
            "omzet_kena_pajak_bulan_ini": kena,
            "tarif": pct(r["tarif"]),
            "tenggat_setor": r["tenggat_setor"],
        },
        "pph_final_terutang": tax,
        "dasar_hukum": r["dasar_hukum"],
        "catatan": notes,
    }


# ───────────────────────── PPh 23 ─────────────────────────

def pph23(bruto, jenis="jasa", punya_npwp=True):
    r = load("pph23.json")
    if jenis not in r["tarif"]:
        raise SystemExit(f"Jenis tidak dikenal: {jenis}. Pilih: {', '.join(r['tarif'])}")
    rate = r["tarif"][jenis] * (1 if punya_npwp else r["tanpa_npwp_kali"])
    return {
        "jenis": f"PPh 23 atas {jenis}",
        "input": {"bruto": bruto, "jenis": jenis, "punya_npwp": punya_npwp},
        "rincian": {"dpp": bruto, "tarif": pct(rate)},
        "pph23_terutang": math.floor(bruto * rate),
        "dasar_hukum": r["dasar_hukum"],
        "catatan": ([] if punya_npwp else ["Tanpa NPWP: tarif jadi 2x (100% lebih tinggi)."]) + [
            f"DPP = {r['dpp']}.",
            "Bukan objek PPh 23: " + "; ".join(f"{k} -> {v}" for k, v in r["bukan_pph23"].items()) + ".",
        ],
    }


# ───────────────────────── CLI ─────────────────────────

def show(res):
    print(res["jenis"])
    for k, v in res["input"].items():
        print(f"  {k}: {v}")
    print("Rincian:")
    for k, v in res["rincian"].items():
        if isinstance(v, list):
            print(f"  {k}:")
            for item in v:
                print("    - " + ", ".join(f"{a} {b if not isinstance(b, int) else rp(b)}" for a, b in item.items()))
        else:
            print(f"  {k}: {rp(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else v}")
    key = next(k for k in res if k.endswith("_terutang"))
    if res["rincian"].get("berhak_tarif_final") is False:
        print("HASIL: TIDAK BERHAK PPh final 0,5% - hitung dengan tarif umum (lihat catatan).")
    else:
        print(f"HASIL {key}: {rp(res[key])}")
    print(f"Dasar hukum: {res['dasar_hukum']}")
    for n in res["catatan"]:
        print(f"* {n}")
    print("Bantuan hitung, bukan nasihat pajak resmi. Tarif terakhir dicek: "
          f"{PPH21['terakhir_dicek']} (lihat folder rates/).")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Kalkulator pajak Indonesia")
    ap.add_argument("--json", action="store_true", help="keluaran JSON")
    sub = ap.add_subparsers(dest="cmd", required=True)

    def add(name, help_):
        p = sub.add_parser(name, help=help_)
        p.add_argument("--json", action="store_true", default=argparse.SUPPRESS)
        return p

    def npwp(p):
        p.add_argument("--tanpa-npwp", action="store_true", help="penerima tidak punya NPWP/NIK terpadan")

    p = add("pph21", "PPh 21 pegawai tetap Januari-November (TER)")
    p.add_argument("--bruto", type=float, required=True)
    p.add_argument("--status", required=True)
    npwp(p)
    p = add("pph21-tahunan", "PPh 21 masa pajak terakhir (Desember / keluar kerja)")
    p.add_argument("--bruto-setahun", type=float, required=True)
    p.add_argument("--status", required=True)
    p.add_argument("--iuran-pensiun", type=float, default=0)
    p.add_argument("--zakat", type=float, default=0)
    p.add_argument("--dipotong", type=float, default=0, help="PPh 21 yang sudah dipotong di masa sebelumnya")
    p.add_argument("--bulan-kerja", type=int, default=12)
    npwp(p)
    p = add("pph21-harian", "PPh 21 pegawai tidak tetap harian")
    p.add_argument("--bruto-harian", type=float, required=True)
    npwp(p)
    p = add("pph21-bukan-pegawai", "PPh 21 bukan pegawai / freelancer")
    p.add_argument("--bruto", type=float, required=True)
    npwp(p)
    p = add("ppn", "PPN")
    p.add_argument("--harga", type=float, required=True)
    p.add_argument("--termasuk-ppn", action="store_true")
    p.add_argument("--mewah", action="store_true", help="barang mewah objek PPnBM")
    p = add("umkm", "PPh final UMKM 0,5%%")
    p.add_argument("--omzet", type=float, required=True, help="omzet bulan ini")
    p.add_argument("--omzet-sebelumnya", type=float, default=0, help="omzet Januari s.d. bulan lalu")
    p.add_argument("--jenis", default="orang_pribadi")
    p.add_argument("--tahun-terdaftar", type=int)
    p.add_argument("--tahun", type=int)
    p.add_argument("--omzet-tahun-lalu", type=float,
                   help="omzet setahun tahun lalu; OP/PT perorangan: gabungan pemilik + semua PT perorangan (+ suami-istri)")
    p.add_argument("--pernah-lewat-batas", action="store_true",
                   help="omzet gabungan pernah > Rp4,8 M di tahun pajak sebelumnya")
    p.add_argument("--pekerjaan-bebas", action="store_true", help="omzet dari jasa pekerjaan bebas (PP 20/2026)")
    p = add("pph23", "PPh 23")
    p.add_argument("--bruto", type=float, required=True)
    p.add_argument("--jenis", default="jasa")
    npwp(p)

    a = ap.parse_args(argv)
    for k, v in vars(a).items():
        if isinstance(v, float) and v.is_integer():
            setattr(a, k, int(v))
    n = not getattr(a, "tanpa_npwp", False)
    if a.cmd == "pph21":
        res = pph21_bulanan(a.bruto, a.status, n)
    elif a.cmd == "pph21-tahunan":
        res = pph21_tahunan(a.bruto_setahun, a.status, a.iuran_pensiun, a.zakat, a.dipotong, a.bulan_kerja, n)
    elif a.cmd == "pph21-harian":
        res = pph21_harian(a.bruto_harian, n)
    elif a.cmd == "pph21-bukan-pegawai":
        res = pph21_bukan_pegawai(a.bruto, n)
    elif a.cmd == "ppn":
        res = ppn(a.harga, a.termasuk_ppn, a.mewah)
    elif a.cmd == "umkm":
        res = umkm(a.omzet, a.omzet_sebelumnya, a.jenis, a.tahun_terdaftar, a.tahun, a.omzet_tahun_lalu,
                   a.pekerjaan_bebas, a.pernah_lewat_batas)
    else:
        res = pph23(a.bruto, a.jenis, n)
    if a.json:
        json.dump(res, sys.stdout, ensure_ascii=False, indent=2)
        print()
    else:
        show(res)


if __name__ == "__main__":
    main()
