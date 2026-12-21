import { Languages } from 'lucide-react'
import { useApp } from '../context/AppContext'
import { LANGS } from '../context/i18n'
export default function LanguageSelector() {
  const { lang, setLang } = useApp()
  return <label className="flex items-center gap-1.5 rounded-lg border border-slate-200 px-2 py-1 text-sm dark:border-slate-700">
    <Languages size={15} className="text-indigo-500" />
    <select aria-label="Language" value={lang} onChange={e => setLang(e.target.value)} className="bg-transparent outline-none">
      {LANGS.map(l => <option key={l.code} value={l.code} className="text-slate-900">{l.name}</option>)}
    </select></label>
}
