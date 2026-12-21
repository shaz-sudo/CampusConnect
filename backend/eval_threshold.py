"""Measures score separation between in-domain and off-topic queries. Run: python eval_threshold.py"""
import os, sys, tempfile
os.environ["CC_DB"] = os.path.join(tempfile.mkdtemp(), "eval.db")
sys.path.insert(0, "tests")
from test_app import CASES
from app import create_app
OFF = {
 "en": ["what is the weather today", "who won the cricket match", "how do I cook rice", "what is the capital of France", "library of congress history",
        "can you pay my electricity bill", "hostel in Goa for tourists", "exam tips for IELTS", "best pizza near me", "tell me a joke",
        "how do I apply for a passport", "what is the bus fare to the airport", "where can I buy books online"],
 "hi": ["आज मौसम कैसा है", "क्रिकेट मैच कौन जीता", "चावल कैसे पकाएँ", "फ्रांस की राजधानी क्या है", "बिजली का बिल कैसे भरें",
        "गोवा में पर्यटकों के लिए हॉस्टल", "पासपोर्ट के लिए आवेदन कैसे करें", "हवाई अड्डे तक बस का किराया"],
 "kn": ["ಇಂದು ಹವಾಮಾನ ಹೇಗಿದೆ", "ಕ್ರಿಕೆಟ್ ಪಂದ್ಯ ಯಾರು ಗೆದ್ದರು", "ಅನ್ನ ಹೇಗೆ ಮಾಡುವುದು", "ಫ್ರಾನ್ಸ್ ರಾಜಧಾನಿ ಯಾವುದು", "ವಿದ್ಯುತ್ ಬಿಲ್ ಆನ್ಲೈನ್ ಕಟ್ಟುವುದು ಹೇಗೆ",
        "ಗೋವಾದಲ್ಲಿ ಪ್ರವಾಸಿಗರಿಗೆ ಹಾಸ್ಟೆಲ್", "ಪಾಸ್ಪೋರ್ಟ್ ಅರ್ಜಿ ಹೇಗೆ ಸಲ್ಲಿಸುವುದು", "ವಿಮಾನ ನಿಲ್ದಾಣಕ್ಕೆ ಬಸ್ ದರ"]}
c = create_app().test_client()
def score(q, l): return c.post("/api/chat", json={"message": q, "language": l}).get_json()["score"]
good = sorted((score(q, l), l, q) for l, q, _ in CASES)
off = sorted(((score(q, l), l, q) for l, qs in OFF.items() for q in qs), reverse=True)
print("in-domain: n=%d  lowest scores:" % len(good)); [print("  %.3f %s %s" % t) for t in good[:6]]
print("off-topic: n=%d  highest scores:" % len(off)); [print("  %.3f %s %s" % t) for t in off[:8]]

def chat(q, l): return c.post("/api/chat", json={"message": q, "language": l}).get_json()
ok = sum(1 for l, q, f in CASES if (r := chat(q, l))["matched"] and r["faq"]["id"] == f)
fp = [(l, q) for l, qs in OFF.items() for q in qs if chat(q, l)["matched"]]
print(f"\nWITH COVERAGE GATE: in-domain correct {ok}/{len(CASES)}; off-topic wrongly answered {len(fp)}/{sum(map(len, OFF.values()))}")
for l, q in fp: print("  still matched:", l, q)
