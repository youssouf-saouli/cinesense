import { createContext, useContext, useEffect, useMemo, useState } from 'react'
import en from './i18n/en.json'
import fr from './i18n/fr.json'

const raw = { en, fr }
const fill = (s, vars) => s.replace(/\{(\w+)\}/g, (_, k) => vars[k])

function build(d) {
  return {
    ...d,
    count: (n) => fill(n === 1 ? d.count_one : d.count_other, { n }),
    ratings: (n) => fill(n === 1 ? d.ratings_one : d.ratings_other, { n }),
    yearRange: (y) => fill(d.yearRange, { y }),
    moodBased: (n) => fill(d.moodBased, { n }),
    moodLabel: (p) => fill(d.moodLabel, { p }),
  }
}

const LangContext = createContext(null)

export function LangProvider({ children }) {
  const asked = new URLSearchParams(window.location.search).get('lang')
  const initial = (['en', 'fr'].includes(asked) && asked) || localStorage.getItem('lang') || (navigator.language?.toLowerCase().startsWith('fr') ? 'fr' : 'en')
  const [lang, setLang] = useState(initial)
  useEffect(() => { localStorage.setItem('lang', lang); document.documentElement.lang = lang }, [lang])
  const t = useMemo(() => build(raw[lang]), [lang])
  return <LangContext.Provider value={{ lang, setLang, t }}>{children}</LangContext.Provider>
}

export const useLang = () => useContext(LangContext)

export function useTheme() {
  const [theme, setTheme] = useState(() => localStorage.getItem('theme') || 'dark')
  useEffect(() => { document.documentElement.dataset.theme = theme; localStorage.setItem('theme', theme) }, [theme])
  return [theme, () => setTheme((t) => (t === 'dark' ? 'light' : 'dark'))]
}
