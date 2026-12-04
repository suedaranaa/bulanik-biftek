import unittest

import numpy as np

import app as uygulama
import model


class ModelTesti(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.yuzey = model.karar_yuzeyi()

    def test_kural_tablosu_eksiksiz(self):
        self.assertEqual(len({(s, z) for s, z, _ in model.KURALLAR}), 9)

    def test_her_girdi_bir_kumeye_belirgin_uye(self):
        # Hiçbir girdi bütün kümelerin dışında (boşlukta) kalmamalı
        for tanim in model.model_bilgisi()['girdiler'].values():
            for nokta in tanim['egriler']:
                self.assertGreaterEqual(max(nokta[k['id']] for k in tanim['kumeler']), 0.3, nokta)

    def test_isi_ya_da_sure_artinca_pisme_gerilemez(self):
        for yontem in ('mamdani', 'sugeno'):
            tablo = np.array(self.yuzey[yontem])
            for eksen in (0, 1):
                # 1 puandan küçük oynama durulaştırma yuvarlamasıdır
                self.assertGreater(np.diff(tablo, axis=eksen).min(), -1.0, (yontem, eksen))

    def test_ani_sicrama_yok(self):
        tablo = np.array(self.yuzey['mamdani'])
        for eksen in (0, 1):
            self.assertLess(np.abs(np.diff(tablo, axis=eksen)).max(), 10)


class ApiTesti(unittest.TestCase):
    def setUp(self):
        self.c = uygulama.app.test_client()

    def hesapla(self, t, z):
        return self.c.post('/predict', json={'sicaklik': t, 'zaman': z})

    def test_temel_uclar(self):
        for yol in ('/', '/health', '/model', '/surface'):
            self.assertEqual(self.c.get(yol).status_code, 200, yol)

    def test_uc_degerler(self):
        self.assertEqual(self.hesapla(45, 9).get_json()['label'], 'RARE')
        self.assertEqual(self.hesapla(102, 39).get_json()['label'], 'VERY WELL DONE')

    def test_orta_nokta(self):
        j = self.hesapla(72, 24).get_json()
        self.assertEqual(j['label'], 'MEDIUM')
        self.assertIn('Medium', j['rules'][0]['text'])

    def test_hatali_girdi(self):
        for t in (200, 'abc', None, True, 'nan', 'inf'):
            self.assertEqual(self.hesapla(t, 20).status_code, 400, t)
        self.assertEqual(self.c.post('/predict', data='x').status_code, 400)
        self.assertEqual(self.c.post('/predict', json=[1, 2]).status_code, 400)

    def test_dogrulama(self):
        sonuc = self.c.get('/validate').get_json()
        self.assertEqual(len(sonuc), 3)
        for m in sonuc:
            self.assertGreater(m['cv_r2'], 0.9, m['name'])


if __name__ == '__main__':
    unittest.main()
