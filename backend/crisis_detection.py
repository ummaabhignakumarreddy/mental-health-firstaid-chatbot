CRISIS_KEYWORDS = [
    "suicide",
    "kill myself",
    "end my life",
    "self harm",
    "i want to die",
    "no reason to live"
]

def detect_crisis(user_message: str):
    message_lower = user_message.lower()

    for word in CRISIS_KEYWORDS:
        if word in message_lower:
            return True

    return False