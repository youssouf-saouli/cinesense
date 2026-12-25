import { Routes, Route } from 'react-router-dom'
import Navbar from './components/Navbar.jsx'
import MoviesPage from './pages/MoviesPage.jsx'
import AddMoviePage from './pages/AddMoviePage.jsx'
import MovieDetailPage from './pages/MovieDetailPage.jsx'
import { useLang } from './i18n.jsx'
import { LogoMark } from './components/Logo.jsx'
import './App.css'

export default function App() {
  const { t } = useLang()
  return (
    <div className="app">
      <Navbar />
      <main className="main" id="main">
        <Routes>
          <Route path="/" element={<MoviesPage />} />
          <Route path="/movies/add" element={<AddMoviePage />} />
          <Route path="/movies/:id" element={<MovieDetailPage />} />
        </Routes>
      </main>
      <footer className="footer">
        <span className="foot-brand"><LogoMark size={22} /> © {new Date().getFullYear()} Youssouf SAOULI · <a href="https://github.com/youssouf-saouli/cinesense">GitHub</a></span>
        <span className="muted">{t.footer}</span>
        <a className="muted small tmdb-credit" href="https://www.themoviedb.org/" target="_blank" rel="noopener noreferrer">
          <strong>TMDB</strong> · {t.tmdb}
        </a>
      </footer>
    </div>
  )
}
