import { Volume2 } from 'lucide-react'
import FeedbackButtons from './FeedbackButtons'
import RelatedFAQs from './RelatedFAQs'
export const fmtTime = d => new Date(d).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
export default function ChatMessage({ m, T, plain, onSpeak, onRate, onAsk }) {
  const me = m.role === 'user'
  return <div className={`flex ${me ? 'justify-end' : 'justify-start'}`}><div className={`max-w-[85%] rounded-2xl px-4 py-2.5 text-sm leading-relaxed ${me ? 'rounded-br-sm bg-indigo-600 text-white' : 'rounded-bl-sm bg-slate-100 dark:bg-slate-800'}`}>
    <p>{m.text}</p>
    {!me && !plain && <>
      {m.faq?.title && <p className="mt-2 text-xs text-slate-500">{m.faq.category_label || m.faq.category} · {m.faq.title}</p>}
      <div className="mt-2 flex flex-wrap items-center gap-1"><button className="btn-ghost" onClick={() => onSpeak(m.text)}><Volume2 size={13} />{T.listen}</button>
        {m.mid && m.fb === undefined && <FeedbackButtons T={T} onRate={onRate} />}</div>
      <RelatedFAQs title={T.related} items={m.related} onAsk={onAsk} /></>}
    {m.time && <p className={`mt-1 text-[10px] ${me ? 'text-indigo-200' : 'text-slate-400'}`}>{fmtTime(m.time)}</p>}</div></div>
}
