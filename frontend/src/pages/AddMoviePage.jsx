import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { createMovie, getUser, login } from '../api/movies.js'
import { GENRES } from './MoviesPage.jsx'
import { useLang } from '../i18n.jsx'

/** Only the owner can add films: this form asks the server for a token with the admin role. */
function AdminLogin() {
  const { t } = useLang()
  const [key, setKey] = useState('')
  const [error, setError] = useState(null)

  async function submit(e) {
    e.preventDefault(); setError(null)
    try { await login('admin', key); setKey(''); window.dispatchEvent(new Event('auth-change')) } catch { setError(t.adminRefused) }
  }

  return (
    <div className="container narrow">
      <h1 className="page-title">{t.addMovie}</h1>
      <p className="muted lede-sm">{t.adminOnly}</p>
      <form className="panel" onSubmit={submit}>
        {error && <div className="alert alert-error" role="alert">{error}</div>}
        <label className="label" htmlFor="admin-key">{t.adminKey}</label>
        <input id="admin-key" type="password" autoComplete="off" value={key} onChange={(e) => setKey(e.target.value)} />
        <div className="form-foot"><button type="submit" className="btn btn-primary" disabled={!key}>{t.login}</button></div>
      </form>
    </div>
  )
}

export default function AddMoviePage() {
  const { t } = useLang()
  const [admin, setAdmin] = useState(Boolean(getUser()?.is_admin))
  useEffect(() => {
    const h = () => setAdmin(Boolean(getUser()?.is_admin))
    window.addEventListener('auth-change', h)
    return () => window.removeEventListener('auth-change', h)
  }, [])
  const navigate = useNavigate()
  const [form, setForm] = useState({ title: '', genre: '', release_year: '', description: '' })
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const maxYear = new Date().getFullYear()
  const set = (e) => setForm((p) => ({ ...p, [e.target.name]: e.target.value }))

  async function handleSubmit(e) {
    e.preventDefault(); setError(null)
    if (!form.title.trim() || !form.genre || !form.release_year) { setError(t.required); return }
    const year = Number(form.release_year)
    if (year < 1888 || year > maxYear) { setError(t.yearRange(maxYear)); return }
    setLoading(true)
    try {
      const r = await createMovie({ title: form.title.trim(), genre: form.genre, release_year: year, description: form.description.trim() })
      const id = r.data?.id ?? r.id
      navigate(id ? `/movies/${id}` : '/')
    } catch (err) { setError(err.message) } finally { setLoading(false) }
  }

  if (!admin) return <AdminLogin />

  return (
    <div className="container narrow">
      <p className="eyebrow page-eyebrow">CineSense</p>
      <h1 className="page-title">{t.addMovie}</h1>
      <p className="muted lede-sm">{t.addSub}</p>
      <form className="panel" onSubmit={handleSubmit}>
        {error && <div className="alert alert-error" role="alert">{error}</div>}
        <label className="label" htmlFor="title">{t.title} *</label>
        <input id="title" name="title" value={form.title} onChange={set} placeholder="Inception" />
        <div className="row">
          <div>
            <label className="label" htmlFor="genre">{t.genre} *</label>
            <select id="genre" name="genre" value={form.genre} onChange={set}>
              <option value="">{t.selectGenre}</option>
              {GENRES.map((g) => <option key={g} value={g}>{g}</option>)}
            </select>
          </div>
          <div>
            <label className="label" htmlFor="release_year">{t.year} *</label>
            <input id="release_year" name="release_year" type="number" min="1888" max={maxYear} value={form.release_year} onChange={set} placeholder="2010" />
          </div>
        </div>
        <label className="label" htmlFor="description">{t.description}</label>
        <textarea id="description" name="description" rows={4} value={form.description} onChange={set} placeholder={t.descPh} />
        <div className="form-foot">
          <button type="button" className="btn btn-ghost" onClick={() => navigate('/')}>{t.cancel}</button>
          <button type="submit" className="btn btn-primary" disabled={loading}>{loading ? t.creating : t.create}</button>
        </div>
      </form>
    </div>
  )
}
