import { useState, useEffect, useCallback } from 'react'
import { useParams, Link } from 'react-router-dom'
import { fetchMovie, fetchMovieReviews } from '../api/movies.js'
import ReviewForm from '../components/ReviewForm.jsx'
import SentimentChart from '../components/SentimentChart.jsx'
import Stars from '../components/Stars.jsx'
import Poster from '../components/Poster.jsx'
import { loadMood } from '../components/MoodMeter.jsx'
import { ArrowLeft } from '../components/Icons.jsx'
import { useLang } from '../i18n.jsx'

export default function MovieDetailPage() {
  const { t, lang } = useLang()
  const { id } = useParams()
  const [movie, setMovie] = useState(null)
  const [reviews, setReviews] = useState([])
  const [sentiments, setSentiments] = useState({ positive: 0, neutral: 0, negative: 0 })
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  const load = useCallback(async (mine) => {
    setError(null)
    try {
      const [m, r] = await Promise.all([fetchMovie(id), fetchMovieReviews(id)])
      setMovie(m.data ?? m)
      const list = r.data ?? r
      const counts = { ...r.sentiments }
      // The answer can come from another copy of the server that has not seen this review yet.
      if (mine && !list.some((x) => x.content === mine.content)) {
        list.unshift({ ...mine, id: `mine-${mine.id}` })
        counts[mine.sentiment] = (counts[mine.sentiment] || 0) + 1
      }
      setReviews(list)
      if (r.sentiments) setSentiments(counts)
    } catch (e) { setError(e.message) } finally { setLoading(false) }
  }, [id])

  useEffect(() => { setLoading(true); load() }, [load])
  const reload = useCallback((mine) => { loadMood(Number(id), true); load(mine) }, [id, load])

  if (loading) return <div className="container"><div className="skeleton tall" /></div>
  if (error) return <div className="container"><div className="alert alert-error" role="alert">{error}</div></div>
  if (!movie) return null

  return (
    <div className="container detail">
      <Link to="/" className="back"><ArrowLeft />{t.back}</Link>
      <section className="detail-hero">
        <Poster movie={movie} size="lg" eager />
        <div className="detail-info">
          <p className="eyebrow">{movie.genre} · {movie.release_year}{movie.director ? ` · ${movie.director}` : ''}</p>
          <h1>{movie.title}</h1>
          <div className="card-meta lg">
            <Stars value={movie.average_rating} size="lg" />
            <span>{movie.average_rating != null ? Number(movie.average_rating).toFixed(1) : '–'} / 5 · {t.ratings(movie.ratings_count || 0)}</span>
          </div>
          <p className="synopsis">{(lang === 'fr' && movie.description_fr) || movie.description || t.noDescription}</p>
        </div>
      </section>

      <div className="detail-grid">
        <div>
          <h2 className="section-title">{t.reviews} <span className="muted">({reviews.length})</span></h2>
          {reviews.length === 0 ? <div className="empty">{t.noReviews}</div> : (
            <div className="reviews">
              {reviews.map((rv, i) => (
                <article key={rv.id} className={`review tone-${rv.sentiment || 'none'}`} style={{ '--i': i }}>
                  <blockquote>{rv.content}</blockquote>
                  <footer>
                    <span className="avatar" aria-hidden="true">{String(rv.user_id)}</span>
                    <span>{t.user} #{rv.user_id}</span>
                    <time className="muted small" dateTime={rv.created_at}>{new Date(rv.created_at).toLocaleDateString(t.locale)}</time>
                    {rv.sentiment && <span className={`badge badge-${rv.sentiment}`}><span className={`chip-dot dot-${rv.sentiment}`} aria-hidden="true" />{t[rv.sentiment]}</span>}
                  </footer>
                </article>
              ))}
            </div>
          )}
        </div>
        <aside className="side">
          <SentimentChart sentiments={sentiments} />
          <ReviewForm movieId={Number(id)} onSuccess={reload} />
        </aside>
      </div>
    </div>
  )
}
