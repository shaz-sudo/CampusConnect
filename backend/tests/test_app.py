import os, sys, tempfile
os.environ["CC_DB"] = os.path.join(tempfile.mkdtemp(), "t.db")
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import pytest
from app import create_app

@pytest.fixture(scope="module")
def client(): return create_app().test_client()

def ask(client, q, lang):
    r = client.post("/api/chat", json={"message": q, "language": lang}); assert r.status_code == 200; return r.get_json()

# (language, query, expected FAQ id)  1=documents 2=attendance 3=fees 4=library 5=hostel
CASES = [
 ("en", "What is the minimum attendance requirement?", 2), ("en", "how many classes can I miss", 2),
 ("en", "Can I write exams if my attendence is low", 2), ("en", "where can I pay tuition online", 3),
 ("en", "papers needed to join college", 1), ("en", "libary opening hours", 4), ("en", "is there accommodation for students", 5),
 ("hi", "परीक्षा में बैठने के लिए कितनी उपस्थिति ज़रूरी है", 2), ("hi", "फीस ऑनलाइन कैसे भरें", 3),
 ("hi", "पुस्तकालय कब बंद होता है", 4), ("hi", "हॉस्टल में रहने के लिए आवेदन", 5), ("hi", "दाखिले के लिए कौन से कागज़ात चाहिए", 1),
 ("kn", "ಪರೀಕ್ಷೆ ಬರೆಯಲು ಎಷ್ಟು ಹಾಜರಾತಿ ಬೇಕು", 2), ("kn", "ಶುಲ್ಕ ಆನ್ಲೈನ್ ಕಟ್ಟುವುದು ಹೇಗೆ", 3),
 ("kn", "ಗ್ರಂಥಾಲಯದ ಸಮಯ ಎಷ್ಟು", 4), ("kn", "ಹಾಸ್ಟೆಲ್ ಗೆ ಅರ್ಜಿ ಹೇಗೆ", 5), ("kn", "ಪ್ರವೇಶಕ್ಕೆ ಬೇಕಾದ ಪ್ರಮಾಣಪತ್ರಗಳು", 1),
 ("en", "when will the semester exams be held", 6), ("en", "how to apply for scholarship", 7), ("en", "campus recruitment jobs", 8),
 ("en", "who can I talk to about stress", 9), ("en", "is there a gym", 10),
 ("hi", "परीक्षा की समय सारिणी", 6), ("hi", "छात्रवृत्ति के लिए आवेदन", 7), ("hi", "कैंपस भर्ती नौकरी", 8), ("hi", "तनाव के लिए परामर्श", 9), ("hi", "खेल का मैदान", 10),
 ("kn", "ಪರೀಕ್ಷಾ ವೇಳಾಪಟ್ಟಿ ಯಾವಾಗ", 6), ("kn", "ವಿದ್ಯಾರ್ಥಿವೇತನಕ್ಕೆ ಅರ್ಜಿ", 7), ("kn", "ಕ್ಯಾಂಪಸ್ ನೇಮಕಾತಿ ಕೆಲಸ", 8), ("kn", "ಒತ್ತಡಕ್ಕೆ ಆಪ್ತಸಮಾಲೋಚನೆ", 9), ("kn", "ಕ್ರೀಡಾ ಮೈದಾನ", 10),
 ("en", "where can I see the college holidays", 11), ("en", "how to apply for revaluation of my marks", 12), ("en", "how many books can I issue", 13),
 ("en", "how do I connect to campus wifi", 14), ("en", "who is eligible to apply for admission", 15),
 ("hi", "शैक्षणिक कैलेंडर", 11), ("hi", "पुनर्मूल्यांकन के लिए आवेदन", 12), ("hi", "किताबें उधार लेने की सीमा", 13), ("hi", "वाईफ़ाई से कैसे जुड़ें", 14), ("hi", "दाखिले की पात्रता", 15),
 ("kn", "ಶೈಕ್ಷಣಿಕ ಕ್ಯಾಲೆಂಡರ್ ಎಲ್ಲಿ", 11), ("kn", "ಮರುಮೌಲ್ಯಮಾಪನಕ್ಕೆ ಅರ್ಜಿ", 12), ("kn", "ಪುಸ್ತಕ ಪಡೆಯುವ ಮಿತಿ", 13), ("kn", "ವೈ-ಫೈ ಸಂಪರ್ಕ", 14), ("kn", "ಪ್ರವೇಶಕ್ಕೆ ಅರ್ಹತೆ", 15),
 ("en", "how to apply for medical leave", 16), ("en", "what are the mess timings", 17), ("en", "how do I get a bonafide certificate", 18),
 ("en", "summer internships", 19), ("en", "how is my CGPA calculated", 20),
 ("hi", "बीमारी में छुट्टी का आवेदन", 16), ("hi", "हॉस्टल मेस का मेन्यू", 17), ("hi", "बोनाफाइड प्रमाणपत्र के लिए आवेदन", 18), ("hi", "इंटर्नशिप कैसे मिलेगी", 19), ("hi", "सीजीपीए कैसे निकालते हैं", 20),
 ("kn", "ಅನಾರೋಗ್ಯದ ರಜೆ ಅರ್ಜಿ", 16), ("kn", "ಮೆಸ್ ಮೆನು", 17), ("kn", "ಬೋನಾಫೈಡ್ ಪ್ರಮಾಣಪತ್ರ", 18), ("kn", "ಬೇಸಿಗೆ ಇಂಟರ್ನ್ಶಿಪ್", 19), ("kn", "ಸಿಜಿಪಿಎ ಲೆಕ್ಕ", 20),
 ("en", "what is the admission procedure", 21), ("en", "where do I get my admit card", 22), ("en", "late fee penalty", 23),
 ("en", "can I read journals online", 24), ("en", "bus pass", 25),
 ("hi", "प्रवेश की प्रक्रिया", 21), ("hi", "एडमिट कार्ड कहाँ मिलेगा", 22), ("hi", "देर से फीस भरने पर जुर्माना", 23), ("hi", "ऑनलाइन पत्रिकाएँ पढ़ना", 24), ("hi", "बस पास कैसे बनवाएँ", 25),
 ("kn", "ಪ್ರವೇಶ ವಿಧಾನ", 21), ("kn", "ಹಾಲ್ ಟಿಕೆಟ್ ಡೌನ್ಲೋಡ್", 22), ("kn", "ತಡವಾಗಿ ಶುಲ್ಕ ದಂಡ", 23), ("kn", "ಆನ್ಲೈನ್ ನಿಯತಕಾಲಿಕೆ", 24), ("kn", "ಬಸ್ ಪಾಸ್", 25),
 ("en", "how can I enrol in subjects", 26), ("en", "what time do hostel gates close", 27), ("en", "refund if I leave the course", 28),
 ("hi", "वैकल्पिक विषय कहाँ चुनूँ", 26), ("hi", "हॉस्टल गेट कितने बजे बंद होता है", 27), ("hi", "प्रवेश रद्द करके पैसे वापस", 28),
 ("kn", "ಐಚ್ಛಿಕ ವಿಷಯ ಆಯ್ಕೆ", 26), ("kn", "ಹಾಸ್ಟೆಲ್ ಗೇಟ್ ಸಮಯ", 27), ("kn", "ಶುಲ್ಕ ಮರುಪಾವತಿ", 28),
 ("en", "where do I file a complaint", 29), ("en", "how do I request a book the library does not have", 30), ("en", "can the placement cell review my CV", 31),
 ("en", "can I take a calculator into the exam", 32), ("en", "where can I eat on campus", 33),
 ("hi", "शिकायत कहाँ दर्ज करनी है", 29), ("hi", "किताब खरीदने का सुझाव", 30), ("hi", "रिज़्यूमे कैसे तैयार करूँ", 31), ("hi", "परीक्षा कक्ष में फोन", 32), ("hi", "कैंटीन का समय", 33),
 ("kn", "ದೂರು ಎಲ್ಲಿ ಸಲ್ಲಿಸಬೇಕು", 29), ("kn", "ಪುಸ್ತಕ ಸಲಹೆ ನೀಡಬಹುದೇ", 30), ("kn", "ರೆಸ್ಯೂಮ್ ಸಿದ್ಧಪಡಿಸುವುದು", 31), ("kn", "ಪರೀಕ್ಷಾ ಕೊಠಡಿ ಕ್ಯಾಲ್ಕುಲೇಟರ್", 32), ("kn", "ಕ್ಯಾಂಟೀನ್ ಸಮಯ", 33),
 ("en", "can I transfer from another college", 34), ("en", "who is my class mentor", 35), ("en", "can the fee be split into two payments", 36),
 ("en", "I want to switch my roommate", 37), ("en", "where can I get first aid", 38),
 ("hi", "दूसरे कॉलेज से स्थानांतरण", 34), ("hi", "मेरे कक्षा मेंटर कौन हैं", 35), ("hi", "फीस किस्तों में", 36), ("hi", "रूममेट बदलना चाहता हूँ", 37), ("hi", "प्राथमिक उपचार कहाँ मिलेगा", 38),
 ("kn", "ಬೇರೆ ಕಾಲೇಜಿನಿಂದ ವರ್ಗಾವಣೆ", 34), ("kn", "ಮೆಂಟರ್ ಯಾರು", 35), ("kn", "ಶುಲ್ಕ ಕಂತುಗಳಲ್ಲಿ", 36), ("kn", "ರೂಮ್ಮೇಟ್ ಬದಲಾಯಿಸಬೇಕು", 37), ("kn", "ಪ್ರಥಮ ಚಿಕಿತ್ಸೆ ಎಲ್ಲಿ", 38),
 ("en", "where can I study quietly in the library", 39), ("en", "can I reappear for an exam I missed", 40), ("en", "how do I report ragging", 41),
 ("en", "is placement mandatory for final year students", 42), ("en", "is it possible to switch branches", 43),
 ("hi", "पुस्तकालय में शांति से कहाँ पढ़ सकता हूँ", 39), ("hi", "छूटी हुई परीक्षा दोबारा", 40), ("hi", "रैगिंग की शिकायत", 41), ("hi", "प्लेसमेंट अनिवार्य है क्या", 42), ("hi", "शाखा बदलना संभव है", 43),
 ("kn", "ಗ್ರಂಥಾಲಯದಲ್ಲಿ ಶಾಂತವಾಗಿ ಓದಲು ಜಾಗ", 39), ("kn", "ತಪ್ಪಿದ ಪರೀಕ್ಷೆ ಮತ್ತೆ ಬರೆಯಬಹುದೇ", 40), ("kn", "ರ್ಯಾಗಿಂಗ್ ದೂರು", 41), ("kn", "ನೇಮಕಾತಿ ಕಡ್ಡಾಯವೇ", 42), ("kn", "ಶಾಖೆ ಬದಲಾಯಿಸಲು ಸಾಧ್ಯವೇ", 43),
 ("en", "where can I check my exam results", 44), ("en", "are labs open after classes", 45), ("en", "which clubs and societies are there", 46),
 ("en", "where do I hand in my thesis", 47), ("en", "can I bring a heater to the hostel", 48),
 ("hi", "परिणाम कब घोषित होगा", 44), ("hi", "क्या कक्षाओं के बाद लैब खुली रहती है", 45), ("hi", "कॉलेज महोत्सव में भाग", 46), ("hi", "थीसिस कहाँ जमा करनी है", 47), ("hi", "हॉस्टल में हीटर", 48),
 ("kn", "ಫಲಿತಾಂಶ ಯಾವಾಗ", 44), ("kn", "ಲ್ಯಾಬ್ ತೆರೆದಿರುತ್ತದೆಯೇ", 45), ("kn", "ಕಾಲೇಜು ಉತ್ಸವದಲ್ಲಿ ಭಾಗವಹಿಸುವುದು", 46), ("kn", "ಪ್ರಬಂಧ ಎಲ್ಲಿ ಸಲ್ಲಿಸಬೇಕು", 47), ("kn", "ಹಾಸ್ಟೆಲ್ ಹೀಟರ್", 48),
 ("en", "is there a category quota for admission", 49), ("hi", "आरक्षित श्रेणी के छात्रों को सीट", 49), ("kn", "ಮೀಸಲಾತಿ ಕೋಟಾ ಸೀಟು", 49),
 ("en", "are there doubt clearing sessions", 50), ("hi", "शंका-समाधान सत्र", 50), ("kn", "ಸಂದೇಹ ನಿವಾರಣಾ ಅವಧಿ", 50),
 ("en", "documents banks need for an education loan", 51), ("hi", "शिक्षा ऋण के लिए दस्तावेज़", 51), ("kn", "ಶಿಕ್ಷಣ ಸಾಲ ದಾಖಲೆ", 51),
 ("en", "where can I get printouts", 52), ("hi", "प्रिंटआउट कहाँ मिलेगा", 52), ("kn", "ಫೋಟೋಕಾಪಿ ಪ್ರಿಂಟಿಂಗ್", 52),
 ("en", "how do I get my TC when leaving the college", 53), ("hi", "टीसी कैसे मिलेगा", 53), ("kn", "ಟಿಸಿ ಹೇಗೆ ಸಿಗುತ್ತದೆ", 53),
 ("en", "where can I withdraw cash on campus", 54), ("hi", "परिसर में एटीएम", 54), ("kn", "ಕ್ಯಾಂಪಸ್ ಎಟಿಎಂ", 54),
 ("en", "where can I wash my clothes in the hostel", 55), ("hi", "वॉशिंग मशीन", 55), ("kn", "ಬಟ್ಟೆ ಒಗೆಯಲು ವಾಷಿಂಗ್ ಮೆಷಿನ್", 55),
 ("en", "do I get on-duty attendance for competitions", 56), ("hi", "प्रतियोगिताओं के लिए ऑन-ड्यूटी उपस्थिति", 56), ("kn", "ಸ್ಪರ್ಧೆಗಳಿಗೆ ಆನ್-ಡ್ಯೂಟಿ ಹಾಜರಾತಿ", 56),
 ("en", "what should I wear to college", 57), ("hi", "कॉलेज में क्या पहनना चाहिए", 57), ("kn", "ಕಾಲೇಜಿಗೆ ಏನು ಧರಿಸಬೇಕು", 57),
 ("en", "what counts towards internal marks", 58), ("hi", "आंतरिक अंकों में क्या गिना जाता है", 58), ("kn", "ಆಂತರಿಕ ಅಂಕಗಳಲ್ಲಿ ಏನೇನು ಸೇರುತ್ತದೆ", 58),
 ("en", "what CGPA is required for campus placements", 59), ("hi", "प्लेसमेंट के लिए न्यूनतम सीजीपीए", 59), ("kn", "ನೇಮಕಾತಿಗೆ ಎಷ್ಟು ಸಿಜಿಪಿಎ ಬೇಕು", 59),
 ("en", "who do I contact to reserve the seminar hall", 60), ("hi", "सभागार बुक करना", 60), ("kn", "ಸಭಾಂಗಣ ಕಾಯ್ದಿರಿಸುವುದು", 60),
]
@pytest.mark.parametrize("lang,q,fid", CASES)
def test_match(client, lang, q, fid):
    r = ask(client, q, lang); assert r["matched"] and r["faq"]["id"] == fid, r

