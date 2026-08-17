from langdetect import detect, DetectorFactory

# Make language detection reproducible
DetectorFactory.seed = 0


def detect_language(text):
    """
    Detect the language of a piece of text.

    Returns an ISO-style language code such as:
    en, hi, mr, sa, bn, gu, ta, te, kn, ml, pa, ur
    """

    text = text.strip()

    if not text:
        return "unknown"

    try:
        return detect(text)
    except Exception:
        return "unknown"