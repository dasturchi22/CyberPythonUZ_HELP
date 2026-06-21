import re
from config import BANNED_WORDS

def normalize_text(text: str) -> str:
    text = text.lower()
    replacements = {'0': 'o', '1': 'i', '4': 'a', '@': 'a', '3': 'e'}
    for char, replacement in replacements.items():
        text = text.replace(char, replacement)
    text = re.sub(r'[^a-zа-яё]', '', text)
    return text

def check_spam_and_links(text: str) -> bool:
    patterns = [
        r"http[s]?://", 
        r"t\.me/", 
        r"telegram\.me/", 
        r"@[A-Za-z0-9_]+",
        r"instagram\.com",
        r"tiktok\.com",
        r"youtube\.com",
        r"whatsapp\.com",
        r"\+?[0-9]{9,15}",
        r"(casino|kazino|kripto|crypto|scam|vpn)"
    ]
    for pattern in patterns:
        if re.search(pattern, text, re.IGNORECASE):
            return True
    return False

def check_profanity(text: str) -> bool:
    normalized = normalize_text(text)
    for word in BANNED_WORDS:
        if word in normalized:
            return True
    return False
