import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { Download, Search, SearchX, Upload } from 'lucide-react'
import { api } from '../services/api'
import { useApp } from '../context/AppContext'
import FAQCard from '../components/FAQCard'
import LanguageSelector from '../components/LanguageSelector'
export default function Explorer() {
  const { lang, T, notify } = useApp(); const nav = useNavigate()
  const [faqs, setFaqs] = useState(null); const [cats, setCats] = useState([]); const [q, setQ] = useState(''); const [cat, setCat] = useState(''); const [tick, setTick] = useState(0); const [pop, setPop] = useState([]); const [rec, setRec] = useState([])
  useEffect(() => { api.categories(lang).then(setCats).catch(() => {}) }, [tick, lang])
  useEffect(() => { setFaqs(null); const t = setTimeout(() => api.faqs(lang, q, cat).then(setFaqs).catch(() => { setFaqs([]); notify(T.error) }), 250); return () => clearTimeout(t) }, [lang, q, cat, tick])
  useEffect(() => { api.popular(lang).then(setPop).catch(() => {}); api.recent(lang).then(setRec).catch(() => {}) }, [lang, tick])
  const ask = t => nav('/chat', { state: { q: t } })
  const importCsv = async e => {
    const f = e.target.files[0]; e.target.value = ''; if (!f) return
    const fd = new FormData(); fd.append('file', f)
    try { const r = await fetch('/api/faqs/import', { method: 'POST', body: fd }); const d = await r.json(); if (!r.ok) throw new Error(d.error); notify(`Imported: ${d.created} new, ${d.updated} updated`); setTick(t => t + 1) }
    catch (err) { notify(err.message) }
  }
  return <main className="mx-auto max-w-4xl p-4 md:p-6">
    <div className="mb-4 flex flex-wrap items-center justify-between gap-3"><h1 className="text-2xl font-semibold">{T.explorer}</h1><div className="flex items-center gap-2"><a className="btn-ghost" href="/api/faqs/export"><Download size={14} />CSV</a>
      <label className="btn-ghost cursor-pointer"><Upload size={14} />{T.importLabel}<input type="file" accept=".csv" hidden onChange={importCsv} /></label><LanguageSelector /></div></div>
    <div className="relative mb-3"><Search size={16} className="absolute left-3 top-3 text-slate-400" />
      <input value={q} onChange={e => setQ(e.target.value)} placeholder={T.search} className="card w-full py-2.5 pl-9 pr-3 text-sm outline-none focus:border-indigo-500" /></div>
    <div className="mb-5 flex flex-wrap gap-2">{[{ name: '', label: T.all }, ...cats.map(c => ({ name: c.name, label: c.label }))].map(c =>
      <button key={c.name} onClick={() => setCat(c.name)} className={`rounded-full px-3 py-1 text-xs ${cat === c.name ? 'bg-indigo-600 text-white' : 'border border-slate-200 dark:border-slate-700'}`}>{c.label}</button>)}</div>
    {!q && !cat && <div className="mb-6 grid gap-3 sm:grid-cols-2">
      <MiniList title={T.popular} items={pop} onAsk={ask} empty={T.popularEmpty} />
      <MiniList title={T.recent} items={rec.slice(0, 3)} onAsk={ask} empty={T.recentEmpty} /></div>}
    <div className="space-y-3">
      {faqs === null && [0, 1, 2].map(i => <div key={i} className="card h-16 animate-pulse" />)}
      {faqs?.map(f => <FAQCard key={f.id} faq={f} askLabel={T.ask} onAsk={t => nav('/chat', { state: { q: t } })} />)}
      {faqs?.length === 0 && <div className="card flex flex-col items-center gap-2 p-10 text-slate-400"><SearchX />{T.empty}</div>}</div>
    <p className="mt-6 text-xs text-slate-400">{T.demoNote}</p></main>
}

function MiniList({ title, items, onAsk, empty }) {
  return <div className="card p-4"><h2 className="mb-2 text-sm font-semibold text-indigo-700 dark:text-indigo-300">{title}</h2>
    {!items.length ? <p className="text-sm text-slate-400">{empty}</p> : <ul className="space-y-1.5">{items.map(f => <li key={f.id}>
      <button onClick={() => onAsk(f.title)} className="text-left text-sm hover:text-indigo-600 hover:underline">{f.title}</button></li>)}</ul>}</div>
}
