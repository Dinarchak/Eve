# eve/domain/voice/wake_word.py
import difflib
from dataclasses import dataclass

@dataclass(frozen=True)
class WakeWordMatch:
    matched: bool
    word: str
    ratio: float

def is_wakeword(word: str, target: str, threshold: float) -> bool:
    if word.startswith(target):
        return True
    return difflib.SequenceMatcher(None, word, target).ratio() >= threshold

def is_contains_wakeword(text: str, target: str, threshold: float = 0.75) -> WakeWordMatch:
    text = text.lower().strip()
    for word in text.replace(",", "").replace(".", "").split():
        if is_wakeword(word, target, threshold):
            ratio = 1.0 if word.startswith(target) else \
                difflib.SequenceMatcher(None, word, target).ratio()
            return WakeWordMatch(True, word, ratio)
    return WakeWordMatch(False, "", 0.0)