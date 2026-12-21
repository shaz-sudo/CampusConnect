"""Language-aware TF-IDF + cosine-similarity FAQ matcher (English, Hindi, Kannada)."""
import os, unicodedata
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from nltk.tokenize import TreebankWordTokenizer

THRESHOLD = float(os.environ.get("SIMILARITY_THRESHOLD", "0.25"))
# Guard against off-topic questions that merely share a word with an FAQ: at least this share of the
# query's content words must exist in that language's FAQ vocabulary, unless the score is very strong.
MIN_COVERAGE = float(os.environ.get("MIN_WORD_COVERAGE", "0.5"))
STRONG_SCORE = float(os.environ.get("STRONG_SCORE", "0.75"))
# The words of the question must also appear in the best-matching FAQ's own phrasings (title, alternatives, keywords).
MIN_FAQ_COVERAGE = float(os.environ.get("MIN_FAQ_COVERAGE", "0.3"))

# Negations/meaning-changing words are never removed.
KEEP = {"not", "no", "nor", "cannot", "without", "never", "नहीं", "बिना", "ಇಲ್ಲ", "ಬಿಟ್ಟು"}
STOP = {
 "en": set("a an the is are was were be do does did i me my we you your can could should would will shall to of in on at "
           "for from with and or how what when where which who that this it its there any about please tell".split()),
 "hi": set("का की के है हैं था थे में से को पर और या एक यह वह क्या कैसे मैं मेरा मुझे हम आप कृपया लिए तो भी ही सकता सकते बताइए बताएँ बताओ जानना चाहता चाहती".split()),
 "kn": set("ಮತ್ತು ಈ ಆ ಒಂದು ಏನು ಹೇಗೆ ನಾನು ನನ್ನ ನಮ್ಮ ನೀವು ದಯವಿಟ್ಟು ಇದು ಅದು ಇದೆ ನನಗೆ ಗೆ ತಿಳಿಸಿ".split()),
}

try:  # English lemmatization; falls back to Porter stemming if WordNet data is unavailable
    import nltk
    from nltk.stem import WordNetLemmatizer
    try: WordNetLemmatizer().lemmatize("tests")
    except LookupError: nltk.download("wordnet", quiet=True)
    _wn = WordNetLemmatizer(); _wn.lemmatize("tests")
    lemma = lambda w: _wn.lemmatize(_wn.lemmatize(w, "n"), "v")
except Exception:
    from nltk.stem import PorterStemmer
    lemma = PorterStemmer().stem

def normalize(text):
    """Unicode NFC, lowercase, strip punctuation/symbols and zero-width joiners, collapse whitespace."""
    if not isinstance(text, str): return ""
    t = unicodedata.normalize("NFC", text).lower().replace("\u200c", "").replace("\u200d", "")
    t = "".join(" " if unicodedata.category(ch)[0] in "PS" else ch for ch in t)
    return " ".join(t.split())

def preprocess(text, lang):
    t = normalize(text)
    toks = TreebankWordTokenizer().tokenize(t) if lang == "en" else t.split()
    toks = [w for w in toks if w in KEEP or w not in STOP.get(lang, ())]
    return [lemma(w) for w in toks] if lang == "en" else toks

def prep_text(text, lang): return " ".join(preprocess(text, lang))

SQL = """SELECT t.faq_id, t.lang, t.title AS q FROM faq_translations t JOIN faqs f ON f.id=t.faq_id WHERE f.active=1
 UNION ALL SELECT a.faq_id, a.lang, a.text FROM alt_questions a JOIN faqs f ON f.id=a.faq_id WHERE f.active=1
 UNION ALL SELECT t.faq_id, t.lang, t.keywords FROM faq_translations t JOIN faqs f ON f.id=t.faq_id WHERE f.active=1"""

class Engine:
    def __init__(self): self.idx = {}

    def refresh(self, c):
        """(Re)build one word-level and one char-level TF-IDF model per language from active FAQs."""
        rows = c.execute(SQL).fetchall(); idx = {}
        for lang in STOP:
            docs = [(r["faq_id"], prep_text(r["q"], lang)) for r in rows if r["lang"] == lang]
            docs = [d for d in docs if d[1]]
            if not docs: continue
            texts = [d[1] for d in docs]
            wv = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True, token_pattern=r"\S+", lowercase=False)
            cv = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4), sublinear_tf=True, lowercase=False)
            fv = {}
            for fid, t in docs: fv.setdefault(fid, set()).update(t.split())
            idx[lang] = dict(fv=fv, ids=[d[0] for d in docs], wv=wv, cv=cv, W=wv.fit_transform(texts), C=cv.fit_transform(texts))
        self.idx = idx

    def search(self, query, lang, top=3):
        pre, ix = prep_text(query, lang), self.idx.get(lang)
        if not pre or ix is None: return {"matches": [], "matched": False, "coverage": 0.0}
        s = 0.5 * cosine_similarity(ix["wv"].transform([pre]), ix["W"])[0] + \
            0.5 * cosine_similarity(ix["cv"].transform([pre]), ix["C"])[0]
        best = {}
        for fid, v in zip(ix["ids"], s): best[fid] = max(best.get(fid, 0.0), float(v))
        m = sorted(best.items(), key=lambda x: -x[1])[:top]
        toks, vocab = pre.split(), ix["wv"].vocabulary_
        cov = sum(t in vocab for t in toks) / len(toks)
        fcov = sum(t in ix["fv"].get(m[0][0], ()) for t in toks) / len(toks) if m else 0.0
        strong = bool(m) and m[0][1] >= STRONG_SCORE
        ok = bool(m) and m[0][1] >= THRESHOLD and (strong or (cov >= MIN_COVERAGE and fcov >= MIN_FAQ_COVERAGE))
        return {"matches": m, "matched": ok, "coverage": cov, "faq_coverage": fcov}
