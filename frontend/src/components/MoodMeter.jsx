import { useEffect, useRef, useState } from 'react'
import { fetchMovieReviews } from '../api/movies.js'

const cache = new Map()
export function loadMood(id, force = false) {
  if (!force && cache.has(id)) return cache.get(id)
  const p = fetchMovieReviews(id).then((r) => r.sentiments || { positive: 0, neutral: 0, negative: 0 }).catch(() => null)
  cache.set(id, p)
  return p
}
export function moodScore(s) {
  if (!s) return null
  const total = s.positive + s.neutral + s.negative
  if (!total) return null
  return { pct: Math.round(((s.positive + s.neutral * 0.5) / total) * 100), total }
}

/** Lazily loads a movie's review sentiment once it scrolls into view. */
export function useMood(id) {
  const ref = useRef(null)
  const [mood, setMood] = useState(undefined)
  useEffect(() => {
    const el = ref.current
    if (!el) return
    const io = new IntersectionObserver(([e]) => {
      if (e.isIntersecting) { io.disconnect(); loadMood(id).then(setMood) }
    }, { rootMargin: '120px' })
    io.observe(el)
    return () => io.disconnect()
  }, [id])
  return [ref, mood]
}

/** Thin amber-to-red meter. The fill reflects the share of positive reviews. */
export default function MoodMeter({ pct, label, size = 'thin' }) {
  const ref = useRef(null)
  const [seen, setSeen] = useState(false)
  useEffect(() => {
    const el = ref.current
    if (!el) return
    const io = new IntersectionObserver(([e]) => { if (e.isIntersecting) { setSeen(true); io.disconnect() } })
    io.observe(el)
    return () => io.disconnect()
  }, [])
  return (
    <div ref={ref} className={`meter meter-${size}`} role="meter" aria-valuemin={0} aria-valuemax={100} aria-valuenow={pct ?? 0} aria-label={label}>
      <span className="meter-fill" style={{ '--p': seen && pct != null ? pct / 100 : 0 }} />
    </div>
  )
}
