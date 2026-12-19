# eve/domain/voice/command_parser.py
from eve.domain.wakeword import is_wakeword

def extract_command(text: str, target: str, threshold: float = 0.8) -> str:
    text = text.lower().strip()
    words = text.replace(",", "").replace(".", "").split()
    for i, word in enumerate(words):
        if is_wakeword(word, target, threshold):
            return " ".join(words[i + 1:]).strip()
    return ""