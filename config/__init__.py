"""
Configuration centralisée pour VoiceBot RH
Tous les paramètres, modèles, chemins et constantes en un endroit
"""

import os
import sys

# ═══════════════════════════════════════════════════════════════════════════
# 🎵 AUDIO CONFIGURATION (PyAudio)
# ═══════════════════════════════════════════════════════════════════════════
AUDIO = {
    "format": "paInt16",           # Format d'échantillons (16-bit)
    "channels": 1,                 # Mono
    "sample_rate": 16000,          # 16 kHz pour parole
    "chunk_size": 512,             # Taille chunks (recommandé Silero VAD @16kHz: 512 samples ≈ 32ms)
}

# ═══════════════════════════════════════════════════════════════════════════
# 🛑 BARGE-IN (Interruption du bot si l'utilisateur parle)
# ═══════════════════════════════════════════════════════════════════════════
BARGE_IN = {
    # Active la détection de parole pendant que le bot parle.
    # Recommandé: utiliser un casque pour éviter que le micro capte la voix du bot.
    "enabled": True,

    # Seuil VAD (probabilité) pour considérer qu'il y a parole.
    "vad_threshold": 0.60,

    # Durée minimale de parole détectée (ms) avant d'interrompre.
    "min_speech_ms": 160,

    # Délai après début du TTS avant d'autoriser l'interruption (ms).
    "warmup_ms": 250,
}

# ═══════════════════════════════════════════════════════════════════════════
# 🎤 VAD CONFIGURATION (Voice Activity Detection - Silero)
# ═══════════════════════════════════════════════════════════════════════════
VAD = {
    "model_name": "silero_vad",
    "repo": "snakers4/silero-vad",
    "silence_threshold_secs": 1.0,  # Secondes silence avant fin détection
}

# ═══════════════════════════════════════════════════════════════════════════
# 🗣️ ASR CONFIGURATION (Speech-to-Text - Faster-Whisper)
# ═══════════════════════════════════════════════════════════════════════════
ASR = {
    "model_size": "small",         # "tiny", "small", "large-v3-turbo"
    "compute_type": "int8",        # Quantification pour GPU 4GB
    "language": "fr",              # Français
}

# ═══════════════════════════════════════════════════════════════════════════
# 🔊 TTS CONFIGURATION (Text-to-Speech - XTTS-v2 Kokoro)
# ═══════════════════════════════════════════════════════════════════════════
TTS = {
    "model_name": "tts_models/multilingual/multi-dataset/xtts_v2",
    "speaker_wav_path": "mon_echantillon.wav",  # À créer avec test_record_speaker.py
    "language": "fr",
    "speed": 1.0,                  # 1.0 = normal, >1.0 plus rapide
}

# ═══════════════════════════════════════════════════════════════════════════
# 🧠 LLM CONFIGURATION (Ollama + Phi-3.5 Mini)
# ═══════════════════════════════════════════════════════════════════════════
LLM = {
    "host": "http://localhost:11434",
    "model_name": "phi3:mini",
    "temperature": 0.0,            # Déterministe (pas créatif)
}

# ═══════════════════════════════════════════════════════════════════════════
# 🎯 ENTRETIEN (Questions RH)
# ═══════════════════════════════════════════════════════════════════════════
INTERVIEW_QUESTIONS = [
    "Bonjour, pour commencer, pourriez-vous s'il vous plaît me donner votre nom complet et votre prénom ?",
    "Merci. Maintenant, quel est votre secteur de travail et quel poste occupez-vous actuellement ?",
    "Très bien. Quelle est votre disponibilité pour commencer un nouveau poste ? Dans combien de jours ou de semaines pourriez-vous commencer ?"
]

# ═══════════════════════════════════════════════════════════════════════════
# 🔧 RUNTIME FLAGS
# ═══════════════════════════════════════════════════════════════════════════
DEBUG = True                       # Afficher infos debug

# ═══════════════════════════════════════════════════════════════════════════
# 📁 PATHS
# ═══════════════════════════════════════════════════════════════════════════
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(PROJECT_ROOT, "data")
TEMP_DIR = os.path.join(PROJECT_ROOT, ".cache")

# Créer dossiers s'ils n'existent pas
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(TEMP_DIR, exist_ok=True)

REPORT_OUTPUT_PATH = os.path.join(DATA_DIR, "rapport_entretien_candidat.json")
TEMP_RECORDING_PATH = os.path.join(TEMP_DIR, "temp_user_recording.wav")
TEMP_TTS_PATH = os.path.join(TEMP_DIR, "temp_robot_response.wav")

# ═══════════════════════════════════════════════════════════════════════════
# 📦 VALIDATION CONFIGS
# ═══════════════════════════════════════════════════════════════════════════
def validate_config():
    """Vérifie que les configs essentielles existent"""
    errors = []
    
    # Vérifier speaker WAV pour TTS
    speaker_path = TTS["speaker_wav_path"]
    if not os.path.exists(speaker_path):
        errors.append(f"❌ TTS speaker_wav manquant: {speaker_path}")
        errors.append(f"   → Créez-le: python test_record_speaker.py")
    
    if errors:
        print("\n".join(errors))
        return False
    return True


# ═══════════════════════════════════════════════════════════════════════════
# 🔄 FALLBACK CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════════
from .fallback_config import FALLBACK_CONFIG

__all__ = [
    'AUDIO', 'VAD', 'ASR', 'TTS', 'LLM', 'INTERVIEW_QUESTIONS', 'DEBUG',
    'PROJECT_ROOT', 'DATA_DIR', 'TEMP_DIR',
    'REPORT_OUTPUT_PATH', 'TEMP_RECORDING_PATH', 'TEMP_TTS_PATH',
    'validate_config', 'FALLBACK_CONFIG', 'BARGE_IN'
]
