from src.language_detector import detect_language


test_texts = {
    "English": "What does dharma mean?",
    "Hindi": "धर्म का अर्थ क्या है?",
    "Marathi": "धर्माचा अर्थ काय आहे?",
    "Sanskrit": "धर्मः किमर्थं प्रयुज्यते?",
    "Bengali": "ধর্ম শব্দটির অর্থ কী?",
    "Gujarati": "ધર્મનો અર્થ શું છે?",
    "Tamil": "தர்மம் என்றால் என்ன?",
    "Telugu": "ధర్మం అంటే ఏమిటి?",
    "Kannada": "ಧರ್ಮ ಎಂದರೇನು?",
    "Malayalam": "ധർമ്മം എന്താണ്?",
    "Punjabi": "ਧਰਮ ਦਾ ਅਰਥ ਕੀ ਹੈ?",
    "Urdu": "دھرم کا مطلب کیا ہے؟"
}


print("=" * 60)
print("LANGUAGE DETECTION TEST")
print("=" * 60)

for expected, text in test_texts.items():

    detected = detect_language(text)

    print(
        f"{expected:12} -> {detected:8} | {text}"
    )

print("=" * 60)
print("LANGUAGE DETECTION TEST COMPLETE")
print("=" * 60)