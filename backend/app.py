import math
import os
import threading

from flask import Flask, jsonify, request
from flask_cors import CORS

import model
from validation import dogrulama_sonuclari

app = Flask(__name__)
CORS(app)
app.json.ensure_ascii = False


def etiketle(skor):
    if skor <= 35:
        return "RARE", "💡 Biraz soğuk. Dışını mühürleyin."
    if skor <= 65:
        return "MEDIUM", "✅ İdeal lezzet dengesi."
    if skor <= 85:
        return "WELL DONE", "⚠️ Et suyunu kaybediyor. Tereyağı ile dinlendirin."
    return "VERY WELL DONE", "🔥 Et sertleşti. Sos ile servis edin."


def sayi_oku(veri, ad):
    deger = veri[ad]
    if isinstance(deger, bool):
        raise ValueError(ad)
    deger = float(deger)
    if not math.isfinite(deger):
        raise ValueError(ad)
    return deger


@app.get('/')
def kok():
    return jsonify({'ad': 'Bulanık Biftek API',
                    'uclar': ['GET /health', 'GET /model', 'POST /predict', 'GET /surface', 'GET /validate']})


@app.get('/health')
def saglik():
    return jsonify({'status': 'ok'})


@app.get('/model')
def model_ucu():
    return jsonify(model.model_bilgisi())


@app.post('/predict')
def predict():
    veri = request.get_json(silent=True)
    try:
        t = sayi_oku(veri, 'sicaklik')
        z = sayi_oku(veri, 'zaman')
    except (KeyError, TypeError, ValueError):
        return jsonify({'error': 'sicaklik ve zaman sayı olmalı.'}), 400

    (t_min, t_max), (z_min, z_max) = model.SICAKLIK_ARALIGI, model.ZAMAN_ARALIGI
    if not (t_min <= t <= t_max and z_min <= z <= z_max):
        return jsonify({'error': f'Sınır dışı değerler! Sıcaklık {t_min}-{t_max} °C, süre {z_min}-{z_max} dk.'}), 400

    skor = model.mamdani(t, z)
    etiket, notu = etiketle(skor)
    tavsiye = [notu]
    if t < 60 and z > 35:
        tavsiye.append("⏳ Teknik uyarı: Bakteri riski (düşük ısı, uzun süre).")
    if t > 95 and z > 25:
        tavsiye.append("🔥 Kritik uyarı: Dış yüzey yanma riski.")

    calisan = sorted((k for k in model.kural_gucleri(t, z) if k[3] >= 0.01), key=lambda k: -k[3])
    return jsonify({
        'status': 'success',
        'score': round(skor, 2),
        'sugeno_score': round(model.sugeno(t, z), 2),
        'label': etiket,
        'advice': tavsiye,
        'rules': [{'text': model.kural_metni(s, zk, c), 'strength': round(g, 2)} for s, zk, c, g in calisan],
    })


@app.get('/surface')
def yuzey():
    return jsonify(model.karar_yuzeyi())


@app.get('/validate')
def validate():
    return jsonify(dogrulama_sonuclari())


if __name__ == '__main__':
    # Karar yüzeyi birkaç saniye sürer; ilk ziyaretçi beklemesin diye arka planda hazırlanır
    threading.Thread(target=model.karar_yuzeyi, daemon=True).start()
    app.run(debug=os.environ.get('FLASK_DEBUG') == '1', port=int(os.environ.get('PORT', 5000)))
