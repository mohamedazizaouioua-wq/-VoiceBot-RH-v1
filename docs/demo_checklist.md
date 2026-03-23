# Checklist Démo (J-7) — VoiceBot RH

## Objectif
Assurer une démo fluide (sans surprises) et pouvoir expliquer clairement: pipeline, robustesse (fallback), et roadmap téléphonie.

## Pré-requis techniques
- `Ollama` lancé + modèle téléchargé (ex: `phi3:mini`).
- Fichier voix `mon_echantillon.wav` présent.
- Micro + haut-parleur fonctionnels.

## Scénarios de démo (recommandés)
1) **Happy path**
   - répondre clairement aux 3 questions.
   - montrer le rapport JSON généré dans `data/rapport_entretien_candidat.json`.
2) **Cas bruit / garbage**
   - faire une réponse très courte / bruitée → montrer la relance intelligente.
3) **Cas hors-sujet**
   - répondre “je suis stagiaire data science” à la question du nom → montrer la compatibility gate.
4) **Cas silence**
   - ne rien dire 5s → montrer “Êtes-vous encore là?”.

5) **Cas barge-in (interruption du bot)**
   - commencer à parler pendant que le bot pose la question → le bot coupe son audio et passe en écoute.
   - note: idéalement utiliser un casque pour éviter que le micro capte la voix du bot.

## Points à annoncer dans la démo (valeur)
- Architecture modulaire (micro/VAD/ASR/LLM/TTS).
- Fallback (garbage, hallucination, fragment, silence, confidence).
- Compatibility gate (contrôle sémantique sans LLM).
- Extraction en **un seul appel LLM** + parser JSON robuste.

## Roadmap téléphonie
- Montrer le document `docs/telephony_twilio_pre_mortem.md`.
- Expliquer les contraintes audio (8k μ-law) vs pipeline interne (16k PCM).
- Expliquer comment vous allez gérer la latence + barge-in.
