"""Central configuration and user-facing strings."""
import os

LANGS = {"en": "English", "hi": "हिन्दी", "kn": "ಕನ್ನಡ"}
GREETING = {
 "en": "Hello! Welcome to CampusConnect. I'm your virtual campus assistant. Ask me anything about admissions, academics, fees, examinations, hostel facilities or student services.",
 "hi": "नमस्ते! CampusConnect में आपका स्वागत है। मैं आपका वर्चुअल कैंपस सहायक हूँ। प्रवेश, पढ़ाई, फीस, परीक्षा, छात्रावास या छात्र सेवाओं के बारे में कुछ भी पूछें।",
 "kn": "ನಮಸ್ಕಾರ! CampusConnect ಗೆ ಸ್ವಾಗತ. ನಾನು ನಿಮ್ಮ ವರ್ಚುವಲ್ ಕ್ಯಾಂಪಸ್ ಸಹಾಯಕ. ಪ್ರವೇಶ, ಶಿಕ್ಷಣ, ಶುಲ್ಕ, ಪರೀಕ್ಷೆ, ವಿದ್ಯಾರ್ಥಿನಿಲಯ ಅಥವಾ ವಿದ್ಯಾರ್ಥಿ ಸೇವೆಗಳ ಬಗ್ಗೆ ಕೇಳಿ."}
FALLBACK = {
 "en": "I'm sorry, I couldn't find a sufficiently reliable answer to that question. Please try rephrasing it or explore the related FAQs below.",
 "hi": "क्षमा करें, मुझे इस प्रश्न का पर्याप्त भरोसेमंद उत्तर नहीं मिला। कृपया प्रश्न दूसरे शब्दों में पूछें या नीचे दिए गए संबंधित FAQ देखें।",
 "kn": "ಕ್ಷಮಿಸಿ, ಈ ಪ್ರಶ್ನೆಗೆ ಸಾಕಷ್ಟು ವಿಶ್ವಾಸಾರ್ಹ ಉತ್ತರ ಸಿಗಲಿಲ್ಲ. ದಯವಿಟ್ಟು ಬೇರೆ ಪದಗಳಲ್ಲಿ ಕೇಳಿ ಅಥವಾ ಕೆಳಗಿನ ಸಂಬಂಧಿತ FAQ ನೋಡಿ."}

MAX_MESSAGE_LEN = 500
MAX_UPLOAD_BYTES = 1024 * 1024
MAX_CSV_ROWS = 1000
CORS_ORIGINS = os.environ.get("CORS_ORIGINS", "http://localhost:5173").split(",")
CSV_COLS = ["faq_key", "category", "lang", "title", "answer", "alternatives", "keywords"]
