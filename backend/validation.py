"""Makine öğrenmesi modelleri bulanık sistemi ne kadar iyi taklit ediyor?"""
from functools import lru_cache

import numpy as np
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.model_selection import KFold, cross_val_score, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVR

from model import SICAKLIK_ARALIGI, ZAMAN_ARALIGI, mamdani

ORNEK_SAYISI = 1000


@lru_cache(maxsize=1)
def dogrulama_sonuclari():
    rng = np.random.default_rng(42)
    X = np.column_stack([rng.uniform(*SICAKLIK_ARALIGI, ORNEK_SAYISI), rng.uniform(*ZAMAN_ARALIGI, ORNEK_SAYISI)])
    y = np.array([mamdani(t, z) for t, z in X])
    X_egitim, X_test, y_egitim, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    modeller = {
        "Random Forest": RandomForestRegressor(n_estimators=50, random_state=42),
        # SVR ölçeğe duyarlıdır: önce girdiler aynı ölçeğe getirilir
        "SVR (SVM)": make_pipeline(StandardScaler(), SVR(kernel='rbf', C=100)),
        "Gradient Boosting": GradientBoostingRegressor(random_state=42),
    }
    katlar = KFold(n_splits=5, shuffle=True, random_state=42)

    sonuclar = []
    for ad, m in modeller.items():
        capraz = cross_val_score(m, X, y, cv=katlar, scoring='r2')
        m.fit(X_egitim, y_egitim)
        tahmin = m.predict(X_test)
        sonuclar.append({
            "name": ad,
            "r2": round(float(r2_score(y_test, tahmin)), 4),
            "mse": round(float(mean_squared_error(y_test, tahmin)), 2),
            "cv_r2": round(float(capraz.mean()), 4),
            "cv_std": round(float(capraz.std()), 4),
        })
    return sonuclar
