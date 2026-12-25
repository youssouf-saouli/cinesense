import { useState } from 'react'

// Real poster hotlinked from TMDB's image CDN (nothing stored in the repo).
// The generated typographic poster below is the placeholder while loading and the fallback on error / no poster.
const TMDB = 'https://image.tmdb.org/t/p/'
const WIDTHS = [185, 342, 500, 780]
const SIZES = {
  md: '(max-width: 560px) 46vw, (max-width: 960px) 30vw, 220px',
  hero: '(max-width: 560px) 40vw, 300px',
  lg: '(max-width: 560px) 180px, 300px',
}
const GENRE_ART = {
  Action: { a: '#7A1E16', b: '#1A0B08', motif: 'diag' },
  Comedy: { a: '#B8832A', b: '#3A2208', motif: 'sun' },
  Drama: { a: '#4A2A3A', b: '#120A0F', motif: 'circle' },
  Horror: { a: '#3A0E10', b: '#050304', motif: 'drip' },
  'Science-Fiction': { a: '#16405A', b: '#050C14', motif: 'orbit' },
  Thriller: { a: '#2A2E33', b: '#08090A', motif: 'bars' },
  Romance: { a: '#8A2F3E', b: '#24090F', motif: 'circle' },
  Animation: { a: '#1E6A5A', b: '#07211C', motif: 'sun' },
  Documentary: { a: '#5A5432', b: '#15140A', motif: 'bars' },
  Crime: { a: '#5B1A1F', b: '#0B0506', motif: 'diag' },
}

function Motif({ kind }) {
  const s = { stroke: 'rgba(244,238,228,.22)', fill: 'none', strokeWidth: 1.2 }
  switch (kind) {
    case 'sun': return <g {...s}>{[...Array(9)].map((_, i) => <circle key={i} cx="100" cy="120" r={14 + i * 12} />)}</g>
    case 'orbit': return <g {...s}><ellipse cx="100" cy="115" rx="80" ry="22" transform="rotate(-18 100 115)" /><ellipse cx="100" cy="115" rx="60" ry="60" /><circle cx="100" cy="115" r="18" fill="rgba(242,179,61,.55)" stroke="none" /></g>
    case 'bars': return <g fill="rgba(244,238,228,.08)">{[...Array(8)].map((_, i) => <rect key={i} x={i * 26} y="0" width="12" height="300" />)}</g>
    case 'drip': return <g fill="rgba(229,84,92,.35)"><path d="M0 0h200v40c-10 0-10 60-20 60s-10-50-20-50-10 90-22 90-10-70-20-70-12 40-22 40-8-60-20-60-12 30-24 30-10-50-22-50S10 80 0 80z" /></g>
    case 'diag': return <g {...s}>{[...Array(14)].map((_, i) => <path key={i} d={`M${-100 + i * 26} 300 L${100 + i * 26} 0`} />)}</g>
    default: return <g><circle cx="100" cy="118" r="62" fill="rgba(242,179,61,.28)" /><circle cx="100" cy="118" r="62" stroke="rgba(244,238,228,.3)" fill="none" /></g>
  }
}

export default function Poster({ movie, size = 'md', eager = false }) {
  const [state, setState] = useState('loading') // loading | ok | error
  const path = movie.poster_path
  const art = GENRE_ART[movie.genre] ?? { a: '#3A332B', b: '#0E0D0B', motif: 'circle' }
  // deterministic per-title variation so two films of one genre never look identical
  const seed = [...movie.title].reduce((h, c) => (h * 31 + c.charCodeAt(0)) >>> 0, 7)
  const hue = (seed % 50) - 25
  const dx = (seed % 7) * 9 - 27, dy = ((seed >> 3) % 7) * 12 - 36, sc = 0.85 + ((seed >> 5) % 5) * 0.12
  const angle = 150 + ((seed >> 7) % 5) * 12
  return (
    <div className={`poster poster-${size}${path && state === 'ok' ? ' has-img' : ''}`} style={{ '--pa': art.a, '--pb': art.b, '--ang': `${angle}deg`, '--hue': `${hue}deg` }} aria-hidden="true">
      <svg className="poster-art" viewBox="0 0 200 300" preserveAspectRatio="xMidYMid slice"><g transform={`translate(${dx} ${dy}) translate(100 120) scale(${sc}) translate(-100 -120)`}><Motif kind={art.motif} /></g></svg>
      <div className="poster-type">
        <span className="poster-genre">{movie.genre}</span>
        <span className="poster-title">{movie.title}</span>
        <span className="poster-year">{movie.release_year}</span>
      </div>
      <span className="grain" />
      {path && state !== 'error' && (
        <img
          className="poster-img"
          src={`${TMDB}w342${path}`}
          srcSet={WIDTHS.map((w) => `${TMDB}w${w}${path} ${w}w`).join(', ')}
          sizes={SIZES[size] ?? SIZES.md}
          width="500" height="750"
          alt=""
          loading={eager ? 'eager' : 'lazy'}
          {...(eager ? { fetchpriority: 'high' } : {})}
          decoding="async"
          referrerPolicy="no-referrer"
          onLoad={() => setState('ok')}
          onError={() => setState('error')}
        />
      )}
    </div>
  )
}
