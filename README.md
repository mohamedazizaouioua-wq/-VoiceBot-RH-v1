# 🎙️ VoiceBot RH - Entretien Vocal Temps Réel

Architecture modulaire et maintenable pour un assistant RH vocal utilisant le pipeline: **Micro → VAD → ASR → LLM → TTS → Speaker**

## 📁 Structure du Projet

```
voicebot-rh/
├── main.py                           # 🎬 Point d'entrée
├── orchestrator.py                   # 🔄 Orchestrateur principal
├── config.py                         # ⚙️ Configuration centralisée
├── requirements.txt                  # 📦 Dépendances
├── README.md                         # 📖 Cette documentation
│
├── audio/                            # 🎙️ Audio I/O
│   ├── microphone.py                # Capture micro
│   ├── speaker.py                   # Lecture haut-parleur
│   └── config.py                    # Config PyAudio
│
├── vad/                              # 🎤 Voice Activity Detection
│   └── silero_vad.py                # Silero VAD model
│
├── asr/                              # 🗣️ Speech-to-Text
│   └── whisper_asr.py               # Faster-Whisper
│
├── tts/                              # 🔊 Text-to-Speech
│   └── xtts_engine.py               # XTTS-v2 Kokoro
│
├── llm/                              # 🧠 LLM & Extraction
│   ├── ollama_client.py             # Client Ollama
│   ├── extraction.py                # Parser JSON robuste
│   └── prompts.py                   # Prompts LLM
│
├── utils/                            # 🛠️ Utilities
│   ├── text_utils.py                # add_punctuation()
│   ├── audio_utils.py               # ensure_wav_format()
│   └── logging_utils.py             # setup_logger()
│
├── models/                           # 🤖 Model Manager
│   └── model_manager.py             # Lazy-loading modèles
│
├── tests/                            # ✅ Tests unitaires
│   └── test_modules.py              # Pytest suite
│
├── data/                             # 📁 Outputs
│   └── rapport_entretien_candidat.json
│
└── venv/                             # Python env
```

## 🚀 Démarrage Rapide

### 1. Setup initial

```bash
# Activer virtual env
python -m venv venv
./venv/Scripts/Activate.ps1        # Windows
source venv/bin/activate            # Linux/Mac

# Installer dépendances
pip install -r requirements.txt
```

### 2. Tester les composants

```bash
# ✓ Ollama + LLM disponible?
python test_llm.py

# ✓ Créer sample voix TTS
python test_record_speaker.py       # Génère mon_echantillon.wav

# ✓ TTS fonctionne?
python test_tts.py
```

### 3. Lancer la démo

```bash
python main.py
```

## 📋 Architecture Détaillée

### `config.py` - Configuration Centralisée

Tous les paramètres en un endroit:
- `AUDIO`: Format PyAudio, sample rate, chunk size
- `VAD`: Silero VAD configuration
- `ASR`: Faster-Whisper (modèle, langue)
- `TTS`: XTTS-v2 Kokoro (voix speaker)
- `LLM`: Ollama host, modèle (phi3:mini)
- `INTERVIEW_QUESTIONS`: Questions RH
- `DEBUG`: Flag pour messages debug

### `audio/` - I/O Audio

- **microphone.py**: Capture audio, gestion flux PyAudio
- **speaker.py**: Lecture audio, streaming WAV
- **config.py**: Config audio (format, device info)

### `vad/` - Voice Activity Detection

- **silero_vad.py**: Détection parole temps réel
  - Charge modèle Silero VAD
  - Inférence sur chunks audio
  - Probabilité [0, 1] de parole

### `asr/` - Automatic Speech Recognition

- **whisper_asr.py**: Transcription audio → texte
  - Faster-Whisper (petit modèle pour 4GB VRAM)
  - Langage: Français
  - Retourne: (transcription, confiance)

### `tts/` - Text-to-Speech

- **xtts_engine.py**: Synthèse texte → audio
  - XTTS-v2 (Kokoro)
  - Clonage voix (speaker_wav)
  - Ponctuation intelligente
  - Fix format WAV (16kHz, mono)

### `llm/` - LLM & Extraction

- **ollama_client.py**: Client Ollama
  - Chat conversationnel (avec historique)
  - Extraction JSON (mode spécial)
  - Persona VoiceBot RH

- **extraction.py**: Parser JSON robuste (3 niveaux)
  - Niveau 1: `json.loads()` direct
  - Niveau 2: Regex fix (": N/A" → ": "N/A"")
  - Niveau 3: Fallback parser manuel
  - Télécharge Q+R, extraction UNE FOIS

- **prompts.py**: Prompts LLM
  - System prompt (persona)
  - Extraction prompt (template)

