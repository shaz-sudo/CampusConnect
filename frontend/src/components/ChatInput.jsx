import { Send } from 'lucide-react'
import VoiceInput from './VoiceInput'
export default function ChatInput({ value, onChange, onSend, busy, placeholder, sendLabel, listening, onVoice }) {
  return <form onSubmit={e => { e.preventDefault(); onSend(value) }} className="flex items-center gap-2 border-t border-slate-100 p-3 dark:border-slate-800">
    <VoiceInput listening={listening} onStart={onVoice} />
    <input value={value} onChange={e => onChange(e.target.value)} maxLength={500} placeholder={placeholder} className="min-w-0 flex-1 rounded-xl border border-slate-200 bg-transparent px-4 py-2.5 text-sm outline-none focus:border-indigo-500 dark:border-slate-700" />
    <button className="btn" disabled={busy || !value.trim()}><Send size={15} /><span className="hidden sm:inline">{sendLabel}</span></button></form>
}
