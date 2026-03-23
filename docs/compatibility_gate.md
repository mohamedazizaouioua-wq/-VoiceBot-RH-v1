# Compatibility Gate - Explication Detaillee

## Pourquoi
La confiance ASR seule ne garantit pas que la reponse correspond a la question.
La compatibility gate ajoute un controle semantique par regles, sans LLM.

## Principe
Entree:
- `question_num`
- `question_text`
- `user_text`

Sortie:
- `is_compatible` (bool)
- `score` (0 a 1)
- `reason` (ex: `name_compatible`, `availability_incompatible`)

Seuil actuel:
- `threshold = 0.45`

## Comment le score est calcule
Le score est un cumul de points (heuristiques) puis borne entre `0.0` et `1.0`.

Etapes communes:
1. Normalisation du texte reponse:
- lowercase
- suppression des accents (`disponibilite` = `disponibilité`)
- trim espaces

2. Tokenization:
- regex: `[a-zA-Z']+`
- on travaille sur ces tokens pour compter mots/keywords

3. Calcul score selon `question_num`

4. Clamp:
- `score = max(0.0, min(1.0, score))`

5. Decision:
- `is_compatible = (score >= threshold)`

### Formule Q1 (Nom complet)
Initial: `score = 0.0`

Ajouts:
- `+0.55` si nombre de tokens `>= 2`
- `+0.20` si nombre de tokens `== 1`
- `+0.30` si au moins 2 tokens plausibles de nom (hors mots vides type `je`, `suis`, `nom`, `prenom`)

Penalite:
- `-0.35` si on detecte des mots hors sujet (secteur/poste/disponibilite)

Resultat:
- `name_compatible` si `score >= 0.45`, sinon `name_incompatible`

### Formule Q2 (Secteur + poste)
Initial: `score = 0.0`

Ajouts:
- `+0.20` si au moins 3 tokens
- `+0.35` si presence d'au moins un mot-cle secteur
- `+0.35` si presence d'au moins un mot-cle poste
- `+0.10` si structure personnelle detectee (`je` + `suis` ou `travaille`)

Resultat:
- `sector_role_compatible` si `score >= 0.45`, sinon `sector_role_incompatible`

### Formule Q3 (Disponibilite)
Initial: `score = 0.0`

Ajouts:
- `+0.50` si presence de mots de disponibilite/temps (`jours`, `semaines`, `mois`, `immediatement`, etc.)
- `+0.30` si un nombre est detecte (`\b\d+\b`)
- `+0.15` si verbe de demarrage detecte (`peux`, `peut`, `commencer`)
- `+0.10` si au moins 3 tokens

Resultat:
- `availability_compatible` si `score >= 0.45`, sinon `availability_incompatible`

### Cas fallback (question inconnue)
- `score = 0.55` si 3+ tokens
- `score = 0.25` sinon
- reason: `generic_compatible` ou `generic_incompatible`

## Exemples de calcul rapides
1. Q2: `"je suis stagiaire data science"`
- +0.20 (>=3 tokens)
- +0.35 (mot poste: `stagiaire`)
- +0.35 (mot secteur: `data`)
- +0.10 (`je` + `suis`)
- Score final = `1.00` (borne)

2. Q1: `"je suis stagiaire data science"`
- +0.55 (>=2 tokens)
- +0.00 (pas un vrai nom)
- -0.35 (mots hors sujet)
- Score final = `0.20` -> incompatible

3. Q3: `"dans 2 semaines"`
- +0.50 (mot temps)
- +0.30 (nombre `2`)
- +0.10 (>=3 tokens)
- Score final = `0.90` -> compatible

## Regles par question
### Q1 - Nom complet
Signaux positifs:
- 2+ tokens plausibles de nom

Signaux negatifs:
- vocabulaire metier/secteur/disponibilite (hors sujet)

Reasons:
- `name_compatible`
- `name_incompatible`

### Q2 - Secteur + poste
Signaux positifs:
- mots secteur (informatique, finance, etc.)
- mots poste (stagiaire, developpeur, analyste, ...)

Reasons:
- `sector_role_compatible`
- `sector_role_incompatible`

### Q3 - Disponibilite
Signaux positifs:
- mots de temps (jours, semaines, mois, immediatement)
- presence d'un nombre

Reasons:
- `availability_compatible`
- `availability_incompatible`

## Decision dans le pipeline
1. Fallback gate valide qualite ASR
2. Compatibility gate valide pertinence Q/R
3. Si incompatibilite: rejet + relance avec message specifique

## Limites connues
- Heuristique: peut rater certains synonymes rares.
- Depend du vocabulaire: necessite enrichissement progressif.

## Tuning recommande
- Augmenter seuil a `0.50` si trop permissif.
- Ajouter mots metier selon ton domaine.
- Logger tous les faux positifs/faux negatifs puis ajuster dictionnaires.

## Exemples
- Q2 reponse: "Oh, t'as..." -> `sector_role_incompatible`
- Q3 reponse: "Je peux commencer dans 2 semaines" -> `availability_compatible`
- Q1 reponse: "Je suis stagiaire data science" -> `name_incompatible`
