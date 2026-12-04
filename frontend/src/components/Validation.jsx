import { useState } from 'react'
import axios from 'axios'
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { API, hataMetni } from '../api'

export default function Validation() {
  const [veri, setVeri] = useState(null)
  const [hata, setHata] = useState('')
  const [calisiyor, setCalisiyor] = useState(false)

  const baslat = async () => {
    setCalisiyor(true)
    setHata('')
    try {
      const r = await axios.get(`${API}/validate`)
      setVeri(r.data)
    } catch (err) {
      setHata(hataMetni(err))
    } finally {
      setCalisiyor(false)
    }
  }

  return (
    <div className="two-col">
      <section className="card">
        <h1>Doğrulama</h1>
        <p>
          Bulanık sistemden <b>1000 sentetik örnek</b> üretilir. Random Forest, SVR ve Gradient Boosting
          bu örneklerle eğitilip uzman sistemi ne kadar taklit edebildikleri ölçülür.
        </p>
        <p className="note">
          Bu skorlar modellerin <b>gerçek pişirmeyi</b> değil, bulanık sistemi ne kadar iyi öğrendiğini gösterir.
        </p>
        <button type="button" className="btn-primary" onClick={baslat} disabled={calisiyor}>
          {calisiyor ? 'Eğitiliyor...' : 'Doğrulamayı başlat'}
        </button>
        {hata && <div className="error-box" role="alert">{hata}</div>}
      </section>

      <section className="card">
        {!veri ? <p className="empty">📊 Sonuçlar burada görünecek.</p> : (
          <>
            <h3>R² (test verisi)</h3>
            <div style={{ height: 220 }}>
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={veri} margin={{ top: 5, right: 10, left: -20, bottom: 0 }}>
                  <CartesianGrid strokeDasharray="3 3" vertical={false} />
                  <XAxis dataKey="name" tick={{ fontSize: 11 }} />
                  <YAxis domain={[0, 1]} tick={{ fontSize: 11 }} />
                  <Tooltip />
                  <Bar dataKey="r2" name="R²" fill="#00b894" radius={[4, 4, 0, 0]} isAnimationActive={false} />
                </BarChart>
              </ResponsiveContainer>
            </div>
            <div className="table-wrap">
              <table>
                <thead><tr><th>Model</th><th>R² (test)</th><th>MSE</th><th>5 katlı R²</th></tr></thead>
                <tbody>
                  {veri.map((m) => (
                    <tr key={m.name}><td>{m.name}</td><td>{m.r2}</td><td>{m.mse}</td><td>{m.cv_r2} ± {m.cv_std}</td></tr>
                  ))}
                </tbody>
              </table>
            </div>
          </>
        )}
      </section>
    </div>
  )
}