@pytest.mark.parametrize("lang,q", [("en", "who is the principal's dog"), ("hi", "आज मौसम कैसा है"), ("kn", "ಇಂದು ಹವಾಮಾನ ಹೇಗಿದೆ"), ("en", "???")])
def test_unknown_falls_back(client, lang, q):
    r = ask(client, q, lang); assert not r["matched"] and r["faq"] is None

def test_language_isolation_and_answer_language(client):
    assert "Fees can be paid" in ask(client, "how can I pay my fees", "en")["answer"]
    assert "फीस" in ask(client, "फीस कैसे जमा करें", "hi")["answer"]

def test_validation(client):
    assert client.post("/api/chat", json={"message": "", "language": "en"}).status_code == 400
    assert client.post("/api/chat", json={"message": "hi", "language": "xx"}).status_code == 400
    assert client.post("/api/chat", json={"message": "x" * 600, "language": "en"}).status_code == 400
    assert client.get("/api/faqs/999").status_code == 404

def test_faqs_search_categories_feedback_conversations(client):
    assert len(client.get("/api/faqs?lang=kn").get_json()) == 60
    assert [f["id"] for f in client.get("/api/faqs?lang=en&category=Hostel").get_json()] == [5, 17, 27, 37, 48, 55]
    assert client.get("/api/faqs/search?q=library%20time&lang=en").get_json()["results"][0]["id"] == 4
    assert len(client.get("/api/categories").get_json()) == 10
    r = ask(client, "how can I pay my fees", "en")
    assert client.post("/api/feedback", json={"message_id": r["message_id"], "helpful": True}).status_code == 201
    assert client.post("/api/feedback", json={"message_id": 99999, "helpful": True}).status_code == 404
    assert len(client.get(f"/api/conversations/{r['conversation_id']}").get_json()["messages"]) == 2
    assert client.delete(f"/api/conversations/{r['conversation_id']}").status_code == 204

