import { Plus, Trash2 } from 'lucide-react'
export default function ChatSidebar({ T, hist, cid, drawer, onNew, onOpen, onDelete }) {
  return <aside className={`card w-64 shrink-0 flex-col p-3 md:static md:flex ${drawer ? 'absolute bottom-3 left-3 top-3 z-30 flex shadow-xl' : 'hidden'}`}>
    <button className="btn mb-3 justify-center" onClick={onNew}><Plus size={15} />{T.newChat}</button>
    <p className="mb-2 text-xs font-semibold uppercase tracking-wide text-slate-400">{T.history}</p>
    <div className="flex-1 space-y-1 overflow-y-auto">
      {!hist.length && <p className="text-sm text-slate-400">{T.noHistory}</p>}
      {hist.map(h => <div key={h.id} className={`group flex items-center justify-between rounded-lg px-2 py-1.5 text-sm hover:bg-slate-100 dark:hover:bg-slate-800 ${h.id === cid ? 'bg-indigo-50 dark:bg-indigo-950' : ''}`}>
        <button className="flex-1 truncate text-left" onClick={() => onOpen(h.id)}>#{h.id} · {new Date(h.created_at + 'Z').toLocaleDateString()}</button>
        <button aria-label="Delete" className="opacity-0 group-hover:opacity-100" onClick={() => onDelete(h.id)}><Trash2 size={14} /></button></div>)}</div></aside>
}
