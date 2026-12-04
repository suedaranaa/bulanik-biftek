import { useEffect, useState } from 'react'
import axios from 'axios'
import { API, etRengi, hataMetni, useApi } from '../api'
import MembershipChart from './MembershipChart'

const ORNEKLER = [
  { ad: 'Az pişmiş', sicaklik: 52, zaman: 12 },
  { ad: 'Orta', sicaklik: 72, zaman: 24 },
  { ad: 'İyi pişmiş', sicaklik: 90, zaman: 32 },
  { ad: 'Çok pişmiş', sicaklik: 102, zaman: 39 },
]

function Surgu({ etiket, birim, deger, min, max, sinif, degistir }) {
  return (
    <div className="input-group">
      <label htmlFor={sinif}><span>{etiket}</span> <span className="val-display">{deger} {birim}</span></label>
      <input id={sinif} type="range" min={min} max={max} value={deger}
        onChange={(e) => degistir(Number(e.target.value))} />
      <div className="range-ends"><span>{min}</span><span>{max}</span></div>
    </div>
  )
}

export default function Home() {
  const [sicaklik, setSicaklik] = useState(70)
  const [zaman, setZaman] = useState(20)
  const [cevap, setCevap] = useState({ sonuc: null, hata: '' })
  const model = useApi('/model')

  // Sürgü durunca kendiliğinden hesapla
  useEffect(() => {
    const iptal = new AbortController()
    const bekle = setTimeout(() => {
      axios.post(`${API}/predict`, { sicaklik, zaman }, { signal: iptal.signal })
        .then((r) => setCevap({ sonuc: r.data, hata: '' }))
        .catch((err) => { if (!axios.isCancel(err)) setCevap({ sonuc: null, hata: hataMetni(err) }) })
    }, 200)
    return () => { clearTimeout(bekle); iptal.abort() }
  }, [sicaklik, zaman])

  const { sonuc, hata } = cevap
  const m = model.veri

  return (
    <div className="home-layout">
      <section className="card left-panel">
        <h1>Kontrol Paneli</h1>
        <p className="subtitle">Sürgüleri kaydır; sonuç kendiliğinden güncellenir.</p>

        <Surgu etiket="Sıcaklık" birim="°C" min={42} max={103} sinif="temp" deger={sicaklik} degistir={setSicaklik} />
        <Surgu etiket="Süre" birim="dk" min={8} max={40} sinif="time" deger={zaman} degistir={setZaman} />

        <div className="presets" aria-label="Hazır örnekler">
          {ORNEKLER.map((o) => (
            <button key={o.ad} type="button" className="chip"
              onClick={() => { setSicaklik(o.sicaklik); setZaman(o.zaman) }}>{o.ad}</button>
          ))}
        </div>

        {hata && <div className="error-box" role="alert">{hata}</div>}

        <div className="result" aria-live="polite">
          <div className="steak-circle" style={{ backgroundColor: etRengi(sonuc?.score) }} />
          <h2>{sonuc ? sonuc.label : 'Bekleniyor...'}</h2>
          {sonuc && (
            <>
              <div className="res-score">Pişme skoru: {sonuc.score} / 100</div>
              <div className="methods">
                <div><span>Mamdani</span><b>{sonuc.score}</b></div>
                <div><span>Sugeno</span><b>{sonuc.sugeno_score}</b></div>
              </div>
              <ul className="advice">{sonuc.advice.map((a) => <li key={a}>{a}</li>)}</ul>
              <div className="rules-box">
                <strong>Neden bu sonuç?</strong>
                {sonuc.rules.map((k) => (
                  <div key={k.text} className="rule-row">
                    <div className="rule-text"><span>{k.text}</span><b>{k.strength}</b></div>
                    <div className="rule-bar"><div style={{ width: `${k.strength * 100}%` }} /></div>
                  </div>
                ))}
              </div>
            </>
          )}
        </div>
      </section>

      <div className="charts">
        {model.hata && <div className="error-box">{model.hata}</div>}
        {m && (
          <>
            <div className="charts-top">
              <MembershipChart baslik="Sıcaklık kümeleri" rozet="Girdi 1" birim="°C"
                egriler={m.girdiler.sicaklik.egriler} kumeler={m.girdiler.sicaklik.kumeler}
                isaret={sicaklik} isaretAdi="Şu an" />
              <MembershipChart baslik="Süre kümeleri" rozet="Girdi 2" birim="dk"
                egriler={m.girdiler.zaman.egriler} kumeler={m.girdiler.zaman.kumeler}
                isaret={zaman} isaretAdi="Şu an" />
            </div>
            <MembershipChart baslik="Pişme derecesi (çıktı)" rozet="Durulaştırma"
              egriler={m.cikti.egriler} kumeler={m.cikti.kumeler}
              isaret={sonuc?.score} isaretAdi="Sonuç" />
          </>
        )}
      </div>
    </div>
  )
}
