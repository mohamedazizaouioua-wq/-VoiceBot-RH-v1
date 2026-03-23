"""
Prompts pour LLM
- Extraction stricte pour données candidat
"""

# ═══════════════════════════════════════════════════════════════════════════
# SYSTEM PROMPT: Extraction stricte (AUCUNE discussion)
# ═══════════════════════════════════════════════════════════════════════════
EXTRACTION_SYSTEM_PROMPT = """Tu es un moteur d'extraction JSON strict.
Tu ne fais PAS de discussion.
Tu utilises UNIQUEMENT les réponses candidat fournies.
Tu n'inventes aucune information.
Si une information n'est pas présente explicitement, retourne \"N/A\".
Tu réponds UNIQUEMENT avec un JSON valide, sans texte additionnel."""

# ═══════════════════════════════════════════════════════════════════════════
# EXTRACTION PROMPT: Extraction robuste de données candidat
# ═══════════════════════════════════════════════════════════════════════════
EXTRACTION_PROMPT_TEMPLATE = """Lis les réponses du candidat ci-dessous et extrais un JSON strict.

{interview_text}

INSTRUCTIONS CRITIQUES:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
1) COMPRENDRE ET INTERPRÉTER:
   • RÉPONSE 1 ('QUESTION 1') → EXTRAIRE le nom EXACT du candidat
   • RÉPONSE 2 ('QUESTION 2') → EXTRAIRE secteur ET poste ET expérience
   • RÉPONSE 3 ('QUESTION 3') → EXTRAIRE disponibilité ET convertir en jours

2) CORRIGER LES ERREURS ASR (en gardant l'intention):
   • 'stagiaque' → 'Stagiaire'
   • 'data science' → 'Data Science'
   • 'informatique' → 'Informatique'
   • 'en stage BFE' → ignorer BFE, garder le poste
   • Accents/typos: corriger si obvious

3) CONVERTIR DISPONIBILITÉ EN JOURS:
   • '6 mois' → delai_jours: '180' (6*30)
   • '3 semaines' → delai_jours: '21' (3*7)
   • '2 semaines' → delai_jours: '14'
   • '14 jours' → delai_jours: '14'

4) GÉRER LES VALEURS MANQUANTES:
   • Si INFO ABSENTE → utiliser: "N/A"

5) FORMAT JSON STRICT:
   • 6 CHAMPS EXACTEMENT: nom_complet, secteur, poste_actuel, experience, disponibilite, delai_jours
   • TOUS entre DOUBLE QUOTES
   • AUCUNE clé supplémentaire
   • Répondre UNIQUEMENT le JSON (pas de markdown)

6) CONTRAINTE ANTI-HALLUCINATION:
   • Interdiction d'utiliser le contexte système conversationnel
   • Si incertain → "N/A"
"""
