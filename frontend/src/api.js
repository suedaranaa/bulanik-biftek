import { useEffect, useState } from 'react'
import axios from 'axios'

export const API = import.meta.env.VITE_API_URL || 'http://localhost:5000'

export const hataMetni = (err) =>
  err.response?.data?.error || 'Sunucuya ulaşılamadı. backend/app.py çalışıyor mu?'

// Skora göre etin rengi: açık pembeden koyu kahveye
const RENK_DURAKLARI = [
  [10, [250, 196, 186]],
  [35, [224, 108, 108]],
  [55, [178, 74, 68]],
  [72, [140, 88, 66]],
  [90, [62, 38, 24]],
]

export const etRengi = (skor) => {
  if (skor == null) return '#dfe6e9'
  const i = RENK_DURAKLARI.findIndex(([s]) => skor <= s)
  if (i === 0) return `rgb(${RENK_DURAKLARI[0][1]})`
  if (i === -1) return `rgb(${RENK_DURAKLARI.at(-1)[1]})`
  const [a, ra] = RENK_DURAKLARI[i - 1]
  const [b, rb] = RENK_DURAKLARI[i]
  const o = (skor - a) / (b - a)
  return `rgb(${ra.map((v, k) => Math.round(v + (rb[k] - v) * o))})`
}

// Tek seferlik GET istekleri
export function useApi(path) {
  const [durum, setDurum] = useState({ veri: null, hata: '' })

  useEffect(() => {
    const iptal = new AbortController()
    axios.get(`${API}${path}`, { signal: iptal.signal })
      .then((r) => setDurum({ veri: r.data, hata: '' }))
      .catch((err) => { if (!axios.isCancel(err)) setDurum({ veri: null, hata: hataMetni(err) }) })
    return () => iptal.abort()
  }, [path])

  return durum
}
