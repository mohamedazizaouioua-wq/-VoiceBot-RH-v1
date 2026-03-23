# Téléphonie (Twilio) — Pré‑mortem & problèmes possibles

Ce document liste **les problèmes probables** quand on branche VoiceBot RH à la téléphonie (Twilio) et **les mitigations** à prévoir avant d’implémenter.

## 1) Contexte: ce que Twilio impose typiquement

Selon le mode d’intégration, Twilio Voice impose des contraintes audio proches de la téléphonie classique:

- **Sample rate**: souvent **8 kHz** (téléphonie PSTN) vs votre pipeline actuel en **16 kHz**.
- **Codec**: souvent **G.711 μ-law (PCMU)** (et/ou A-law selon régions).
- **Trames**: audio livré par “frames” temps réel (souvent **~20 ms** par frame).
- **Transport**: webhooks HTTP pour le contrôle d’appel + éventuellement **WebSocket** pour le media (ex: *Media Streams*).

Votre code actuel est optimisé “local machine”: micro PyAudio → WAV 16 kHz → Faster‑Whisper → TTS → speaker.

## 2) Incompatibilités directes avec votre pipeline actuel

### 2.1 Sample rate / codec mismatch
- **Problème**: votre VAD/ASR travaille en 16 kHz PCM16. Twilio fournit souvent du **8 kHz μ-law**.
- **Conséquence**: VAD instable, Whisper moins bon, “hallucinations”, faux silences.
- **Mitigation**:
  - Décoder μ‑law → PCM16.
  - Resampler **8 kHz → 16 kHz** avant VAD/ASR.
  - Standardiser le format interne: *mono, PCM16, 16 kHz*.

### 2.2 Chunking (taille de frames) & buffers
- **Problème**: Twilio pousse des frames petites et régulières (≈20ms). Votre pipeline “coupe” par `chunk_size=512` à 16 kHz (≈32ms) et fait une segmentation par “silence > 1s”.
- **Conséquence**: la segmentation d’énoncés devient sensible aux micro‑pauses/jitter réseau.
- **Mitigation**:
  - Introduire une couche **buffer/jitter**: accumuler 200–500ms avant VAD (fenêtres glissantes).
  - Garder une **horloge** (timestamps) + compte d’échantillons (pas uniquement “nombre de chunks”).

### 2.3 Retour audio (bot → appelant)
- **Problème**: selon la fonctionnalité utilisée, le streaming est parfois **unidirectionnel** (caller → votre WebSocket). Le retour audio peut nécessiter:
  - `<Say>` (TTS Twilio), ou
  - `<Play>` (audio hébergé en HTTP), ou
  - une option de media **bidirectionnel** si disponible/activée sur le compte.
- **Mitigation**:
  - Décider très tôt le *mode*: (A) bot parle via Twilio `<Say>` (simple) ou (B) bot parle avec votre XTTS (plus naturel) mais nécessite un chemin retour (hébergement + latence) ou bidirectionnel.

## 3) Risques temps réel (latence, barge‑in, écho)

### 3.1 Latence bout‑en‑bout
Chaîne typique:
- Réseau PSTN → Twilio → WebSocket → decode/resample → VAD → ASR → LLM → TTS → retour audio.

- **Problème**: votre ASR est déclenché **après fin de parole** (silence 1s). Sur téléphone, cela donne vite des réponses “lentes”.
- **Mitigation**:
  - Réduire la condition de fin de parole (ex: 400–700ms) en téléphonie.
  - Envisager un ASR **streaming** (transcripts partiels) si la démo le nécessite.

### 3.2 Barge‑in (l’utilisateur coupe le bot)
- **Problème**: si le bot parle et l’utilisateur ré‑intervient, il faut **interrompre** la lecture TTS, sinon on capture de l’écho.
- **Mitigation**:
  - Détecter parole pendant TTS (VAD sur flux entrant) → **stop playback**.
  - Gérer un état `speaking/listening` par session.

### 3.3 Écho / double‑talk
- **Problème**: sur téléphone, la voix du bot peut revenir en entrée (haut‑parleur → micro), générant de la transcription du bot.
- **Mitigation**:
  - Barge‑in + “ducking” (baisser volume) + seuil VAD adapté.
  - Option avancée: AEC (echo cancellation) si vous contrôlez les endpoints (moins vrai en PSTN).

## 4) Robustesse réseau et flux

### 4.1 Jitter / frames perdues / désordre
- **Problème**: WebSocket peut avoir retards, bursts, pertes; le signal audio devient discontinu.
- **Mitigation**:
  - Buffer jitter (petite file), détection de trous, métriques.
  - Dégrader proprement: si trous > X ms, relancer/poser une question.

### 4.2 Backpressure
- **Problème**: si ASR/LLM ralentit, les frames entrantes s’accumulent → mémoire/latence.
- **Mitigation**:
  - Pipeline asynchrone avec files bornées.
  - Stratégie: drop audio ancien vs “pause reading”.

## 5) Qualité audio téléphonique (bruit, DTMF, volumes)

- **Band‑limiting**: 300–3400 Hz → compréhension plus faible.
- **Niveaux**: clipping/saturation, volume faible.
- **DTMF**: touches du clavier (beeps) perturbent le VAD/ASR.

Mitigations:
- Normalisation/AGC léger, filtre passe‑bande simple, détection DTMF si nécessaire.
- Ajuster les seuils VAD et les heuristiques “garbage”.

## 6) Sécurité / conformité / exploitation

### 6.1 Validation des webhooks
- **Problème**: endpoints Twilio exposés → risques d’appels non autorisés.
- **Mitigation**: vérifier la **signature Twilio** (HMAC) sur chaque webhook.

### 6.2 Données RH / PII
- **Problème**: on manipule nom, expérience, disponibilité (données personnelles).
- **Mitigation**:
  - Minimiser stockage audio.
  - Chiffrer logs/rapports au repos si besoin.
  - Clarifier la politique RGPD (durée de conservation, consentement).

### 6.3 Observabilité
- **Problème**: sans métriques (RTT, latence ASR/LLM/TTS, frames reçues), debug impossible.
- **Mitigation**: log structuré par `call_sid/session_id`, métriques temps par étape.

## 7) Points spécifiques à corriger dans l’architecture actuelle avant téléphonie

- **Fichiers temporaires globaux**: `TEMP_RECORDING_PATH` / `TEMP_TTS_PATH` ne passent pas en multi‑session (appels simultanés). Prévoir `session_id` → chemins uniques.
- **Confiance ASR**: `language_probability` n’est pas une confiance transcription. En téléphonie (audio dégradé), ça peut fausser le fallback.
- **Abstraction I/O**: prévoir une interface `AudioInput`/`AudioOutput` pour réutiliser le pipeline avec `Microphone/Speaker` OU `TelephonyStream`.

## 8) Checklist “avant d’implémenter Twilio”

- Décider le **mode bot→caller**: `<Say>` vs audio custom (XTTS).
- Valider un **format interne** unique (PCM16 16 kHz).
- Écrire un petit “adapter”:
  - decode μ‑law → PCM16
  - resample 8k → 16k
  - buffer 200–500ms
- Définir la stratégie de segmentation (silence, VAD, timeouts) dédiée téléphonie.
- Ajouter `session_id/call_sid` partout (logs, temp files, LLM history).
