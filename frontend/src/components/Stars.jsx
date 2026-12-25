export function StarIcon({ on, size = 14 }) {
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" aria-hidden="true" className={on ? 'star on' : 'star'}>
      <path d="M12 2.8l2.8 5.8 6.3.9-4.6 4.4 1.1 6.3L12 17.2l-5.6 3 1.1-6.3L2.9 9.5l6.3-.9z" fill={on ? 'currentColor' : 'none'} stroke="currentColor" strokeWidth="1.6" strokeLinejoin="round" />
    </svg>
  )
}

export default function Stars({ value, size = 'sm' }) {
  const r = Math.round(value || 0)
  const px = size === 'lg' ? 20 : 14
  return (
    <span className={`stars stars-${size}`} role="img" aria-label={`${value ?? 0} / 5`}>
      {[1, 2, 3, 4, 5].map((i) => <StarIcon key={i} on={i <= r} size={px} />)}
    </span>
  )
}
