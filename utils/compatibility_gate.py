"""
Compatibility Gate - Valide la pertinence d'une reponse par rapport a la question
Version sans LLM: regles heuristiques + score de compatibilite
"""

import re
import unicodedata

from config import DEBUG


class CompatibilityGate:
    """Valide si une reponse est compatible avec la question posee."""

    def __init__(self):
        self.threshold = 0.45

        self.sector_keywords = {
            "informatique", "it", "data", "finance", "banque", "sante", "education",
            "marketing", "commerce", "industrie", "logistique", "telecom", "rh",
            "ressources", "humaines", "digital", "developpement", "logiciel"
        }

        self.role_keywords = {
            "stagiaire", "developpeur", "ingenieur", "analyste", "consultant", "chef",
            "manager", "technicien", "assistant", "designer", "data scientist",
            "data", "devops", "qa", "fullstack", "backend", "frontend", "product"
        }

        self.availability_keywords = {
            "disponible", "immediatement", "immediate", "demain", "semaine", "semaines",
            "jour", "jours", "mois", "mois", "maintenant", "apres", "debut", "commencer",
            "preavis", "duree", "rapidement", "tout", "suite"
        }

    def _normalize(self, text):
        if not text:
            return ""

        text = text.lower().strip()
        text = unicodedata.normalize("NFKD", text)
        text = "".join(ch for ch in text if not unicodedata.combining(ch))
        return text

    def _tokens(self, text):
        return re.findall(r"[a-zA-Z']+", text)

    def _score_name_question(self, normalized_text):
        tokens = self._tokens(normalized_text)
        score = 0.0

        if len(tokens) >= 2:
            score += 0.55
        elif len(tokens) == 1:
            score += 0.20

        likely_name_tokens = [t for t in tokens if len(t) >= 2 and t not in {"je", "suis", "moi", "nom", "prenom"}]
        if len(likely_name_tokens) >= 2:
            score += 0.30

        forbidden = self.sector_keywords.union(self.role_keywords).union(self.availability_keywords)
        if any(tok in forbidden for tok in tokens):
            score -= 0.35

        score = max(0.0, min(1.0, score))
        return score

    def _score_sector_role_question(self, normalized_text):
        tokens = set(self._tokens(normalized_text))
        score = 0.0

        if len(tokens) >= 3:
            score += 0.20

        if tokens.intersection(self.sector_keywords):
            score += 0.35

        if tokens.intersection(self.role_keywords):
            score += 0.35

        if "je" in tokens and ("suis" in tokens or "travaille" in tokens):
            score += 0.10

        score = max(0.0, min(1.0, score))
        return score

    def _score_availability_question(self, normalized_text):
        tokens = set(self._tokens(normalized_text))
        score = 0.0

        if tokens.intersection(self.availability_keywords):
            score += 0.50

        has_number = bool(re.search(r"\b\d+\b", normalized_text))
        if has_number:
            score += 0.30

        if "peux" in tokens or "peut" in tokens or "commencer" in tokens:
            score += 0.15

        if len(tokens) >= 3:
            score += 0.10

        score = max(0.0, min(1.0, score))
        return score

    def evaluate(self, question_num, question_text, user_text):
        """
        Returns:
            (is_compatible, score, reason)
        """
        normalized = self._normalize(user_text)

        if not normalized or normalized in {"pas de reponse detectee.", "[silence_timeout]"}:
            return False, 0.0, "empty_or_silence"

        if question_num == 1:
            score = self._score_name_question(normalized)
            reason = "name_compatible" if score >= self.threshold else "name_incompatible"
        elif question_num == 2:
            score = self._score_sector_role_question(normalized)
            reason = "sector_role_compatible" if score >= self.threshold else "sector_role_incompatible"
        elif question_num == 3:
            score = self._score_availability_question(normalized)
            reason = "availability_compatible" if score >= self.threshold else "availability_incompatible"
        else:
            # Fallback generic: avoid blocking unknown questions too aggressively
            token_count = len(self._tokens(normalized))
            score = 0.55 if token_count >= 3 else 0.25
            reason = "generic_compatible" if score >= self.threshold else "generic_incompatible"

        is_compatible = score >= self.threshold

        if DEBUG:
            print(
                f"  [COMPAT Q{question_num}] score={score:.2f}, threshold={self.threshold:.2f}, "
                f"status={'OK' if is_compatible else 'KO'}, reason={reason}"
            )

        return is_compatible, float(f"{score:.2f}"), reason
