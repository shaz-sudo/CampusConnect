const j = async (u, o) => {
  const r = await fetch('/api' + u, { headers: { 'Content-Type': 'application/json' }, ...o })
  if (!r.ok) throw new Error((await r.json().catch(() => ({}))).error || r.status)
  return r.status === 204 ? null : r.json()
}
const post = (u, b) => j(u, { method: 'POST', body: JSON.stringify(b) })
export const api = {
  languages: () => j('/languages'), categories: lang => j('/categories?lang=' + lang),
  faqs: (lang, q = '', category = '') => j(`/faqs?lang=${lang}&q=${encodeURIComponent(q)}&category=${encodeURIComponent(category)}`),
  popular: lang => j('/faqs/popular?lang=' + lang), recent: lang => j('/faqs/recent?lang=' + lang),
  chat: b => post('/chat', b), feedback: b => post('/feedback', b),
  conversations: () => j('/conversations'), conversation: id => j('/conversations/' + id),
  deleteConversation: id => j('/conversations/' + id, { method: 'DELETE' }),
}
