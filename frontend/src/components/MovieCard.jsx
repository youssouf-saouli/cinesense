import { Link } from 'react-router-dom'
import Stars from './Stars.jsx'
import Poster from './Poster.jsx'
import MoodMeter, { useMood, moodScore } from './MoodMeter.jsx'
import { useLang } from '../i18n.jsx'

export default function MovieCard({ movie, index = 0 }) {
  const { t } = useLang()
  const [ref, mood] = useMood(movie.id)
  const m = moodScore(mood)
  return (
    <Link ref={ref} to={`/movies/${movie.id}`} className="movie-card" style={{ '--i': index }}>
      <Poster movie={movie} />
      <MoodMeter pct={m?.pct} label={m ? t.moodLabel(m.pct) : t.moodNone} />
      <div className="card-body">
        <h3>{movie.title}</h3>
        <div className="card-meta">
          <Stars value={movie.average_rating} />
          <span>{movie.average_rating != null ? Number(movie.average_rating).toFixed(1) : '–'}</span>
          <span className="sep" aria-hidden="true">·</span>
          <span>{m ? `${m.pct}%` : '—'}</span>
        </div>
      </div>
    </Link>
  )
}
