# CampusConnect – Intelligent Multilingual FAQ Chatbot
*Your Campus Questions, Answered Intelligently.* A CodeAlpha internship project. **All data is demonstration data for the fictional CampusConnect University.**

**Github Repository:** [CampusConnect](https://github.com/shaz-sudo/CampusConnect)

**Live Demo:** [CampusConnect – Try it here](https://campus-connect-one-ruddy.vercel.app/)

> **Demo content notice.** CampusConnect University is **fictional**. All 60 FAQs (in English, Hindi and Kannada), including every office, policy, procedure and answer, are **illustrative demonstration content** written for this internship project. They are not real institutional information. Each stored answer ends with "(Demo data)" and the website repeats this notice in the chat, Explorer, About page and footer.

## Features
- **Real NLP matching:** text cleaning, tokenisation, stopword handling, TF-IDF vectors (words and characters), cosine similarity, a confidence threshold and off-topic safeguards. No hard-coded question/answer rules.
- **Three languages:** English, Hindi and Kannada, each with its own preprocessing and TF-IDF model, matching against 60 translated FAQs across 10 categories.
- **Chatbot:** typing indicator, timestamps, related questions, helpful / not helpful feedback, conversation history, text export, clear-conversation dialog, honest fallback when no reliable answer exists.
- **FAQ Explorer:** search, category filter, expandable answers, "Ask this question", popular and recently added FAQs, CSV import and export.
- **Voice:** voice input and text-to-speech through the browser's Web Speech API (depends on browser and installed voices; no paid services).
- **Interface:** light and dark mode, saved language and theme, responsive layout for desktop, tablet and phone, toasts, loading skeletons and empty states. All interface text is available in the three languages.
- **Backend:** REST API, SQLite database, logging of unanswered questions, stored feedback, request validation.

## Technology stack
| Layer | Technologies |
|---|---|
| Frontend | React 18, Vite, Tailwind CSS 3, React Router, lucide-react icons |
| Backend | Python, Flask, Flask-CORS |
| NLP | NLTK (tokenizer, WordNet lemmatiser), scikit-learn (`TfidfVectorizer`, `cosine_similarity`) |
| Database | SQLite through Python's `sqlite3` with parameterised queries (no ORM) |
| Browser APIs | Web Speech API (recognition and synthesis) |
| Testing | pytest, Vitest + Testing Library |
No paid APIs or API keys are needed. Everything runs locally.

## 1. Problem and objectives
Students keep asking the same questions (attendance, fees, hostel…) in different words. Objectives: collect FAQs, preprocess text, vectorise with TF-IDF, match with cosine similarity, answer only when confident, and do it in English, Hindi and Kannada.

## 2. Architecture
```mermaid
flowchart LR
  U[User] --> R[React Frontend] --> A[Flask API] --> N[NLP Engine]
  N --> P[Preprocessing] --> T[TF-IDF Vectors] --> C[Cosine Similarity]
  D[(SQLite FAQ Database)] --> N
  C --> A --> R --> U
```

## 3. NLP workflow (`backend/nlp_engine.py`)
1. **Preprocessing** – Unicode NFC, lowercase, punctuation/symbol removal, whitespace cleanup, tokenisation (NLTK Treebank tokenizer for English, whitespace for Hindi/Kannada).
2. **Stopwords** – a separate list per language; negations (*not, no, without, नहीं, ಇಲ್ಲ*…) are always kept. English is lemmatised (WordNet, Porter fallback); Hindi/Kannada are not (English rules are never applied to them).
3. **FAQ preparation** – every FAQ contributes its main question, each alternative question and its keywords as separate documents, per language.
4. **TF-IDF** – per language, one word (1–2-gram) and one character (2–4-gram) `TfidfVectorizer`, sublinear TF. Character n-grams absorb spelling variants and Indic suffixes.
5. **Cosine similarity** – the query vector is compared with all documents; the two scores are averaged and each FAQ keeps its best document. Top 3 are returned.
6. **Threshold** – if the best score ≥ `SIMILARITY_THRESHOLD` (default 0.25) **and** at least half of the query's content words exist in that language's FAQ vocabulary (`MIN_WORD_COVERAGE`, default 0.5) **and** at least 30% of them appear in the best-matching FAQ's own phrasings (`MIN_FAQ_COVERAGE`, default 0.3); both checks are skipped when the score ≥ `STRONG_SCORE` (default 0.75) the stored answer is returned; otherwise a fallback message plus related FAQs, and the question is logged in `unanswered`.
7. **Refresh** – `Engine.refresh()` rebuilds the vectorizers after any CSV import; no restart needed.

*TF-IDF*: words frequent in one FAQ but rare across the set get high weight. *Cosine similarity*: the angle between two vectors; 1 = same direction, 0 = nothing shared. A high score does not guarantee semantic correctness, and the UI never shows it as an accuracy percentage.

## 4. Multilingual approach
Translated questions, alternatives, keywords and answers are stored per language, and matching runs only inside the selected language. This is lexical matching, not true cross-lingual semantic understanding.

## 5. Database
`categories` (English name + Hindi/Kannada labels; older DBs are migrated automatically), `faqs`, `faq_translations(faq_id, lang, title, answer, keywords)`, `alt_questions`, `conversations`, `messages`, `feedback`, `unanswered` – with foreign keys, indexes and parameterised queries via plain `sqlite3` (no ORM).

## 6. Project structure
```
campusconnect/
  backend/
    app.py            app factory (run this)       config.py     limits, languages, user-facing messages
    database.py       SQLite schema, seeding       nlp_engine.py preprocessing + TF-IDF + cosine similarity
    seed_data.py      the 60 demo FAQs x 3 languages
    routes/           meta, faqs, chat, conversations, feedback (Flask blueprints)
    services/         faq_service (queries, CSV), chat_service (one chat turn)
    eval_threshold.py measures real vs off-topic question scores
    tests/            pytest suite            requirements.txt
  frontend/
    src/components/   ChatMessage, ChatInput, ChatSidebar, VoiceInput, FeedbackButtons, RelatedFAQs,
                      SuggestedQuestions, ConfirmDialog, FAQCard, LanguageSelector, Navbar
    src/pages/        Home, Chat, Explorer, About     src/layouts/   MainLayout
    src/hooks/        useSpeech                        src/context/   app state + translations
    src/services/     api.js                           src/__tests__/ Vitest component tests
    package.json  vite.config.js  tailwind.config.js
  docs/screenshots/   real screenshots used below      scripts/add_screenshots.py
  .env.example  .gitignore  README.md
```

## 7. Installation and running
**Requirements:** Python 3.10+, Node.js 18+ (LTS), and Chrome or Edge.

### Windows 11 (PowerShell), two terminals

**Terminal 1 – Backend**

```powershell
cd backend
py -m venv venv
venv\Scripts\python.exe -m pip install -r requirements.txt
venv\Scripts\python.exe app.py
```

**Terminal 2 – Frontend**

```powershell
cd frontend
npm.cmd install
npm.cmd run dev
```

Open http://localhost:5173 in your browser.

The backend API runs on http://127.0.0.1:5000.

### Tests
```
cd backend  && python -m pytest -q          # backend tests
cd frontend && npm test                     # frontend component tests
cd backend  && python eval_threshold.py     # real vs off-topic question scores
```
### Optional configuration (environment variables)
`SIMILARITY_THRESHOLD` (0.25), `MIN_WORD_COVERAGE` (0.5), `MIN_FAQ_COVERAGE` (0.3), `STRONG_SCORE` (0.75), `CORS_ORIGINS`, `CC_DB` (database path). `.env.example` only documents them; the app reads real environment variables, e.g. PowerShell: `$env:SIMILARITY_THRESHOLD="0.3"; python app.py`.

## 8. API
GET `/api/health` `/api/languages` `/api/categories` `/api/faqs?lang&category&q` `/api/faqs/search?q&lang` `/api/faqs/<id>` `/api/faqs/popular` `/api/faqs/recent` `/api/faqs/export` · POST `/api/chat` `/api/feedback` `/api/faqs/import` (CSV: faq_key, category, lang, title, answer, alternatives separated by `|`, keywords) · GET `/api/conversations[/<id>]` · DELETE `/api/conversations/<id>`.

## 9. Sample questions
EN: *How many classes can I miss?* · *where can I pay tuition online* · *is there a gym*
HI: *परीक्षा में बैठने के लिए कितनी उपस्थिति ज़रूरी है* · *फीस ऑनलाइन कैसे भरें* · *खेल का मैदान*
KN: *ಪರೀಕ್ಷೆ ಬರೆಯಲು ಎಷ್ಟು ಹಾಜರಾತಿ ಬೇಕು* · *ಗ್ರಂಥಾಲಯದ ಸಮಯ ಎಷ್ಟು* · *ಕ್ರೀಡಾ ಮೈದಾನ*

## 10. Implemented and tested
- **Backend:** 207 pytest tests pass (matching in three languages including reworded questions and a typo, off-topic fallback, validation, FAQ / search / category endpoints, feedback, conversations, unanswered-question logging, CSV import and export with live engine refresh, popular and recent FAQs, database migration).
- **Frontend:** 9 Vitest component tests pass and the production build succeeds. A script checks that Hindi and Kannada define exactly the same interface strings as English.
- **Real browser:** the project owner ran the app on Windows 11 and confirmed it loads and looks correct. In addition, an automated run drove the *running* Flask + Vite app in headless Chromium: **45/45 checks passed**, with no browser console or network errors. It covered the landing page, chat in all three languages, matched answers and the off-topic fallback, related questions, feedback stored by the backend, conversation history, text export, the clear dialog, the Explorer (60 cards, search, Ask this question, CSV export), dark mode, and layouts at 320, 360, 390 and 820 px with no sideways scrolling.
- **Bugs found by that run and fixed:** (1) custom button styles overrode Tailwind's `hidden` / `md:hidden`, so phone-only buttons showed on desktop and "Start Chatting" overflowed phones; (2) the chat header was wider than a 390 px phone; (3) the phone history drawer covered its own button and could not be closed (a tap-outside backdrop was added); (4) the chat input could not shrink on very narrow screens.
- **Voice:** the headless browser has no microphone or speech voices, so only the graceful "not available" messages were verified. Speech recognition and text-to-speech must be checked by hand on a machine with a microphone and voices (Edge usually has Hindi and Kannada voices; Chrome may lack Kannada).

## 11. Limitations
Measured with `eval_threshold.py` (182 real questions, 29 off-topic, 60 FAQs): all 182 real questions are answered correctly; when first measured (25 FAQs, before the coverage gates) 15 of 29 off-topic questions got a wrong answer, now 5 do (e.g. *how do I apply for a passport* reuses most words of the admission FAQ). A TF-IDF matcher cannot know a topic is out of scope, and the problem grows with the vocabulary (adding an 'electrical appliances' FAQ made a Kannada electricity-bill question start matching, so it was moved from the must-fall-back tests to this known list), and a score threshold alone cannot separate these cases (off-topic scores reached 0.66 while valid ones started at 0.34). Hindi/Kannada have no stemming, so very wordy or heavily inflected questions can fall back unnecessarily. Short, rare-word queries can match the wrong FAQ when an FAQ lacks a matching alternative phrasing (found and fixed twice during testing, most recently when a generic 'apply for admission' FAQ was added); coverage depends on alternatives. Dataset: 60 FAQs per language across all 10 categories, demonstration content only (no real institutional policies). Hindi/Kannada translations not reviewed by a native speaker; no stemming for Hindi/Kannada; text-to-speech/voice depend on browser voices; "popular" reflects only chats stored locally.

Other limitations: voice features depend on the browser and installed voices; the Hindi and Kannada text was not reviewed by a native speaker; the institution and every answer are fictional demonstration content; the database layer is plain `sqlite3`, not an ORM; matching is lexical (TF-IDF), not true semantic understanding.

**Scope of the Chatbot**

CampusConnect is designed specifically to answer campus-related questions about admissions, academics, fees, examinations, hostel facilities and student services. It is not a general-purpose chatbot and may not provide answers to unrelated or out-of-scope questions. Questions that do not match the available FAQs with sufficient confidence receive a fallback response.

## 12. Future enhancements (not implemented)
Admin dashboard and authentication, FAQ management UI, analytics, automatic FAQ generation, college-database integration, more languages, sentence-embedding semantic search, personalised assistance.

## 13. Screenshots
Screenshots of the running application (Flask + Vite), captured in a headless Chromium browser. Inter and Noto Sans fonts were loaded only to render these captures, so your own browser's fonts will look slightly different.

### Landing page
![Landing page](docs/screenshots/01-landing.png)

### Chat (English)
![Chat (English)](docs/screenshots/02-chat-english.png)

### Chat (Hindi)
![Chat (Hindi)](docs/screenshots/03-chat-hindi.png)

### Chat (Kannada)
![Chat (Kannada)](docs/screenshots/04-chat-kannada.png)

### FAQ Explorer
![FAQ Explorer](docs/screenshots/05-faq-explorer.png)

### About page
![About page](docs/screenshots/06-about.png)

### Dark mode
![Dark mode](docs/screenshots/07-dark-mode.png)

### Mobile view (chat)
![Mobile view (chat)](docs/screenshots/08-mobile-chat.png)

