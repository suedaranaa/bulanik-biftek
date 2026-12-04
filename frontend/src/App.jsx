import { lazy, Suspense } from 'react'
import { BrowserRouter, NavLink, Route, Routes } from 'react-router-dom'
import './App.css'

const Home = lazy(() => import('./components/Home'))
const Surface = lazy(() => import('./components/Surface'))
const Validation = lazy(() => import('./components/Validation'))
const About = lazy(() => import('./components/About'))

const SAYFALAR = [['/', 'Panel'], ['/yuzey', 'Karar yüzeyi'], ['/validate', 'Doğrulama'], ['/yontem', 'Yöntem']]

export default function App() {
  return (
    <BrowserRouter>
      <nav className="navbar">
        <div className="brand"><span aria-hidden="true">🥩</span> Bulanık Biftek</div>
        <div className="nav-links">
          {SAYFALAR.map(([yol, ad]) => <NavLink key={yol} to={yol} end className="nav-item">{ad}</NavLink>)}
        </div>
      </nav>
      <main>
        <Suspense fallback={<p>Yükleniyor...</p>}>
          <Routes>
            <Route path="/" element={<Home />} />
            <Route path="/yuzey" element={<Surface />} />
            <Route path="/validate" element={<Validation />} />
            <Route path="/yontem" element={<About />} />
            <Route path="*" element={<Home />} />
          </Routes>
        </Suspense>
      </main>
    </BrowserRouter>
  )
}
