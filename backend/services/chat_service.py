"""One chat turn: match the question, store the exchange, log unanswered questions."""
import config
from .faq_service import get_faq

def respond(c, engine, msg, lang, cid):
    res = engine.search(msg, lang)
    if not cid or not c.execute("SELECT 1 FROM conversations WHERE id=?", (cid,)).fetchone():
        cid = c.execute("INSERT INTO conversations(lang) VALUES(?)", (lang,)).lastrowid
    c.execute("INSERT INTO messages(conversation_id,role,text) VALUES(?,?,?)", (cid, "user", msg))
    top = res["matches"][0] if res["matches"] else None
    best = get_faq(c, top[0], lang) if top and res["matched"] else None
    answer = best["answer"] if best else config.FALLBACK[lang]
    mid = c.execute("INSERT INTO messages(conversation_id,role,text,faq_id,score) VALUES(?,?,?,?,?)",
                    (cid, "bot", answer, best["id"] if best else None, top[1] if top else None)).lastrowid
    if not best:
        c.execute("INSERT INTO unanswered(lang,question,best_faq_id,score) VALUES(?,?,?,?)", (lang, msg, top[0] if top else None, top[1] if top else None))
    rel = res["matches"][1:] if best else res["matches"]
    related = [dict(id=f["id"], title=f["title"]) for f in (get_faq(c, i, lang) for i, _ in rel) if f]
    faq = best and dict(id=best["id"], title=best["title"], category=best["category"], category_label=best["category_label"])
    return dict(conversation_id=cid, message_id=mid, answer=answer, language=lang, matched=bool(best), faq=faq,
                score=round(top[1], 3) if top else 0.0, related=related)
