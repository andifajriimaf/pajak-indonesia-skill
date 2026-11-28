import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import calc  # noqa: E402


class PPh21(unittest.TestCase):
    def test_ptkp(self):
        self.assertEqual(calc.ptkp("TK/0"), 54_000_000)
        self.assertEqual(calc.ptkp("K/1"), 63_000_000)
        self.assertEqual(calc.ptkp("K/3"), 72_000_000)

    def test_category_matches_ptkp(self):
        for status, cat in [("TK/0", "A"), ("TK/1", "A"), ("K/0", "A"), ("TK/2", "B"),
                            ("K/1", "B"), ("TK/3", "B"), ("K/2", "B"), ("K/3", "C")]:
            self.assertEqual(calc.ter_category(status), cat)

    def test_ter_table_is_continuous(self):
        import csv
        rows = list(csv.DictReader(open(calc.RATES / "ter_bulanan.csv")))
        for cat, n in [("A", 44), ("B", 40), ("C", 41)]:
            r = [x for x in rows if x["kategori"] == cat]
            self.assertEqual(len(r), n)
            for a, b in zip(r, r[1:]):
                self.assertEqual(int(b["batas_bawah"]), int(a["batas_atas"]) + 1)
            self.assertEqual(r[-1]["tarif"], "0.3400")

    def test_ter_boundaries(self):
        self.assertEqual(calc.pph21_bulanan(5_400_000, "TK/0")["pph21_terutang"], 0)
        self.assertEqual(calc.pph21_bulanan(5_400_001, "TK/0")["pph21_terutang"], 13_500)
        self.assertEqual(calc.pph21_bulanan(10_000_000, "TK/0")["pph21_terutang"], 200_000)
        self.assertEqual(calc.pph21_bulanan(12_000_000, "K/1")["pph21_terutang"], 360_000)
        self.assertEqual(calc.pph21_bulanan(20_000_000, "K/3")["pph21_terutang"], 1_600_000)

    def test_no_npwp_surcharge(self):
        self.assertEqual(calc.pph21_bulanan(10_000_000, "TK/0", punya_npwp=False)["pph21_terutang"], 240_000)

    def test_annual(self):
        r = calc.pph21_tahunan(150_000_000, "TK/0", iuran_pensiun=2_400_000, dipotong=9_000_000)
        self.assertEqual(r["rincian"]["biaya_jabatan"], 6_000_000)
        self.assertEqual(r["rincian"]["pkp_dibulatkan"], 87_600_000)
        self.assertEqual(r["rincian"]["pph21_setahun"], 7_140_000)
        self.assertEqual(r["pph21_terutang"], -1_860_000)

    def test_annual_below_ptkp(self):
        self.assertEqual(calc.pph21_tahunan(50_000_000, "TK/0")["rincian"]["pph21_setahun"], 0)

    def test_pasal17_top_bracket(self):
        tax, _ = calc.pasal17(6_000_000_000)
        self.assertEqual(tax, 3_000_000 + 28_500_000 + 62_500_000 + 1_350_000_000 + 350_000_000)

    def test_daily(self):
        self.assertEqual(calc.pph21_harian(450_000)["pph21_terutang"], 0)
        self.assertEqual(calc.pph21_harian(600_000)["pph21_terutang"], 3_000)
        self.assertEqual(calc.pph21_harian(3_000_000)["pph21_terutang"], 75_000)

    def test_non_employee(self):
        self.assertEqual(calc.pph21_bukan_pegawai(10_000_000)["pph21_terutang"], 250_000)
        # DPP 150 jt: 60 jt x 5% + 90 jt x 15%, tanpa kumulatif pembayaran sebelumnya
        self.assertEqual(calc.pph21_bukan_pegawai(300_000_000)["pph21_terutang"], 3_000_000 + 13_500_000)


class PPN(unittest.TestCase):
    def test_non_luxury_effective_11(self):
        r = calc.ppn(1_000_000)
        self.assertEqual(r["rincian"]["dpp"], 916_666)
        self.assertEqual(r["ppn_terutang"], 110_000)

    def test_inclusive_price(self):
        self.assertEqual(calc.ppn(1_110_000, termasuk_ppn=True)["rincian"]["harga_jual"], 1_000_000)

    def test_luxury(self):
        self.assertEqual(calc.ppn(1_000_000, mewah=True)["ppn_terutang"], 120_000)


