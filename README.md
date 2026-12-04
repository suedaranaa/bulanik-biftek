# 🥩 Bulanık Biftek

> 🎓 **Ders projesi:** Bu çalışma, üniversite eğitimim sırasında derste işlenen **bulanık mantık** konusunu uygulayarak pekiştirmek amacıyla geliştirilmiştir. Öğrenme odaklıdır; gerçek mutfak ya da gıda güvenliği kararları için tasarlanmamıştır.

Pişirme sıcaklığı ve süresine göre bifteğin pişme derecesini **bulanık mantıkla** tahmin eden web uygulaması.
Python (Flask, scikit-fuzzy) sunucu ve React (Vite, Recharts) arayüzden oluşur.

![Kontrol paneli](docs/img/panel.jpg)

## Özellikler

| Sayfa | İçerik |
|---|---|
| **Panel** | Sürgüyle anlık sonuç, Mamdani ve Sugeno skorları, "Neden bu sonuç?" listesi, üyelik grafikleri |
| **Karar yüzeyi** | Bütün sıcaklık ve süre çiftleri için ısı haritası; iki yöntemin farkı |
| **Doğrulama** | Random Forest, SVR ve Gradient Boosting'in uzman sistemi taklit başarısı (R², MSE, 5 katlı çapraz doğrulama) |
| **Yöntem** | Kural tablosu ve küme parametreleri |

| Karar yüzeyi | Doğrulama |
|---|---|
| ![Karar yüzeyi](docs/img/karar-yuzeyi.jpg) | ![Doğrulama](docs/img/dogrulama.jpg) |

## Hızlı başlangıç

Gerekenler: Python 3.12 ve Node.js 22 (ya da 20.19+).

**1. Sunucu**

```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

**2. Arayüz** (ikinci bir terminalde)

```bash
cd frontend
npm install
npm run dev
```

Tarayıcıda `http://localhost:5173` adresini açın.

Kurulum bir kez yapıldıktan sonra Windows'ta `baslat.bat` dosyasına çift tıklamak ikisini birden açar.

Sunucu başka bir adresteyse `frontend/.env.example` dosyasını `.env` olarak kopyalayıp `VITE_API_URL` değerini değiştirin.

## Model

**Girdiler**

| Değişken | Aralık | Kümeler |
|---|---|---|
| Sıcaklık | 42 – 103 °C | Düşük (Z: 42–76), Ilık (Gauss: 72, 12), Yüksek (S: 80–103) |
| Süre | 8 – 40 dk | Kısa (Z: 8–26), Orta (Gauss: 24, 7), Uzun (S: 24–40) |

**Çıktı** (0–100): Rare (0, 0, 35), Medium (30, 50, 70), Well Done (60, 80, 90), Very Well Done (80, 100, 100)

**Kurallar**

| Sıcaklık \ Süre | Kısa | Orta | Uzun |
|---|---|---|---|
| **Düşük** | Rare | Rare | Medium |
| **Ilık** | Rare | Medium | Well Done |
| **Yüksek** | Medium | Well Done | Very Well Done |

VE işlemi en küçük üyeliktir. Mamdani çıkarımı ağırlık merkeziyle durulaştırılır.
Sugeno karşılaştırmasında çıktı sabitleri 12, 50, 77 ve 93'tür.

### Küme ayarları neden değişti?

İlk sürümde komşu kümeler yeterince örtüşmüyordu. Sonuçları:

| Ölçüm (tüm tam sayı girdiler) | İlk sürüm | Şimdi |
|---|---|---|
| Süre uzayınca skorun en büyük düşüşü | 5,1 puan | 1 puandan az |
| Komşu iki girdi arasındaki en büyük sıçrama | 18,7 puan | 3,3 puan |
| Skor aralığı | 11,7 – 93,3 | 14,9 – 86,6 |

Bedeli: skor aralığı biraz daraldı. Küme tanımlarının tek yeri `backend/model.py` dosyasıdır; arayüz grafikleri oradan çizer.

## API

| Uç | Açıklama |
|---|---|
| `GET /health` | Sunucu ayakta mı |
| `GET /model` | Kümeler, eğriler ve kurallar |
| `POST /predict` | `{"sicaklik": 72, "zaman": 24}` → skor, etiket, tavsiye, çalışan kurallar |
| `GET /surface` | Bütün girdiler için skor tablosu |
| `GET /validate` | Model karşılaştırma sonuçları |

Geçersiz girdide `400` ve açıklayıcı bir `error` alanı döner.

## Test

```bash
cd backend
python -m unittest
```

```bash
cd frontend
npm run lint
npm run build
```

Testler kural tablosunun eksiksizliğini, kümeler arasında boşluk olmadığını, ısı ya da süre artınca skorun belirgin biçimde gerilemediğini, ani sıçrama olmadığını ve API'nin hatalı girdileri reddettiğini denetler.

## Klasör yapısı

```text
backend/
  app.py          Flask uçları
  model.py        Bulanık kümeler, kurallar, Mamdani ve Sugeno
  validation.py   Makine öğrenmesi karşılaştırması
  test_app.py     Testler
frontend/
  src/components/ Panel, karar yüzeyi, doğrulama, yöntem
docs/             Proje raporu ve ekran görüntüleri
```

## Sınırlar

- Eğitim amaçlı bir modeldir; gerçek pişirme ölçümleriyle doğrulanmamıştır.
- Doğrulama skorları, modellerin gerçek pişirmeyi değil bulanık sistemi ne kadar iyi öğrendiğini gösterir.
- Etin kalınlığı, başlangıç sıcaklığı ve pişirme yöntemi modele dahil değildir.
- Gıda güvenliği için iç sıcaklık termometreyle ölçülmelidir.

## Olası geliştirmeler

- Et kalınlığını üçüncü girdi olarak eklemek
- Küme parametrelerini gerçek ölçümlerle ayarlamak
- Birinci derece Sugeno ya da ANFIS ile karşılaştırma
