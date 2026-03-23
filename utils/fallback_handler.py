"""
Fallback Handler - Gère les relances intelligentes
Détecte silence, confidence faible, réponse trop courte, garbage text
"""

from config.fallback_config import FALLBACK_CONFIG, FALLBACK_DEBUG
from config import DEBUG
import re


class FallbackHandler:
    """Gère les relances intelligentes des questions"""
    
    def __init__(self):
        self.config = FALLBACK_CONFIG
        self.max_retries = self.config["max_retries"]
    
    def is_garbage_text(self, user_text):
        """
        Détecte si le texte transcrit est du garbage (bruit, erreurs ASR)
        
        Args:
            user_text: Texte transcrit par ASR
        
        Returns:
            bool: True si c'est du garbage
        """
        if not user_text or not user_text.strip():
            return True
        
        clean_text = user_text.strip()
        
        # 1️⃣ Si c'est beaucoup de points (silence transcrite comme points)
        if re.match(r'^[\.\s]+$', clean_text):
            if DEBUG:
                print(f"  [GARBAGE] Détecté: texte = que points '{clean_text}'")
            return True
        
        # 1b️⃣ Si c'est principalement des points avec un peu de texte (e.g., "... ... Muhammed.")
        # Ratio: if dots+spaces > 60% AND only 1-2 actual words, it's garbage
        dot_and_space_count = sum(1 for c in clean_text if c in '.  ')
        if len(clean_text) > 0 and dot_and_space_count > len(clean_text) * 0.4:
            # Check word count
            words = len(clean_text.split())
            if words <= 2:
                if DEBUG:
                    print(f"  [GARBAGE] Détecté: texte = principalement points/espaces ({dot_and_space_count}/{len(clean_text)}) avec peu de mots ({words}) '{clean_text}'")
                return True
        
        # 2️⃣ Si c'est des mots répétés (\"blah blah blah\" ou \"aaa aaa\")
        words = clean_text.split()
        if len(words) >= 2:
            # Check if all words (after removing punctuation) are the same
            words_no_punct = [w.strip('.,!?;:\"').lower() for w in words]
            if all(w and w == words_no_punct[0] for w in words_no_punct):
                if DEBUG:
                    print(f"  [GARBAGE] Détecté: mots répétés '{clean_text}'")
                return True
        
        # 3️⃣ Si c'est du contenu manifestement irrelevant/caption
        irrelevant_patterns = [
            r'sous-titr',
            r'communaut',
            r'amara',
            r'[a-z]{1,3}\s+(réalis|creat|edit|produc)',
        ]
        for pattern in irrelevant_patterns:
            if re.search(pattern, clean_text.lower()):
                if DEBUG:
                    print(f"  [GARBAGE] Détecté: contenu irrelevant '{clean_text}'")
                return True
        
        return False
    
    def is_fragmented_response(self, user_text):
        """
        Détecte si la réponse est fragmentée/absurde (pas une vraie réponse)
        
        Examples:
        - "Oh, t'as..." - fragment sans sens
        - "Oui avec ce nez" - hallucination avec mot absurde
        - "Pour ce..." - début de phrase inachevée
        
        Args:
            user_text: Texte transcrit par ASR
        
        Returns:
            bool: True si réponse fragmentée/absurde
        """
        if not user_text or not user_text.strip():
            return True
        
        clean_text = user_text.strip().lower()
        
        # 1️⃣ Patterns de réponses fragmentées/inachevées
        fragmented_patterns = [
            r"^oh,?\s+t",               # "Oh, t[as/a]..." ou "Oh t..." (fragment)
            r'^oh,?\s+non',             # "Oh non" (trop court)
            r'pour ce\s+',              # "Pour ce..." (hallucination)
            r'avec ce\s+',              # "Avec ce..." (hallucination)
            r'ce nez',                  # "ce nez" (nonsense)
            r'ce\s+\w+z',               # "ce [word]z" (hallucination patterns)
            r'\.\.\.$',                 # Finit par "..."
            r'^\.+\s*$',                # Juste des points
        ]
        
        for pattern in fragmented_patterns:
            if re.search(pattern, clean_text):
                if DEBUG:
                    print(f"  [FRAGMENTED] Détecté: pattern absurde/fragment '{user_text}'")
                return True
        
        # 2️⃣ Seulement des mots de liaison (pas une vraie réponse)
        fillers = {'et', 'ou', 'mais', 'donc', 'cependant', 'pour', 'par', 'avec', 'sans', 'dans', 'sur', 'à', 'le', 'la', 'un', 'une', 'des', 'de', 'du'}
        words = [w.strip('.,!?;:\"') for w in clean_text.split()]
        word_count = len(words)
        meaningful_words = [w for w in words if w and w not in fillers]
        
        if word_count >= 3 and len(meaningful_words) < 2:
            # 3+ words but mostly fillers = not a real answer
            if DEBUG:
                print(f"  [FRAGMENTED] Détecté: réponse avec que des mots de liaison '{user_text}'")
            return True
        
        return False

    def is_hallucination(self, user_text, confidence, audio_duration_ms):
        """
        Détecte si le texte est une hallucination du modèle ASR
        (très peu d'audio mais haute confiance = suspect)

        Args:
            user_text: Texte transcrit
            confidence: Score confiance [0, 1]
            audio_duration_ms: Durée d'audio enregistré en millisecondes

        Returns:
            bool: True si c'est probablement une hallucination
        """
        # Hallucination = très peu d'audio (<500ms) + très haute confiance (>=0.88)
        # ou audio ultra-court (<200ms) + confiance correcte (>=0.75)
        if audio_duration_ms < 200 and confidence >= 0.75:
            # Audio ultra-court = presque certainement hallucination/bruit
            if DEBUG:
                print(
                    f"  [HALLUCINATION] Détecté: audio ultra-court ({audio_duration_ms:.0f}ms) + conf={confidence:.2f}"
                )
            return True

        if audio_duration_ms < 500 and confidence >= 0.88:
            # Audio court + très haute confiance = suspect (Whisper hallucine)
            if DEBUG:
                print(
                    f"  [HALLUCINATION] Détecté: audio court ({audio_duration_ms:.0f}ms) + très haute conf={confidence:.2f}"
                )
            return True

        return False
    
    def analyze_response(self, user_text, confidence, duration_sec=None, retry_count=1, audio_duration_ms=0):
        """
        Analyse une réponse et détermine si elle est acceptable
        
        Args:
            user_text: Texte transcrit
            confidence: Score confiance ASR [0, 1]
            duration_sec: Durée de silence détecté (optionnel)
            retry_count: Numéro tentative (1 ou 2)
            audio_duration_ms: Durée réelle d'audio enregistré en ms
        
        Returns:
            (is_acceptable, reason): tuple (bool, str)
        """
        
        # 0️⃣ Vérifier si c'est un timeout de silence (pas de parole du tout)
        if user_text == "[SILENCE_TIMEOUT]":
            return False, "silence_timeout"
        
        # 0.3️⃣ Vérifier si c'est une réponse fragmentée/absurde
        if self.is_fragmented_response(user_text):
            return False, "fragmented"
        
        # 0.5️⃣ Vérifier si c'est une hallucination du modèle
        if self.is_hallucination(user_text, confidence, audio_duration_ms):
            return False, "hallucination"
        
        # 1️⃣ Vérifier le silence
        if duration_sec and duration_sec > self.config["silence"]["threshold_secs"]:
            return False, "silence"
        
        # 2️⃣ Vérifier si c'est du garbage (bruit, symboles, patterns étranges)
        if self.is_garbage_text(user_text):
            return False, "garbage"
        
        # 3️⃣ Vérifier la confiance ASR
        if confidence < self.config["confidence"]["threshold"]:
            return False, "confidence"
        
        # 4️⃣ Vérifier la longueur (nombre de mots)
        if not user_text or user_text.strip() == "":
            return False, "length"
        
        word_count = len(user_text.split())
        
        # ⚠️ LOGIQUE SPÉCIALE: Si c'est la 2ème tentative ET réponse COURTE
        # Accepter SEULEMENT si confidence est haute (>= 0.75)
        if word_count < self.config["length"]["min_words"]:
            if retry_count >= self.max_retries:
                # Dernière tentative: accepter réponse courte SEULEMENT si bonne confiance
                if confidence >= self.config["confidence"]["threshold"]:
                    if DEBUG:
                        print(f"  [LENGTH] Réponse courte ({word_count} mots) mais bonne confiance ({confidence:.2f}) + dernière tentative → ACCEPTÉE")
                    return True, "accepted_short"
                else:
                    # Même en dernière tentative, confiance trop basse
                    if DEBUG:
                        print(f"  [LENGTH] Réponse courte + confiance basse ({confidence:.2f}) → REJETÉE")
                    return False, "confidence"
            else:
                # Première tentative: relancer
                return False, "length"
        
        # ✅ Tout bon
        return True, "accepted"
    
    def get_fallback_message(self, reason, retry_count):
        """
        Retourne le message de relance approprié
        
        Args:
            reason: "silence", "silence_timeout", "confidence", "garbage", "hallucination", "fragmented", "incompatible", "length", "accepted_short"
            retry_count: 1 ou 2 (numéro tentative)
        
        Returns:
            str: Message de relance
        """
        
        if reason == "silence" or reason == "silence_timeout":
            if retry_count == 1:
                # First silence: ask if user is there
                return "Êtes-vous encore là? Pouvez-vous répondre SVP?"
            else:
                # Second silence: final check before giving up
                return "Je n'ai toujours pas d'réponse. Êtes-vous toujours là?"
        
        elif reason == "incompatible":
            if retry_count == 1:
                return "Votre réponse ne correspond pas à la question. Répondez précisément à ce qui est demandé, s'il vous plaît."
            else:
                return "Merci de répondre uniquement à la question posée, de façon claire et directe."

        elif reason == "confidence" or reason == "garbage" or reason == "hallucination" or reason == "fragmented":
            # Quality issues: low confidence, garbage, hallucination, or fragmented response
            if retry_count == 1:
                return self.config["confidence"]["first_message"]
            else:
                return self.config["confidence"]["second_message"]
        
        elif reason == "length":
            if retry_count == 1:
                return self.config["length"]["first_message"]
            else:
                return self.config["length"]["second_message"]
        
        elif reason == "accepted_short":
            return "C'est noté. Merci."
        
        return "Pouvez-vous répéter SVP?"
    
    def get_abandon_message(self, reason):
        """Message quand on abandonne une question"""
        return self.config["final_messages"]["abandon_no_response"]
    
    def should_retry(self, retry_count):
        """Retourne True si on peut encore relancer"""
        return retry_count < self.max_retries
    
    def log_decision(self, question_num, reason, retry_count, accepted):
        """Log les décisions fallback"""
        if FALLBACK_DEBUG or DEBUG:
            status = "✅ ACCEPTÉE" if accepted else "❌ REJETÉE"
            print(f"[FALLBACK Q{question_num}] {status} - Raison: {reason}, Tentative: {retry_count}")
