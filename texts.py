# Modules
import random

TEXTS = [
    "Python is a powerful programming language.",
    "Practice makes perfect in typing.",
    "The quick brown fox jumps over the lazy dog.",
    "Typing speed improves with regular training.",
    "Programming requires logic and creativity."
]

def get_random_text():
    return random.choice(TEXTS)