def test_unanswered_logged(client):
    ask(client, "who is the principal's dog", "en")
    import database as db
    with db.conn() as c: assert c.execute("SELECT COUNT(*) FROM unanswered").fetchone()[0] >= 1

import csv, io
def upload(client, text, name="x.csv"):
    return client.post("/api/faqs/import", data={"file": (io.BytesIO(text.encode("utf-8")), name)}, content_type="multipart/form-data")

def test_csv_export(client):
    r = client.get("/api/faqs/export"); assert r.status_code == 200 and r.mimetype == "text/csv"
    rows = list(csv.DictReader(io.StringIO(r.data.decode("utf-8-sig"))))
    assert len(rows) == 180 and {x["lang"] for x in rows} == {"en", "hi", "kn"}

def test_csv_import_refreshes_engine_without_restart(client):
    head = "faq_key,category,lang,title,answer,alternatives,keywords\n"
    body = ('new1,Campus Facilities,en,Where is the parking area?,Parking is near the main gate.,Where can I park my vehicle?,parking vehicle bike\n'
            'new1,Campus Facilities,hi,पार्किंग कहाँ है?,पार्किंग मुख्य द्वार के पास है।,वाहन खड़ा करने की जगह कहाँ है?,पार्किंग वाहन\n'
            'new1,Campus Facilities,kn,ವಾಹನ ನಿಲುಗಡೆ ಎಲ್ಲಿದೆ?,ವಾಹನ ನಿಲುಗಡೆ ಮುಖ್ಯ ದ್ವಾರದ ಬಳಿ ಇದೆ.,ವಾಹನ ನಿಲ್ಲಿಸುವ ಜಾಗ ಎಲ್ಲಿದೆ?,ನಿಲುಗಡೆ ವಾಹನ\n')
    r = upload(client, head + body); assert r.status_code == 201 and r.get_json() == {"created": 1, "updated": 0}
    for lang, q in [("en", "where can I park my bike"), ("hi", "गाड़ी की पार्किंग कहाँ है"), ("kn", "ವಾಹನ ನಿಲುಗಡೆ ಎಲ್ಲಿ")]:
        res = ask(client, q, lang); assert res["matched"] and res["faq"]["id"] == 61, (lang, res)

