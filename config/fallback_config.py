"""
Configuration des règles de fallback (relance intelligente)
"""

# ═══════════════════════════════════════════════════════════════════════════
# FALLBACK RULES (Relance intelligente des questions)
# ═══════════════════════════════════════════════════════════════════════════
FALLBACK_CONFIG = {
    # Nombre de tentatives max avant abandon
    "max_retries": 2,
    
    # Silence: délai avant considérer que l'utilisateur a fini de parler
    "silence": {
        "threshold_secs": 5.0,      # > 5 secondes de silence = timeout
        "first_message": "Je n'ai pas bien entendu. Pouvez-vous répéter votre réponse SVP?",
        "second_message": "Êtes-vous encore là? Dites 'oui' ou 'non'",
    },
    
    # ASR Confidence: seuil minimum de confiance
    "confidence": {
        "threshold": 0.75,          # < 0.75 = confidence faible (AUGMENTÉ pour éviter false transcriptions)
        "first_message": "Je n'ai pas bien entendu. Pouvez-vous parler plus fort et lentement SVP?",
        "second_message": "Parlez très fort et très clairement SVP",
    },
    
    # Response length: minimum de mots attendus
    "length": {
        "min_words": 3,             # < 3 mots = réponse trop courte (augmenté de 2)
        "first_message": "Votre réponse est trop courte. Pouvez-vous développer?",
        "second_message": "D'accord, c'est noté.",  # Accepte même si courte (2ème tentative)
    },
    
    # Messages finaux
    "final_messages": {
        "abandon_no_response": "Je n'ai pas reçu de réponse. Passons à la question suivante.",
        "interview_incomplete": "Entretien incomplet - réponse manquante",
        "still_there": "Parlez 'oui' ou 'non' pour confirmer que vous êtes toujours là",
    }
}

# ═══════════════════════════════════════════════════════════════════════════
# DEBUG FALLBACK
# ═══════════════════════════════════════════════════════════════════════════
FALLBACK_DEBUG = True  # Afficher les décisions fallback