### `models/` - Model Manager

- **model_manager.py**: Gestion centralisée
  - Lazy-loading (charge que si nécessaire)
  - Cache modèles en mémoire
  - Device detection (CUDA/CPU)
  - Cleanup ressources

### `orchestrator.py` - Pipeline Principal

Orchestre le flux:
1. **_listen_and_transcribe()**: Micro → VAD → ASR
   - Écoute micro
   - Détecte fin parole (VAD)
   - Transcrit (ASR, Whisper)

2. **_speak(text)**: ASR → TTS → Speaker
   - Synthétise TTS
   - Joue audio

3. **run_interview()**: Pipeline complet
   - Pose questions
   - Écoute réponses
   - Extraction données
   - Génération rapport JSON

### `utils/` - Utilities

- **text_utils.py**: add_punctuation() - ponctuation intelligente
- **audio_utils.py**: ensure_wav_format() - conversion WAV 16kHz/mono
- **logging_utils.py**: setup_logger() - logging cohérent

### `main.py` - Entry Point

Script de lancement:
- Valide config
- Lance orchestrateur
- Gère erreurs/cleanup
- Exit code propre

## 🔧 Configuration

Modifier `config.py` pour ajuster:

```python
# Taille modèle Whisper (compromise vitesse/qualité)
ASR["model_size"] = "small"     # "tiny", "small", "large-v3-turbo"

# Ollama
LLM["host"] = "http://localhost:11434"
LLM["model_name"] = "phi3:mini"  # ou "mistral", "neural-chat", etc

# TTS
TTS["speaker_wav_path"] = "mon_echantillon.wav"
TTS["speed"] = 1.0              # 1.0 = normal

# Debug
DEBUG = True                     # Affiche messages debug
```

## 🧪 Tests

```bash
# Lancer tests
pytest tests/ -v

# Tests lents (modèles)
pytest tests/ -v -m "not slow"

# Couverture
pytest tests/ --cov=. --cov-report=html
```

## 📊 Output - Rapport JSON

`data/rapport_entretien_candidat.json`:

```json
{
  "session": {
    "timestamp_debut": "2026-03-06 14:30:00",
    "duree_entretien_sec": 45.23
  },
  "candidat": {
    "nom_complet": "Jean Dupont",
    "secteur": "Informatique",
    "poste_actuel": "Développeur JavaScript",
    "experience": "2 ans",
    "disponibilite": "2 semaines",
    "delai_jours": "14"
  },
  "metriques": {
    "asr_confidence_moyenne": 0.98,
    "extraction_success": true
  },
  "interview_data": [...],
  "conversation_history": [...]
}
```

## 🔌 Dépendances Principales

| Module | Rôle | GPU |
|--------|------|-----|
| `faster-whisper` | ASR (Whisper) | Optionnel |
| `silero-vad` | VAD (Voice Detection) | Optionnel |
| `TTS` (xtts) | TTS (Kokoro) | ✅ Oui |
| `ollama` | LLM Client | ✅ Oui (via serveur) |
| `pyaudio` | Audio I/O | ✗ CPU |
| `torch` | Framework ML | ✅ Oui |

## 💡 Tips & Troubleshooting

### Problème: TTS sonne robotique
☑️ **Solution**: Module `ensure_wav_format()` vérifie et corrige 16kHz/mono/16bit

### Problème: VAD ne détecte pas la parole
- Augmentez le seuil: `speech_prob > 0.3` → `speech_prob > 0.2`
- Vérifiez microphone: `python audio/config.py`
- Parlez plus fort/près du micro

### Problème: Extraction JSON échoue
- Parser robuste avec 3 niveaux de fallback
- Messages debug: activez `DEBUG = True`
- Vérifiez format Ollama response

### Problème: GPU out of memory
- Réduisez taille Whisper: `"small"` → `"tiny"`
- Compute type: `"int8"` (déjà optimisé)
- Utilisez CPU si nécessaire

## 🔒 Sécurité / Production

Pour production:
1. Déplacer secrets en `.env`:
   ```python
   from dotenv import load_dotenv
   OLLAMA_HOST = os.getenv("OLLAMA_HOST")
   ```

2. Ajouter validation inputs + rate limiting

3. Logs vs stdout:
   ```python
   logger = setup_logger("voicebot")
   logger.info("Entretien lancé")
   ```

4. Gérer exceptions + timeouts

## 📞 Support

Pour debugging:
- Activez `DEBUG = True` dans config.py
- Vérifiez les logs des serveurs:
  - Ollama: `ollama logs` (si supporté)
  - PyAudio: `python audio/config.py`

---

**Créé**: 2026-03-06  
**Version**: 1.0 (Architecture modulaire)  
**License**: MIT
