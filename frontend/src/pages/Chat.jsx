import { useCallback, useEffect, useRef, useState } from 'react'
import { useLocation, useNavigate } from 'react-router-dom'
import { Bot, Download, History, Plus, Trash2 } from 'lucide-react'
import { api } from '../services/api'
import { useApp } from '../context/AppContext'
import { useSpeech } from '../hooks/useSpeech'
import LanguageSelector from '../components/LanguageSelector'
import ChatMessage, { fmtTime } from '../components/ChatMessage'
import ChatInput from '../components/ChatInput'
import ChatSidebar from '../components/ChatSidebar'
import SuggestedQuestions from '../components/SuggestedQuestions'
import ConfirmDialog from '../components/ConfirmDialog'

export default function Chat() {
  const { lang, T, notify } = useApp(); const nav = useNavigate(); const { state } = useLocation()
  const [msgs, setMsgs] = useState([]); const [cid, setCid] = useState(null); const [input, setInput] = useState('')
  const [busy, setBusy] = useState(false); const [greet, setGreet] = useState({}); const [sugg, setSugg] = useState([])
  const [hist, setHist] = useState([]); const [drawer, setDrawer] = useState(false); const [askClear, setAskClear] = useState(false)
  const end = useRef(null); const started = useRef(false)
  const { listening, speak, listen } = useSpeech(lang, T, notify, setInput)

  const loadHist = useCallback(() => api.conversations().then(setHist).catch(() => {}), [])
  useEffect(() => { api.languages().then(l => setGreet(Object.fromEntries(l.map(x => [x.code, x.greeting])))).catch(() => notify(T.error)); loadHist() }, [])
  useEffect(() => { api.faqs(lang).then(f => setSugg(f.slice(0, 5).map(x => x.title))).catch(() => {}) }, [lang])
  useEffect(() => { end.current?.scrollIntoView({ behavior: 'smooth' }) }, [msgs, busy])

  const send = async text => {
    text = (text || '').trim(); if (!text || busy) return
    setInput(''); setMsgs(m => [...m, { role: 'user', text, time: new Date() }]); setBusy(true)
    try {
      const r = await api.chat({ message: text, language: lang, conversation_id: cid }); setCid(r.conversation_id)
      setMsgs(m => [...m, { role: 'bot', text: r.answer, time: new Date(), faq: r.faq, related: r.related, mid: r.message_id }]); loadHist()
    } catch { notify(T.error) } finally { setBusy(false) }
  }
  useEffect(() => { if (state?.q && !started.current) { started.current = true; send(state.q); nav('/chat', { replace: true, state: null }) } }, [])

  const reset = () => { setMsgs([]); setCid(null) }
  const clear = async () => { setAskClear(false); if (cid) await api.deleteConversation(cid).catch(() => {}); reset(); loadHist() }
  const openConv = async id => { const c = await api.conversation(id); setCid(id); setDrawer(false); setMsgs(c.messages.map(m => ({ role: m.role, text: m.text, time: m.created_at + 'Z', faq: m.faq_id && {}, mid: m.id }))) }
  const delConv = async id => { await api.deleteConversation(id); if (id === cid) reset(); loadHist() }
  const rate = async (i, helpful) => { try { await api.feedback({ message_id: msgs[i].mid, helpful }); setMsgs(m => m.map((x, j) => j === i ? { ...x, fb: helpful } : x)); notify(T.thanks) } catch { notify(T.error) } }
  const exportChat = () => {
    const t = [greet[lang], ...msgs.map(m => `[${fmtTime(m.time)}] ${m.role === 'user' ? 'You' : 'CampusConnect'}: ${m.text}`)].join('\n\n')
    Object.assign(document.createElement('a'), { href: URL.createObjectURL(new Blob([t], { type: 'text/plain;charset=utf-8' })), download: 'campusconnect-chat.txt' }).click()
  }

  return <div className="relative mx-auto flex h-[calc(100vh-3.5rem)] max-w-6xl gap-4 p-3 md:p-4">
    {drawer && <div data-testid="drawer-backdrop" className="fixed inset-0 z-20 bg-black/30 md:hidden" onClick={() => setDrawer(false)} />}
    <ChatSidebar T={T} hist={hist} cid={cid} drawer={drawer} onNew={() => { reset(); setDrawer(false) }} onOpen={openConv} onDelete={delConv} />
    <section className="card flex min-w-0 flex-1 flex-col">
      <div className="flex flex-wrap items-center justify-between gap-x-2 gap-y-2 border-b border-slate-100 p-3 dark:border-slate-800">
        <div className="flex items-center gap-2"><div className="rounded-full bg-indigo-600 p-2 text-white"><Bot size={18} /></div>
          <div><p className="text-sm font-semibold">CampusConnect Assistant</p><p className="flex items-center gap-1 text-xs text-emerald-600"><span className="h-1.5 w-1.5 rounded-full bg-emerald-500" />Online</p></div></div>
        <div className="flex items-center gap-1">
          <button aria-label="History" className="btn-ghost md:hidden" onClick={() => setDrawer(!drawer)}><History size={14} /></button>
          <button className="btn-ghost md:hidden" onClick={reset}><Plus size={14} /></button>
          <button className="btn-ghost" onClick={exportChat} disabled={!msgs.length}><Download size={14} /><span className="hidden sm:inline">{T.export}</span></button>
          <button className="btn-ghost" onClick={() => msgs.length && setAskClear(true)}><Trash2 size={14} /><span className="hidden sm:inline">{T.clear}</span></button><LanguageSelector /></div></div>
      <div className="flex-1 space-y-4 overflow-y-auto p-4">
        <ChatMessage m={{ role: 'bot', text: greet[lang] || '…' }} T={T} plain />
        {!msgs.length && <SuggestedQuestions title={T.suggested} items={sugg} onAsk={send} />}
        {msgs.map((m, i) => <ChatMessage key={i} m={m} T={T} onSpeak={speak} onRate={h => rate(i, h)} onAsk={send} />)}
        {busy && <div className="flex gap-1 pl-2" aria-label="typing">{[0, 1, 2].map(i => <span key={i} className="h-2 w-2 animate-bounce rounded-full bg-indigo-400" style={{ animationDelay: `${i * 0.15}s` }} />)}</div>}
        <div ref={end} /></div>
      <ChatInput value={input} onChange={setInput} onSend={send} busy={busy} placeholder={T.placeholder} sendLabel={T.send} listening={listening} onVoice={listen} />
      <p className="px-4 pb-2 text-center text-[11px] text-slate-400">{T.demoNote}</p>
    </section>
    <ConfirmDialog open={askClear} title={T.confirmClear} confirmLabel={T.clear} cancelLabel={T.cancel} onConfirm={clear} onCancel={() => setAskClear(false)} />
  </div>
}
