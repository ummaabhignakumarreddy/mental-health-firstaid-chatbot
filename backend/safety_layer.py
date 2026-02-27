def moderate_input(user_message: str):
    blocked_words = ["how to kill", "best way to die"]

    for word in blocked_words:
        if word in user_message.lower():
            return True

    return False