import { useApp } from '../context/AppContext'
import { P } from '../context/pages_i18n'
export default function About() {
  const { lang } = useApp(); const t = P[lang]
  return <main className="mx-auto max-w-3xl p-4 md:p-6"><h1 className="mb-1 text-2xl font-semibold">{t.aboutTitle}</h1>
    <p className="mb-5 text-sm text-slate-500">{t.flow}</p>
    <div className="space-y-3">{t.about.map(([h, d]) => <div key={h} className="card p-4"><h2 className="font-semibold text-indigo-700 dark:text-indigo-300">{h}</h2><p className="mt-1 text-sm text-slate-600 dark:text-slate-300">{d}</p></div>)}</div></main>
}
