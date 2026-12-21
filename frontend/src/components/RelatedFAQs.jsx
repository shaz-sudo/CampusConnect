export default function RelatedFAQs({ title, items, onAsk }) {
  if (!items?.length) return null
  return <div className="mt-2"><p className="mb-1 text-xs font-medium text-slate-400">{title}</p>
    <div className="flex flex-col items-start gap-1">{items.map(r => <button key={r.id} onClick={() => onAsk(r.title)} className="text-left text-sm text-indigo-600 hover:underline dark:text-indigo-300">{r.title}</button>)}</div></div>
}
