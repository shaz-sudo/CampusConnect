export default function SuggestedQuestions({ title, items, onAsk }) {
  return <div><p className="mb-2 text-xs font-medium text-slate-400">{title}</p>
    <div className="flex flex-wrap gap-2">{items.map(s => <button key={s} onClick={() => onAsk(s)} className="rounded-full border border-indigo-200 px-3 py-1.5 text-sm text-indigo-700 hover:bg-indigo-50 dark:border-indigo-900 dark:text-indigo-300 dark:hover:bg-indigo-950">{s}</button>)}</div></div>
}
