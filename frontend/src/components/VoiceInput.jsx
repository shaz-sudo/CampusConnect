import { Mic } from 'lucide-react'
export default function VoiceInput({ listening, onStart }) {
  return <button type="button" onClick={onStart} aria-label="Voice input" className={`rounded-xl border p-2.5 ${listening ? 'animate-pulse border-red-400 text-red-500' : 'border-slate-200 text-slate-500 dark:border-slate-700'}`}><Mic size={18} /></button>
}
