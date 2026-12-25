import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { fetchMovies } from '../api/movies.js'
import MovieCard from '../components/MovieCard.jsx'
import Poster from '../components/Poster.jsx'
import Stars from '../components/Stars.jsx'
import MoodMeter, { loadMood, moodScore } from '../components/MoodMeter.jsx'
import { Search, Info, ArrowRight } from '../components/Icons.jsx'
import { useLang } from '../i18n.jsx'

export const GENRES = ['Action', 'Comedy', 'Drama', 'Horror', 'Science-Fiction', 'Thriller', 'Romance', 'Animation', 'Documentary', 'Crime']

function Featured({ movie }) {
  const { t } = useLang()
  const [mood, setMood] = useState(null)
  useEffect(() => { loadMood(movie.id).then(setMood) }, [movie.id])
  const m = moodScore(mood)
  return (
    <aside className="featured" aria-labelledby="feat-h">
      <Poster movie={movie} size="hero" eager />
      <div className="featured-card">
        <p className="eyebrow">{t.featured}</p>
        <h2 id="feat-h" className="featured-title">{movie.title} <span>{movie.release_year}</span></h2>
        <div className="card-meta"><Stars value={movie.average_rating} /><span>{t.ratings(movie.ratings_count || 0)}</span></div>
        <div className="crowd">
          <div className="crowd-head"><span>{t.crowdMood}</span><strong>{m ? `${m.pct}%` : '—'}</strong></div>
          <MoodMeter pct={m?.pct} label={m ? t.moodLabel(m.pct) : t.moodNone} size="thick" />
          <span className="muted small">{m ? t.moodBased(m.total) : t.moodNone}</span>
        </div>
        <Link to={`/movies/${movie.id}`} className="btn btn-pill">{t.openFilm}<ArrowRight /></Link>
      </div>
    </aside>
  )
}

export default function MoviesPage() {
  const { t } = useLang()
  const [movies, setMovies] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [genre, setGenre] = useState('')
  const [query, setQuery] = useState('')
  const [featured, setFeatured] = useState(null)

  useEffect(() => {
    setLoading(true); setError(null)
    fetchMovies(genre ? { genre } : {})
      .then((d) => {
        const list = d.data ?? d
        setMovies(list)
        if (!genre && list.length) setFeatured([...list].sort((a, b) => (b.average_rating ?? 0) - (a.average_rating ?? 0))[0])
      })
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false))
  }, [genre])

  const shown = movies.filter((m) => m.title.toLowerCase().includes(query.toLowerCase()))

  return (
    <>
      <section className="hero">
        <div className="container hero-inner">
          <div className="hero-copy">
            <p className="eyebrow marquee-dot">{t.kicker}</p>
            <h1>{t.heroTitle}</h1>
            <p className="lede">{t.heroSub}</p>
            <p className="hint"><Info />{t.demoHint}</p>
          </div>
          {featured ? <Featured movie={featured} /> : <div className="featured skeleton" />}
        </div>
      </section>

      <div className="container">
        <div className="wall-head">
          <h2 className="section-title">{t.catalogue}</h2>
          <span className="muted small" aria-live="polite">{t.count(shown.length)}</span>
        </div>
        <div className="toolbar">
          <label className="search">
            <Search />
            <span className="sr-only">{t.searchLabel}</span>
            <input type="search" value={query} onChange={(e) => setQuery(e.target.value)} placeholder={t.search} />
          </label>
          <div className="chips" role="group" aria-label={t.genre}>
            <button type="button" className="chip" aria-pressed={genre === ''} onClick={() => setGenre('')}>{t.allGenres}</button>
            {GENRES.map((g) => <button type="button" key={g} className="chip" aria-pressed={genre === g} onClick={() => setGenre(g)}>{g}</button>)}
          </div>
        </div>

        {error && <div className="alert alert-error" role="alert">{error}</div>}
        {loading ? (
          <div className="grid">{[...Array(8)].map((_, i) => <div key={i} className="skeleton poster-skel" />)}</div>
        ) : shown.length === 0 ? (
          <div className="empty">{t.noMovies}</div>
        ) : (
          <div className="grid">{shown.map((m, i) => <MovieCard key={m.id} movie={m} index={i} />)}</div>
        )}
      </div>
    </>
  )
}
