"""FAQ queries plus CSV import/export. All SQL is parameterised."""
import csv, io
import config

def get_faq(c, fid, lang):
    r = c.execute("""SELECT f.id, cat.name AS category,
        COALESCE(CASE ? WHEN 'hi' THEN cat.name_hi WHEN 'kn' THEN cat.name_kn END, cat.name) AS category_label, t.title, t.answer FROM faqs f
        JOIN categories cat ON cat.id=f.category_id JOIN faq_translations t ON t.faq_id=f.id AND t.lang=?
        WHERE f.id=? AND f.active=1""", (lang, lang, fid)).fetchone()
    return dict(r) if r else None

def list_faqs(c, lang, category="", q=""):
    ids = [r[0] for r in c.execute("SELECT id FROM faqs WHERE active=1 ORDER BY id")]
    out = [f for f in (get_faq(c, i, lang) for i in ids) if f]
    if category: out = [f for f in out if f["category"] == category]
    q = q.strip().lower()
    if q: out = [f for f in out if q in (f["title"] + f["answer"]).lower()]
    return out

def categories(c, lang):
    col = {"hi": "name_hi", "kn": "name_kn"}.get(lang, "name")  # whitelisted column name
    return [dict(id=r["id"], name=r["name"], label=r["lbl"] or r["name"]) for r in c.execute(f"SELECT id, name, {col} AS lbl FROM categories ORDER BY id")]

def _ranked(c, sql, lang, with_count=False):
    out = []
    for r in c.execute(sql).fetchall():
        f = get_faq(c, r[0], lang)
        if f: out.append(dict(f, asked=r[1]) if with_count else f)
    return out

def popular(c, lang):
    return _ranked(c, "SELECT faq_id, COUNT(*) n FROM messages WHERE role='bot' AND faq_id IS NOT NULL GROUP BY faq_id ORDER BY n DESC, faq_id LIMIT 5", lang, True)

def recent(c, lang):
    return _ranked(c, "SELECT id FROM faqs WHERE active=1 ORDER BY created_at DESC, id DESC LIMIT 5", lang)

def export_csv(c):
    out = io.StringIO(); w = csv.writer(out); w.writerow(config.CSV_COLS)
    for r in c.execute("""SELECT f.id, cat.name, t.lang, t.title, t.answer, t.keywords FROM faqs f
        JOIN categories cat ON cat.id=f.category_id JOIN faq_translations t ON t.faq_id=f.id WHERE f.active=1 ORDER BY f.id, t.lang"""):
        alts = "|".join(a[0] for a in c.execute("SELECT text FROM alt_questions WHERE faq_id=? AND lang=? ORDER BY id", (r[0], r[2])))
        w.writerow([r[0], r[1], r[2], r[3], r[4], alts, r[5]])
    return out.getvalue()

def parse_csv(raw):
    """Return (rows, None) or (None, problem_message). Validates everything before any write."""
    try: rows = list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))))
    except Exception: return None, "could not read the file as UTF-8 CSV"
    if not rows or not {"faq_key", "category", "lang", "title", "answer"} <= set(rows[0]): return None, "CSV must have columns: " + ", ".join(config.CSV_COLS)
    if len(rows) > config.MAX_CSV_ROWS: return None, f"too many rows (max {config.MAX_CSV_ROWS})"
    rows = [{k: (v or "").strip() for k, v in r.items() if k} for r in rows]
    for i, r in enumerate(rows, 2):
        if r["lang"] not in config.LANGS or not all(r.get(k) for k in ("faq_key", "category", "title", "answer")): return None, f"row {i}: missing field or unsupported language"
    return rows, None

def import_rows(c, rows):
    """A numeric faq_key matching an existing FAQ id updates it; any other key creates a new FAQ."""
    created = updated = 0; keymap = {}
    for r in rows:
        key = r["faq_key"]
        if key not in keymap:
            ex = c.execute("SELECT id FROM faqs WHERE id=?", (int(key),)).fetchone() if key.isdigit() else None
            if ex: keymap[key] = ex[0]; updated += 1
            else:
                cat = c.execute("SELECT id FROM categories WHERE name=?", (r["category"],)).fetchone()
                cid = cat[0] if cat else c.execute("INSERT INTO categories(name) VALUES(?)", (r["category"],)).lastrowid
                keymap[key] = c.execute("INSERT INTO faqs(category_id) VALUES(?)", (cid,)).lastrowid; created += 1
        fid = keymap[key]
        c.execute("INSERT OR REPLACE INTO faq_translations VALUES(?,?,?,?,?)", (fid, r["lang"], r["title"], r["answer"], r.get("keywords", "")))
        c.execute("DELETE FROM alt_questions WHERE faq_id=? AND lang=?", (fid, r["lang"]))
        for a in filter(None, (x.strip() for x in r.get("alternatives", "").split("|"))):
            c.execute("INSERT INTO alt_questions(faq_id,lang,text) VALUES(?,?,?)", (fid, r["lang"], a))
        c.execute("UPDATE faqs SET updated_at=CURRENT_TIMESTAMP WHERE id=?", (fid,))
    return created, updated
