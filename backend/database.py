import os, sqlite3
from seed_data import CATEGORIES, CAT_I18N, FAQS, DEMO

def path(): return os.environ.get("CC_DB", os.path.join(os.path.dirname(__file__), "campusconnect.db"))

def conn():
    c = sqlite3.connect(path()); c.row_factory = sqlite3.Row
    c.execute("PRAGMA foreign_keys=ON"); return c

SCHEMA = """
CREATE TABLE IF NOT EXISTS categories(id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL, name_hi TEXT, name_kn TEXT);
CREATE TABLE IF NOT EXISTS faqs(id INTEGER PRIMARY KEY, category_id INTEGER NOT NULL REFERENCES categories(id),
  active INTEGER NOT NULL DEFAULT 1, created_at TEXT DEFAULT CURRENT_TIMESTAMP, updated_at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS faq_translations(faq_id INTEGER NOT NULL REFERENCES faqs(id) ON DELETE CASCADE,
  lang TEXT NOT NULL, title TEXT NOT NULL, answer TEXT NOT NULL, keywords TEXT DEFAULT '', PRIMARY KEY(faq_id, lang));
CREATE TABLE IF NOT EXISTS alt_questions(id INTEGER PRIMARY KEY, faq_id INTEGER NOT NULL REFERENCES faqs(id) ON DELETE CASCADE,
  lang TEXT NOT NULL, text TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS conversations(id INTEGER PRIMARY KEY, lang TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS messages(id INTEGER PRIMARY KEY, conversation_id INTEGER NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
  role TEXT NOT NULL, text TEXT NOT NULL, faq_id INTEGER, score REAL, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS feedback(id INTEGER PRIMARY KEY, message_id INTEGER NOT NULL REFERENCES messages(id) ON DELETE CASCADE,
  helpful INTEGER NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS unanswered(id INTEGER PRIMARY KEY, lang TEXT, question TEXT, best_faq_id INTEGER, score REAL,
  created_at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE INDEX IF NOT EXISTS ix_alt ON alt_questions(faq_id, lang);
CREATE INDEX IF NOT EXISTS ix_msg ON messages(conversation_id);
"""

def migrate(c):
    """Add translated category-name columns to older databases and (re)fill them. Idempotent."""
    cols = {r[1] for r in c.execute("PRAGMA table_info(categories)")}
    for col in ("name_hi", "name_kn"):
        if col not in cols: c.execute(f"ALTER TABLE categories ADD COLUMN {col} TEXT")
    for n, (hi, kn) in CAT_I18N.items(): c.execute("UPDATE categories SET name_hi=?, name_kn=? WHERE name=?", (hi, kn, n))

def init():
    with conn() as c:
        c.executescript(SCHEMA)
        if c.execute("SELECT COUNT(*) FROM faqs").fetchone()[0]: return migrate(c)
        for n in CATEGORIES: c.execute("INSERT OR IGNORE INTO categories(name) VALUES(?)", (n,))
        for f in FAQS:
            cid = c.execute("SELECT id FROM categories WHERE name=?", (f["cat"],)).fetchone()[0]
            fid = c.execute("INSERT INTO faqs(category_id) VALUES(?)", (cid,)).lastrowid
            for lang in ("en", "hi", "kn"):
                t = f[lang]
                c.execute("INSERT INTO faq_translations VALUES(?,?,?,?,?)", (fid, lang, t["title"], t["answer"] + DEMO[lang], t["kw"]))
                for a in t["alts"]: c.execute("INSERT INTO alt_questions(faq_id,lang,text) VALUES(?,?,?)", (fid, lang, a))
        migrate(c)
