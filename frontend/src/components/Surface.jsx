import { useState } from 'react'
import { etRengi, useApi } from '../api'

const GORUNUMLER = [['mamdani', 'Mamdani'], ['sugeno', 'Sugeno'], ['fark', 'İki yöntemin farkı']]

export default function Surface() {
  const { veri, hata } = useApi('/surface')
  const [gorunum, setGorunum] = useState('mamdani')
  const [secili, setSecili] = useState(null)

  const deger = (i, j) => gorunum === 'fark'
    ? Math.abs(veri.mamdani[i][j] - veri.sugeno[i][j])
    : veri[gorunum][i][j]
  const renk = (d) => gorunum === 'fark' ? `rgba(108, 92, 231, ${Math.min(1, 0.06 + d / 12)})` : etRengi(d)

  return (
    <section className="card page">
      <h1>Karar Yüzeyi</h1>
      <p className="subtitle">Bütün sıcaklık ve süre çiftleri için sonuç. Bir kareye gel ya da dokun.</p>

      <div className="presets">
        {GORUNUMLER.map(([id, ad]) => (
          <button key={id} type="button" className={`chip ${gorunum === id ? 'active' : ''}`}
            onClick={() => setGorunum(id)}>{ad}</button>
        ))}
      </div>

      {hata && <div className="error-box" role="alert">{hata}</div>}
      {!veri && !hata && <p>Hesaplanıyor... (ilk açılışta birkaç saniye sürer)</p>}

      {veri && (
        <>
          <div className="readout">
            {secili
              ? <>Sıcaklık <b>{veri.sicaklik[secili[1]]} °C</b> · Süre <b>{veri.zaman[secili[0]]} dk</b> · Mamdani <b>{veri.mamdani[secili[0]][secili[1]]}</b> · Sugeno <b>{veri.sugeno[secili[0]][secili[1]]}</b></>
              : 'Açık renk az pişmiş, koyu renk çok pişmiş.'}
          </div>
          <div className="scale">
            {(gorunum === 'fark' ? [0, 3, 6, 9, 12] : [15, 35, 55, 72, 87]).map((d) => (
              <span key={d}><i style={{ background: renk(d) }} />{d}</span>
            ))}
          </div>
          <div className="heat-wrap">
            <div className="heat-y">Süre (dk) ↑</div>
            <div className="heat" style={{ gridTemplateColumns: `repeat(${veri.sicaklik.length}, 1fr)` }}>
              {[...veri.zaman.keys()].reverse().map((i) => veri.sicaklik.map((t, j) => (
                <div key={`${i}-${t}`} className="cell" style={{ background: renk(deger(i, j)) }}
                  onMouseEnter={() => setSecili([i, j])} onClick={() => setSecili([i, j])} />
              )))}
            </div>
          </div>
          <div className="heat-x"><span>{veri.sicaklik[0]} °C</span><span>Sıcaklık →</span><span>{veri.sicaklik.at(-1)} °C</span></div>
        </>
      )}
    </section>
  )
}