class UMKM(unittest.TestCase):
    def test_op_exemption_crossing(self):
        self.assertEqual(calc.umkm(80_000_000, 450_000_000)["pph_final_terutang"], 150_000)

    def test_op_under_exemption(self):
        self.assertEqual(calc.umkm(40_000_000, 100_000_000)["pph_final_terutang"], 0)

    def test_pt_no_exemption(self):
        self.assertEqual(calc.umkm(100_000_000, 0, jenis="pt")["pph_final_terutang"], 500_000)

    def test_period_expired_pt_not_eligible(self):
        r = calc.umkm(10_000_000, 0, jenis="pt", tahun_terdaftar=2020, tahun=2026)
        self.assertFalse(r["rincian"]["berhak_tarif_final"])
        self.assertEqual(r["pph_final_terutang"], 0)

    def test_op_no_time_limit(self):
        r = calc.umkm(600_000_000, 0, tahun_terdaftar=2018, tahun=2026, omzet_tahun_lalu=1_000_000_000)
        self.assertTrue(r["rincian"]["berhak_tarif_final"])
        self.assertEqual(r["pph_final_terutang"], 500_000)

    def test_historical_year_uses_old_limit(self):
        self.assertFalse(calc.umkm(10_000_000, jenis="pt_perorangan", tahun_terdaftar=2021, tahun=2025)["rincian"]["berhak_tarif_final"])
        self.assertTrue(calc.umkm(10_000_000, tahun_terdaftar=2018, tahun=2025)["rincian"]["berhak_tarif_final"])

    def test_past_breach_is_permanent(self):
        r = calc.umkm(10_000_000, omzet_tahun_lalu=1_000_000_000, pernah_lewat_batas=True)
        self.assertFalse(r["rincian"]["berhak_tarif_final"])

    def test_pekerjaan_bebas_not_eligible(self):
        r = calc.umkm(50_000_000, 600_000_000, pekerjaan_bebas=True)
        self.assertFalse(r["rincian"]["berhak_tarif_final"])
        self.assertEqual(r["pph_final_terutang"], 0)

    def test_new_cv_not_eligible(self):
        self.assertFalse(calc.umkm(10_000_000, jenis="cv", tahun_terdaftar=2027, tahun=2027)["rincian"]["berhak_tarif_final"])
        r = calc.umkm(10_000_000, jenis="cv", tahun_terdaftar=2026, tahun=2026)
        self.assertTrue(r["rincian"]["berhak_tarif_final"])
        self.assertTrue(any("22 April 2026" in n for n in r["catatan"]))
        self.assertTrue(calc.umkm(10_000_000, jenis="cv", tahun_terdaftar=2024, tahun=2026)["rincian"]["berhak_tarif_final"])

    def test_old_cooperative_extended_to_2029(self):
        self.assertTrue(calc.umkm(10_000_000, jenis="koperasi", tahun_terdaftar=2021, tahun=2029)["rincian"]["berhak_tarif_final"])
        self.assertFalse(calc.umkm(10_000_000, jenis="koperasi", tahun_terdaftar=2021, tahun=2030)["rincian"]["berhak_tarif_final"])

    def test_last_year_over_limit_not_eligible(self):
        r = calc.umkm(100_000_000, 0, jenis="pt", omzet_tahun_lalu=5_000_000_000)
        self.assertFalse(r["rincian"]["berhak_tarif_final"])
        r = calc.umkm(100_000_000, 5_000_000_000, jenis="pt", omzet_tahun_lalu=5_000_000_000)
        self.assertFalse(any("tetap 0,5%" in n for n in r["catatan"]))


class PPh23(unittest.TestCase):
    def test_service(self):
        self.assertEqual(calc.pph23(5_000_000)["pph23_terutang"], 100_000)
        self.assertEqual(calc.pph23(5_000_000, punya_npwp=False)["pph23_terutang"], 200_000)
        self.assertEqual(calc.pph23(1_000_000, jenis="royalti")["pph23_terutang"], 150_000)


if __name__ == "__main__":
    unittest.main()