def test_csv_import_updates_existing_and_rejects_bad_files(client):
    head = "faq_key,category,lang,title,answer,alternatives,keywords\n"
    assert upload(client, head + "4,Library,en,What is the library opening time?,UPDATED ANSWER,,library").get_json()["updated"] == 1
    assert client.get("/api/faqs/4?lang=en").get_json()["answer"] == "UPDATED ANSWER"
    assert upload(client, "a,b\n1,2\n").status_code == 400
    assert upload(client, head + "k,Library,xx,t,a,,\n").status_code == 400
    assert upload(client, head, "x.txt").status_code == 400
    assert client.post("/api/faqs/import").status_code == 400

def test_popular_and_recent(client):
    ask(client, "how can I pay my fees", "en"); ask(client, "how can I pay my fees", "en")
    pop = client.get("/api/faqs/popular?lang=en").get_json()
    assert pop and pop[0]["asked"] >= 2 and all("title" in f for f in pop)
    rec = client.get("/api/faqs/recent?lang=hi").get_json()
    assert rec[0]["id"] == 61 and len(rec) == 5
    assert client.get("/api/faqs/popular?lang=xx").status_code == 400

def test_translated_category_labels(client):
    hi = {c["name"]: c["label"] for c in client.get("/api/categories?lang=hi").get_json()}
    kn = {c["name"]: c["label"] for c in client.get("/api/categories?lang=kn").get_json()}
    en = {c["name"]: c["label"] for c in client.get("/api/categories").get_json()}
    assert hi["Admissions"] == "प्रवेश" and kn["Library"] == "ಗ್ರಂಥಾಲಯ" and en["Hostel"] == "Hostel"
    assert all(hi[n] != n for n in list(hi)[:10])  # all 10 seeded categories translated
    f = client.get("/api/faqs/2?lang=hi").get_json(); assert f["category"] == "Attendance" and f["category_label"] == "उपस्थिति"
    assert ask(client, "फीस ऑनलाइन कैसे भरें", "hi")["faq"]["category_label"] == "शुल्क और छात्रवृत्ति"
    assert client.get("/api/categories?lang=xx").status_code == 400

