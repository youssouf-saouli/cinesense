import { useState, useEffect } from 'react'
import { Link, NavLink, useLocation } from 'react-router-dom'
import { login, logout, getUser } from '../api/movies.js'
import { useLang, useTheme } from '../i18n.jsx'
import { Logo } from './Logo.jsx'
import { Sun, Moon, Plus } from './Icons.jsx'

export default function Navbar() {
  const { t, lang, setLang } = useLang()
  const [theme, toggleTheme] = useTheme()
  const location = useLocation()
  const [user, setUser] = useState(getUser())
  const [username, setUsername] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  useEffect(() => { setUser(getUser()) }, [location])
  useEffect(() => {
    const h = () => setUser(getUser())
    window.addEventListener('auth-change', h)
    return () => window.removeEventListener('auth-change', h)
  }, [])

  async function handleLogin(e) {
    e.preventDefault()
    if (!username.trim()) return
    setError(null); setLoading(true)
    try {
      const data = await login(username.trim())
      setUser(data.user); setUsername('')
      window.dispatchEvent(new Event('auth-change'))
    } catch (err) { setError(err.message) } finally { setLoading(false) }
  }

  function handleLogout() { logout(); setUser(null); window.dispatchEvent(new Event('auth-change')) }

  return (
    <header className="nav">
      <a href="#main" className="skip">{t.skip}</a>
      <div className="nav-inner">
        <Link to="/" className="brand" aria-label="CineSense"><Logo /></Link>
        <nav className="nav-links" aria-label={t.mainNav}>
          <NavLink to="/" end>{t.movies}</NavLink>
          {user?.is_admin && <NavLink to="/movies/add"><Plus />{t.addMovie}</NavLink>}
        </nav>
        <div className="nav-right">
          <div className="seg-toggle" role="group" aria-label={t.language}>
            {['en', 'fr'].map((l) => (
              <button key={l} type="button" aria-pressed={lang === l} onClick={() => setLang(l)}>{l.toUpperCase()}</button>
            ))}
          </div>
          <button type="button" className="icon-btn" onClick={toggleTheme} aria-label={t.theme} title={t.theme}>
            {theme === 'dark' ? <Sun /> : <Moon />}
          </button>
          {user ? (
            <div className="user-pill">
              <span className="avatar" aria-hidden="true">{user.username.charAt(0).toUpperCase()}</span>
              <span className="user-name">{user.username}</span>
              <button className="btn btn-ghost btn-sm" onClick={handleLogout}>{t.logout}</button>
            </div>
          ) : (
            <form className="login-form" onSubmit={handleLogin}>
              <input value={username} onChange={(e) => setUsername(e.target.value)} placeholder={t.usernamePh} disabled={loading} aria-label={t.usernamePh} />
              <button type="submit" className="btn btn-primary btn-sm" disabled={loading || !username.trim()}>{loading ? '…' : t.login}</button>
              {error && <span className="login-error" role="alert">{error}</span>}
            </form>
          )}
        </div>
      </div>
    </header>
  )
}
