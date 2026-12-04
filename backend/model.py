"""Bulanık mantık modeli: üyelik kümeleri, kurallar, Mamdani ve Sugeno çıkarımı."""
from functools import lru_cache

import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl

SICAKLIK_ARALIGI = (42, 103)
ZAMAN_ARALIGI = (8, 40)
CIKTI_ARALIGI = (0, 100)

# Kümelerin tek tanım yeri. Arayüz de grafikleri buradan çizer.
#   z: soldan 1'den 0'a inen   s: sağa doğru 0'dan 1'e çıkan
#   gauss: [merkez, genişlik]  ucgen: [sol, tepe, sağ]
GIRDILER = {
    'sicaklik': {
        'ad': 'Sıcaklık', 'birim': '°C', 'aralik': SICAKLIK_ARALIGI,
        'kumeler': {
            'dusuk': ('Düşük', 'z', [42, 76]),
            'ilik': ('Ilık', 'gauss', [72, 12]),
            'yuksek': ('Yüksek', 's', [80, 103]),
        },
    },
    'zaman': {
        'ad': 'Süre', 'birim': 'dk', 'aralik': ZAMAN_ARALIGI,
        'kumeler': {
            'kisa': ('Kısa', 'z', [8, 26]),
            'orta': ('Orta', 'gauss', [24, 7]),
            'uzun': ('Uzun', 's', [24, 40]),
        },
    },
}

CIKTI = {
    'rare': ('Rare', 'ucgen', [0, 0, 35]),
    'medium': ('Medium', 'ucgen', [30, 50, 70]),
    'well_done': ('Well Done', 'ucgen', [60, 80, 90]),
    'very_well_done': ('Very Well Done', 'ucgen', [80, 100, 100]),
}

# 3 sıcaklık x 3 süre = 9 kuralın tamamı
KURALLAR = [
    ('dusuk', 'kisa', 'rare'),
    ('dusuk', 'orta', 'rare'),
    ('dusuk', 'uzun', 'medium'),
    ('ilik', 'kisa', 'rare'),
    ('ilik', 'orta', 'medium'),
    ('ilik', 'uzun', 'well_done'),
    ('yuksek', 'kisa', 'medium'),
    ('yuksek', 'orta', 'well_done'),
    ('yuksek', 'uzun', 'very_well_done'),
]

# Sıfırıncı derece Sugeno için her çıktı kümesinin sabit değeri
SUGENO_DEGERLERI = {'rare': 12.0, 'medium': 50.0, 'well_done': 77.0, 'very_well_done': 93.0}

UYELIK = {
    'z': lambda x, p: fuzz.zmf(x, *p),
    's': lambda x, p: fuzz.smf(x, *p),
    'gauss': lambda x, p: fuzz.gaussmf(x, *p),
    'ucgen': lambda x, p: fuzz.trimf(x, p),
}


def _evren(aralik):
    return np.arange(aralik[0], aralik[1] + 1, 1)


def _kur():
    girdiler = {}
    for ad, tanim in GIRDILER.items():
        degisken = ctrl.Antecedent(_evren(tanim['aralik']), ad)
        for kume, (_, tur, p) in tanim['kumeler'].items():
            degisken[kume] = UYELIK[tur](degisken.universe, p)
        girdiler[ad] = degisken
    cikti = ctrl.Consequent(_evren(CIKTI_ARALIGI), 'pisme')
    for kume, (_, tur, p) in CIKTI.items():
        cikti[kume] = UYELIK[tur](cikti.universe, p)
    kurallar = [ctrl.Rule(girdiler['sicaklik'][s] & girdiler['zaman'][z], cikti[c]) for s, z, c in KURALLAR]
    return girdiler, cikti, ctrl.ControlSystem(kurallar)


_GIRDI, _CIKTI, _SISTEM = _kur()


def mamdani(sicaklik, zaman):
    """Ağırlık merkezi yöntemiyle durulaştırılmış pişme skoru (0-100)."""
    # Her hesapta yeni simülasyon: aynı anda gelen istekler birbirini bozmaz
    sim = ctrl.ControlSystemSimulation(_SISTEM)
    sim.input['sicaklik'] = sicaklik
    sim.input['zaman'] = zaman
    sim.compute()
    return float(sim.output['pisme'])


def kural_gucleri(sicaklik, zaman):
    """Her kuralın bu girdide ne kadar çalıştığı (VE = en küçük üyelik)."""
    s_var, z_var = _GIRDI['sicaklik'], _GIRDI['zaman']
    sonuc = []
    for s, z, c in KURALLAR:
        a = fuzz.interp_membership(s_var.universe, s_var[s].mf, sicaklik)
        b = fuzz.interp_membership(z_var.universe, z_var[z].mf, zaman)
        sonuc.append((s, z, c, float(min(a, b))))
    return sonuc


def sugeno(sicaklik, zaman):
    gucler = kural_gucleri(sicaklik, zaman)
    toplam = sum(g for *_, g in gucler)
    return sum(g * SUGENO_DEGERLERI[c] for _, _, c, g in gucler) / toplam


def kural_metni(s, z, c):
    return (f"Sıcaklık {GIRDILER['sicaklik']['kumeler'][s][0]} VE "
            f"Süre {GIRDILER['zaman']['kumeler'][z][0]} → {CIKTI[c][0]}")


def _egriler(evren, kumeler):
    """Grafik için ince adımlı noktalar."""
    x = np.linspace(evren[0], evren[-1], int(evren[-1] - evren[0]) * 2 + 1)
    degerler = {k: UYELIK[tur](x, p) for k, (_, tur, p) in kumeler.items()}
    return [{'x': round(float(v), 1), **{k: round(float(d[i]), 3) for k, d in degerler.items()}}
            for i, v in enumerate(x)]


@lru_cache(maxsize=1)
def model_bilgisi():
    girdiler = {
        ad: {
            'ad': t['ad'], 'birim': t['birim'], 'min': t['aralik'][0], 'max': t['aralik'][1],
            'kumeler': [{'id': k, 'ad': v[0], 'tur': v[1], 'parametre': v[2]} for k, v in t['kumeler'].items()],
            'egriler': _egriler(_evren(t['aralik']), t['kumeler']),
        }
        for ad, t in GIRDILER.items()
    }
    return {
        'girdiler': girdiler,
        'cikti': {
            'kumeler': [{'id': k, 'ad': v[0], 'parametre': v[2], 'sugeno': SUGENO_DEGERLERI[k]}
                        for k, v in CIKTI.items()],
            'egriler': _egriler(_evren(CIKTI_ARALIGI), CIKTI),
        },
        'kurallar': [{'sicaklik': s, 'zaman': z, 'cikti': c} for s, z, c in KURALLAR],
    }


@lru_cache(maxsize=1)
def karar_yuzeyi():
    """Bütün tam sayı girdiler için iki yöntemin skor tablosu."""
    sicakliklar = list(range(SICAKLIK_ARALIGI[0], SICAKLIK_ARALIGI[1] + 1))
    sureler = list(range(ZAMAN_ARALIGI[0], ZAMAN_ARALIGI[1] + 1))
    return {
        'sicaklik': sicakliklar,
        'zaman': sureler,
        'mamdani': [[round(mamdani(t, z), 1) for t in sicakliklar] for z in sureler],
        'sugeno': [[round(sugeno(t, z), 1) for t in sicakliklar] for z in sureler],
    }
