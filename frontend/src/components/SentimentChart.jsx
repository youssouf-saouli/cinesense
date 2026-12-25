import { useLang } from '../i18n.jsx'
import MoodMeter, { moodScore } from './MoodMeter.jsx'

export default function SentimentChart({ sentiments }) {
  const { t } = useLang()
  const total = sentiments.positive + sentiments.neutral + sentiments.negative
  const pct = (v) => (total ? Math.round((v / total) * 100) : 0)
  const m = moodScore(sentiments)
  const rows = [
    { key: 'positive', label: t.positive, v: sentiments.positive },
    { key: 'neutral', label: t.neutral, v: sentiments.neutral },
    { key: 'negative', label: t.negative, v: sentiments.negative },
  ]
  return (
    <section className="panel mood-panel" aria-labelledby="mood-h">
      <h2 id="mood-h" className="eyebrow">{t.sentimentTitle}</h2>
      {total === 0 ? <p className="muted">{t.noSentiment}</p> : (
        <>
          <p className="mood-big"><span>{m.pct}</span><small>%</small></p>
          <MoodMeter pct={m.pct} label={t.moodLabel(m.pct)} size="thick" />
          <p className="muted small">{t.moodBased(total)}</p>
          <ul className="legend">
            {rows.map((r) => (
              <li key={r.key}>
                <span className={`chip-dot dot-${r.key}`} aria-hidden="true" />{r.label}
                <span className="legend-bar" aria-hidden="true"><span className={`dot-${r.key}`} style={{ width: `${pct(r.v)}%` }} /></span>
                <strong>{pct(r.v)}%</strong>
              </li>
            ))}
          </ul>
          <details className="method small"><summary>{t.methodT}</summary><p>{t.method}</p></details>
        </>
      )}
    </section>
  )
}
