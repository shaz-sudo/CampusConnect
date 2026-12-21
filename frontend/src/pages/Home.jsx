import { useEffect, useState } from 'react'
import { Link, useLocation } from 'react-router-dom'
import { Brain, Languages, MessageSquareText, Mic, Search, Sparkles } from 'lucide-react'
import { api } from '../services/api'
import { useApp } from '../context/AppContext'
import { P } from '../context/pages_i18n'
import { LANGS } from '../context/i18n'
const ICONS = [Brain, Languages, Mic, Search]
export default function Home() {
  const { lang } = useApp(); const t = P[lang]; const [faqs, setFaqs] = useState([])
  useEffect(() => { api.faqs(lang).then(setFaqs).catch(() => setFaqs([])) }, [lang])
  const demo = faqs[1]; const { hash } = useLocation()
  useEffect(() => { if (hash) document.querySelector(hash)?.scrollIntoView() }, [hash])
  return <main>
    <section className="bg-gradient-to-b from-indigo-50 to-transparent px-4 py-20 text-center dark:from-indigo-950/40">
      <div className="mx-auto max-w-3xl"><span className="mb-4 inline-flex items-center gap-1 rounded-full bg-white px-3 py-1 text-xs text-indigo-700 shadow-sm dark:bg-slate-900 dark:text-indigo-300"><Sparkles size={12} />{t.badge}</span>
        <h1 className="text-4xl font-bold tracking-tight text-navy dark:text-white md:text-5xl">{t.h1}</h1>
        <p className="mt-4 text-lg text-slate-600 dark:text-slate-300">{t.sub}</p>
        <div className="mt-8 flex justify-center gap-3"><Link to="/chat" className="btn">{t.start}</Link>
          <Link to="/explorer" className="btn !bg-white !text-indigo-700 ring-1 ring-indigo-200 hover:!bg-indigo-50 dark:!bg-slate-900">{t.explore}</Link></div></div></section>
    <section id="features" className="mx-auto grid max-w-6xl gap-4 px-4 pb-12 sm:grid-cols-2 lg:grid-cols-4">
      {t.features.map(([h, d], i) => { const I = ICONS[i]; return <div key={h} className="card p-5"><I className="mb-3 text-indigo-600" /><h3 className="font-semibold">{h}</h3><p className="mt-1 text-sm text-slate-500 dark:text-slate-400">{d}</p></div> })}</section>
    <section className="mx-auto max-w-4xl px-4 pb-16"><h2 className="mb-4 text-center text-2xl font-semibold">{t.howTitle}</h2>
      <div className="grid gap-3 sm:grid-cols-4">{t.steps.map((s, i) =>
        <div key={s} className="card p-4 text-sm"><span className="mb-2 flex h-7 w-7 items-center justify-center rounded-full bg-indigo-600 text-xs text-white">{i + 1}</span>{s}</div>)}</div></section>
    <section id="languages" className="mx-auto max-w-4xl px-4 pb-16 text-center"><h2 className="mb-2 text-2xl font-semibold">{t.langTitle}</h2>
      <p className="mb-4 text-sm text-slate-500">{t.langNote}</p>
      <div className="flex flex-wrap justify-center gap-3">{LANGS.map(l => <span key={l.code} className="card px-5 py-2 text-lg font-medium">{l.name}</span>)}</div></section>
    <section id="nlp" className="mx-auto max-w-3xl px-4 pb-16"><h2 className="mb-4 text-center text-2xl font-semibold">{t.nlpTitle}</h2>
      <ol className="space-y-2">{t.nlpSteps.map((s, i) => <li key={s} className="card flex items-center gap-3 p-3 text-sm"><span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-indigo-600 text-xs text-white">{i + 1}</span>{s}</li>)}</ol></section>
    {demo && <section className="mx-auto grid max-w-4xl gap-4 px-4 pb-16 md:grid-cols-2">
      <div className="card space-y-2 p-4 text-sm"><p className="text-xs font-semibold uppercase text-slate-400">{t.chatPrev}</p>
        <p className="ml-auto w-fit max-w-[85%] rounded-2xl rounded-br-sm bg-indigo-600 px-3 py-2 text-white">{demo.title}</p>
        <p className="max-w-[90%] rounded-2xl rounded-bl-sm bg-slate-100 px-3 py-2 dark:bg-slate-800">{demo.answer}</p></div>
      <div className="card p-4"><p className="mb-2 text-xs font-semibold uppercase text-slate-400">{t.faqPrev}</p>
        <ul className="space-y-2 text-sm">{faqs.slice(0, 4).map(f => <li key={f.id}><span className="text-indigo-600">{f.category_label || f.category}</span> · {f.title}</li>)}</ul>
        <Link to="/explorer" className="mt-3 inline-block text-sm text-indigo-600 hover:underline">{t.browse}</Link></div></section>}
    <footer className="border-t border-slate-200 py-6 text-center text-xs text-slate-400 dark:border-slate-800"><MessageSquareText className="mx-auto mb-1" size={14} />{t.footer}</footer></main>
}
