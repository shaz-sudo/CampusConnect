import { createContext, useCallback, useContext, useEffect, useState } from 'react'
import { L } from './i18n'
const TITLES = { en: 'CampusConnect – Intelligent FAQ & Student Assistance', hi: 'CampusConnect – बुद्धिमान FAQ और छात्र सहायता', kn: 'CampusConnect – ಬುದ್ಧಿವಂತ FAQ ಮತ್ತು ವಿದ್ಯಾರ್ಥಿ ಸಹಾಯ' }
const Ctx = createContext()
export const useApp = () => useContext(Ctx)
export function AppProvider({ children }) {
  const [lang, setLang] = useState(() => localStorage.getItem('cc_lang') || 'en')
  const [dark, setDark] = useState(() => localStorage.getItem('cc_theme') === 'dark')
  const [toast, setToast] = useState(null)
  useEffect(() => { localStorage.setItem('cc_lang', lang); document.documentElement.lang = lang; document.title = TITLES[lang] }, [lang])
  useEffect(() => { document.documentElement.classList.toggle('dark', dark); localStorage.setItem('cc_theme', dark ? 'dark' : 'light') }, [dark])
  const notify = useCallback(m => { setToast(m); setTimeout(() => setToast(null), 2800) }, [])
  return <Ctx.Provider value={{ lang, setLang, dark, setDark, notify, T: L[lang] }}>
    {children}
    {toast && <div role="status" className="fixed bottom-5 right-5 z-50 max-w-sm rounded-xl bg-navy px-4 py-3 text-sm text-white shadow-lg">{toast}</div>}
  </Ctx.Provider>
}
