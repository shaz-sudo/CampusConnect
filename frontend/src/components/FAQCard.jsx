import { useState } from 'react'
import { ChevronDown, MessageCircle } from 'lucide-react'
export default function FAQCard({ faq, askLabel, onAsk }) {
  const [open, setOpen] = useState(false)
  return <div className="card overflow-hidden">
    <button className="flex w-full items-start justify-between gap-3 p-4 text-left" onClick={() => setOpen(!open)} aria-expanded={open}>
      <div><span className="mb-1 inline-block rounded-full bg-indigo-50 px-2 py-0.5 text-[11px] font-medium text-indigo-700 dark:bg-indigo-950 dark:text-indigo-300">{faq.category_label || faq.category}</span>
        <h3 className="font-medium">{faq.title}</h3></div>
      <ChevronDown size={18} className={`mt-1 shrink-0 transition ${open ? 'rotate-180' : ''}`} /></button>
    {open && <div className="border-t border-slate-100 p-4 text-sm leading-relaxed text-slate-600 dark:border-slate-800 dark:text-slate-300">
      <p>{faq.answer}</p>
      <button className="btn mt-3" onClick={() => onAsk(faq.title)}><MessageCircle size={14} />{askLabel}</button></div>}
  </div>
}
