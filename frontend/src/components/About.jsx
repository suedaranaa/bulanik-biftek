import { useApi } from '../api'

const TUR = { z: 'Z biçimli', s: 'S biçimli', gauss: 'Gauss' }

export default function About() {
  const { veri, hata } = useApi('/model')
  const ad = (grup, id) => grup.kumeler.find((k) => k.id === id).ad

  return (
    <section className="card page">
      <h1>Yöntem</h1>
      <ol>
        <li><b>Bulanıklaştırma:</b> Sıcaklık ve süre, her kümeye 0 ile 1 arasında bir üyelik derecesiyle atanır.</li>
        <li><b>Kural tabanı:</b> 9 “EĞER ... VE ... İSE” kuralı değerlendirilir; VE için küçük olan üyelik alınır.</li>
        <li><b>Çıkarım:</b> Mamdani yönteminde çalışan kuralların çıktı kümeleri birleştirilir.</li>
        <li><b>Durulaştırma:</b> Birleşik şeklin ağırlık merkezi 0-100 arası skoru verir.</li>
        <li><b>Karşılaştırma:</b> Sıfırıncı derece Sugeno, kural güçlerinin sabit değerlerle ağırlıklı ortalamasını alır.</li>
      </ol>

      {hata && <div className="error-box" role="alert">{hata}</div>}
      {veri && (
        <>
          <h3>Kural tablosu</h3>
          <div className="table-wrap">
            <table>
              <thead>
                <tr><th>Sıcaklık \ Süre</th>{veri.girdiler.zaman.kumeler.map((k) => <th key={k.id}>{k.ad}</th>)}</tr>
              </thead>
              <tbody>
                {veri.girdiler.sicaklik.kumeler.map((s) => (
                  <tr key={s.id}>
                    <th>{s.ad}</th>
                    {veri.girdiler.zaman.kumeler.map((z) => (
                      <td key={z.id}>{ad(veri.cikti, veri.kurallar.find((k) => k.sicaklik === s.id && k.zaman === z.id).cikti)}</td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <h3>Üyelik kümeleri</h3>
          <div className="table-wrap">
            <table>
              <thead><tr><th>Değişken</th><th>Küme</th><th>Biçim</th><th>Parametre</th></tr></thead>
              <tbody>
                {Object.values(veri.girdiler).flatMap((g) => g.kumeler.map((k) => (
                  <tr key={g.ad + k.id}><td>{g.ad}</td><td>{k.ad}</td><td>{TUR[k.tur]}</td><td>{k.parametre.join(' / ')}</td></tr>
                )))}
                {veri.cikti.kumeler.map((k) => (
                  <tr key={k.id}><td>Pişme</td><td>{k.ad}</td><td>Üçgen</td><td>{k.parametre.join(' / ')} (Sugeno: {k.sugeno})</td></tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      )}

      <p className="note">
        Eğitim amaçlı bir modeldir. Gıda güvenliği için etin iç sıcaklığı gerçek bir termometreyle ölçülmelidir.
      </p>
    </section>
  )
}
