import { useEffect, useState } from 'react'
import { createReview, createRating, getUser } from '../api/movies.js'
import { useLang } from '../i18n.jsx'
import { StarIcon } from './Stars.jsx'

export default function ReviewForm({ movieId, onSuccess }) {
  const { t } = useLang()
  const [score, setScore] = useState(4)
  const [hover, setHover] = useState(0)
  const [content, setContent] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [success, setSuccess] = useState(false)
  const [user, setUser] = useState(getUser())

  useEffect(() => {
    const h = () => setUser(getUser())
    window.addEventListener('auth-change', h)
    return () => window.removeEventListener('auth-change', h)
  }, [])

  async function handleSubmit(e) {
    e.preventDefault()
    setError(null); setSuccess(false)
    if (!content.trim()) { setError(t.reviewEmpty); return }
    setLoading(true)
    try {
      try { await createRating({ movie_id: movieId, score: Number(score) }) } catch { /* already rated: keep going */ }
      const { data } = await createReview({ movie_id: movieId, content: content.trim() })
      setSuccess(true); setContent('')
      onSuccess?.(data)
    } catch (err) { setError(err.message) } finally { setLoading(false) }
  }

  if (!user) return <div className="panel"><h2 className="eyebrow">{t.leaveReview}</h2><p className="muted">{t.loginToReview}</p></div>

  return (
    <form className="panel" onSubmit={handleSubmit}>
      <h2 className="eyebrow">{t.reviewAs} <span className="accent">{user.username}</span></h2>
      {error && <div className="alert alert-error" role="alert">{error}</div>}
      {success && <div className="alert alert-success" role="status">{t.reviewOk}</div>}
      <span className="label" id="rating-l">{t.yourRating}</span>
      <div className="star-input" role="group" aria-labelledby="rating-l" onMouseLeave={() => setHover(0)}>
        {[1, 2, 3, 4, 5].map((s) => (
          <button key={s} type="button" className={s <= (hover || score) ? 'on' : ''} onMouseEnter={() => setHover(s)} onClick={() => setScore(s)} aria-label={`${s}/5`} aria-pressed={s === score}><StarIcon on={s <= (hover || score)} size={26} /></button>
        ))}
      </div>
      <label className="label" htmlFor="content">{t.yourReview}</label>
      <textarea id="content" rows={4} value={content} onChange={(e) => setContent(e.target.value)} placeholder={t.reviewPh} maxLength={2000} />
      <div className="form-foot">
        <small className="muted">{content.length} / 2000 {t.chars}</small>
        <button type="submit" className="btn btn-primary" disabled={loading}>{loading ? t.sending : t.send}</button>
      </div>
    </form>
  )
}