def test_migration_of_old_database(monkeypatch, tmp_path):
    import sqlite3, database as db
    path = str(tmp_path / "old.db"); monkeypatch.setenv("CC_DB", path)
    o = sqlite3.connect(path); o.execute("CREATE TABLE categories(id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL)")
    o.execute("INSERT INTO categories(name) VALUES('Admissions')"); o.commit(); o.close()
    db.init()
    with db.conn() as c: assert c.execute("SELECT name_hi FROM categories WHERE name='Admissions'").fetchone()[0] == "प्रवेश"

@pytest.fixture(scope="module")
def fresh(tmp_path_factory):  # pristine seeded DB, unaffected by the CSV tests that edit FAQs
    mp = pytest.MonkeyPatch(); mp.setenv("CC_DB", str(tmp_path_factory.mktemp("fresh") / "f.db"))
    yield create_app().test_client(); mp.undo()

@pytest.mark.parametrize("lang,q", [("en", "hostel in Goa for tourists"), ("en", "library of congress history"), ("en", "can you pay my electricity bill"),
    ("en", "exam tips for IELTS"), ("hi", "गोवा में पर्यटकों के लिए हॉस्टल"), ("kn", "ಗೋವಾದಲ್ಲಿ ಪ್ರವಾಸಿಗರಿಗೆ ಹಾಸ್ಟೆಲ್"), ("kn", "ವಿದ್ಯುತ್ ಬಿಲ್ ಆನ್ಲೈನ್ ಕಟ್ಟುವುದು ಹೇಗೆ")])
def test_off_topic_sharing_one_word_falls_back(fresh, lang, q):
    r = ask(fresh, q, lang); assert not r["matched"] and r["related"], r

@pytest.mark.parametrize("lang,q,fid", [
    ("en", "Hi, can you please tell me how many classes I can miss this semester?", 2),
    ("en", "I wanted to know where exactly I can pay my tuition fees online", 3),
    ("hi", "मैं जानना चाहता हूँ कि पुस्तकालय कितने बजे बंद होता है", 4),
    ("kn", "ನಾನು ಹಾಸ್ಟೆಲ್ ಗೆ ಅರ್ಜಿ ಹೇಗೆ ಸಲ್ಲಿಸಬೇಕು ದಯವಿಟ್ಟು ತಿಳಿಸಿ", 5)])
def test_long_natural_questions_still_match(fresh, lang, q, fid):
    r = ask(fresh, q, lang); assert r["matched"] and r["faq"]["id"] == fid, r
