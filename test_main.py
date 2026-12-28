import unittest
from main import fiyatlari_oku, aylik_maliyet, kademeli_maliyet, hesapla, esikler

class HesapTesti(unittest.TestCase):
    def setUp(self):
        self.f = fiyatlari_oku()
    def test_tek_kademe(self):
        self.assertEqual(aylik_maliyet(33, .0015, 1000), 0)
        self.assertAlmostEqual(aylik_maliyet(34, .0015, 1000), .03)
        self.assertAlmostEqual(aylik_maliyet(1000, .0015, 1000), 43.50)
    def test_senaryolar(self):
        for n, c, p in [(1000, 43.50, 8.99), (100000, 4498.50, 10650.50), (1000000, 32498.50, 119891.50)]:
            r = hesapla(n, self.f)
            self.assertAlmostEqual(r["api_maliyeti_usd"], c)
            self.assertAlmostEqual(r["tahmini_kar_usd"], p)
    def test_sinir(self):
        self.assertEqual(esikler(self.f), (34, 917))
        self.assertLessEqual(hesapla(916, self.f)["tahmini_kar_usd"], 0)
        self.assertGreater(hesapla(917, self.f)["tahmini_kar_usd"], 0)
    def test_gecersiz(self):
        with self.assertRaises(ValueError):
            hesapla(-1, self.f)
    def test_kademe_gecisi(self):
        f = dict(self.f, ay_gun=1)
        self.assertAlmostEqual(kademeli_maliyet(5_000_000, f), 7498.50)
        self.assertAlmostEqual(kademeli_maliyet(5_000_001, f), 7498.501)

if __name__ == "__main__":
    unittest.main()
