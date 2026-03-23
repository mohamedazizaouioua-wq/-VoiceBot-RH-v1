"""
Utilities pour traitement texte
"""

def add_punctuation(text):
    """Ajoute de la ponctuation intelligente au texte Whisper"""
    if not text or text.strip() == "":
        return text
    
    text = text.strip()
    
    # Questions
    question_words = ["comment", "quoi", "pourquoi", "où", "quand", "qui", "quel", "avez-vous"]
    if any(word in text.lower() for word in question_words):
        if not text.endswith(("?", ".", "!")):
            text += "?"
    # Affirmations
    elif any(text.lower().startswith(phrase) for phrase in 
             ["je suis", "je travaille", "mon domaine", "j'ai", "je", "c'est", "mon", "ma", "oui", "non"]):
        if not text.endswith((".", "!", "?")):
            text += "."
    # Défaut
    elif not text.endswith((".", "!", "?")):
        text += "."
    
    # Majuscule initiale
    if text:
        text = text[0].upper() + text[1:]
    
    return text
