import { useState } from 'react'
import { LANGS } from '../context/i18n'
// Browser speech APIs only: text-to-speech (speak) and voice input (listen). No paid services.
export function useSpeech(lang, T, notify, onResult) {
  const [listening, setListening] = useState(false)
  const code = LANGS.find(l => l.code === lang).speech
  const speak = text => {
    if (!window.speechSynthesis?.getVoices().some(v => v.lang.toLowerCase().startsWith(lang))) return notify(T.noVoice)
    const u = new SpeechSynthesisUtterance(text); u.lang = code; speechSynthesis.cancel(); speechSynthesis.speak(u)
  }
  const listen = () => {
    const SR = window.SpeechRecognition || window.webkitSpeechRecognition; if (!SR) return notify(T.voiceNo)
    const r = new SR(); r.lang = code; r.onstart = () => setListening(true); r.onend = () => setListening(false)
    r.onerror = () => { setListening(false); notify(T.voiceNo) }; r.onresult = e => onResult(e.results[0][0].transcript); r.start()
  }
  return { listening, speak, listen }
}
