import difflib
import re


def calculate_text_similarity(text1: str, text2: str) -> float:
    t1 = text1.lower().strip()
    t2 = text2.lower().strip()
    return difflib.SequenceMatcher(None, t1, t2).ratio() * 100


def normalize_text(text: str) -> str:
    text = text.lower().strip()
    text = re.sub(r"[^a-z0-9\s]", "", text)
    text = re.sub(r"\s+", " ", text)
    return text
