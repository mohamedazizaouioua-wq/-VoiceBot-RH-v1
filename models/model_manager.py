"""
Model Manager
Gère le chargement centralisé des modèles (lazy-loading avec cache)
"""

from audio.microphone import Microphone
from audio.speaker import Speaker
from vad.silero_vad import SileroVAD
from asr.whisper_asr import WhisperASR
from tts.xtts_engine import XTTSEngine
from llm.ollama_client import OllamaClient
from config import DEBUG


class ModelManager:
    """Gestionnaire centralisé des modèles"""
    
    def __init__(self):
        self.device = "cuda" if self._check_cuda() else "cpu"
        
        # Cache pour les modèles (lazy-loading)
        self._microphone = None
        self._speaker = None
        self._vad = None
        self._asr = None
        self._tts = None
        self._llm = None
        
        if DEBUG:
            print(f"[DEBUG] ModelManager init (device={self.device})")
    
    @staticmethod
    def _check_cuda():
        """Vérifie la disponibilité GPU"""
        try:
            import torch
            return torch.cuda.is_available()
        except:
            return False
    
    # ─────────────────────────────────────────────────────────────────────
    # MICROPHONE
    # ─────────────────────────────────────────────────────────────────────
    def get_microphone(self):
        """Retourne l'instance Microphone (lazy-loaded)"""
        if self._microphone is None:
            if DEBUG:
                print("[DEBUG] Création instance Microphone")
            self._microphone = Microphone()
        return self._microphone
    
    # ─────────────────────────────────────────────────────────────────────
    # SPEAKER
    # ─────────────────────────────────────────────────────────────────────
    def get_speaker(self):
        """Retourne l'instance Speaker (lazy-loaded)"""
        if self._speaker is None:
            if DEBUG:
                print("[DEBUG] Création instance Speaker")
            self._speaker = Speaker()
        return self._speaker
    
    # ─────────────────────────────────────────────────────────────────────
    # VAD
    # ─────────────────────────────────────────────────────────────────────
    def get_vad(self):
        """Retourne l'instance SileroVAD (lazy-loaded)"""
        if self._vad is None:
            if DEBUG:
                print("[DEBUG] Création instance SileroVAD")
            self._vad = SileroVAD(device=self.device)
        return self._vad
    
    # ─────────────────────────────────────────────────────────────────────
    # ASR
    # ─────────────────────────────────────────────────────────────────────
    def get_asr(self):
        """Retourne l'instance WhisperASR (lazy-loaded)"""
        if self._asr is None:
            if DEBUG:
                print("[DEBUG] Création instance WhisperASR")
            self._asr = WhisperASR(device=self.device)
        return self._asr
    
    # ─────────────────────────────────────────────────────────────────────
    # TTS
    # ─────────────────────────────────────────────────────────────────────
    def get_tts(self):
        """Retourne l'instance XTTSEngine (lazy-loaded)"""
        if self._tts is None:
            if DEBUG:
                print("[DEBUG] Création instance XTTSEngine")
            self._tts = XTTSEngine(device=self.device)
        return self._tts
    
    # ─────────────────────────────────────────────────────────────────────
    # LLM
    # ─────────────────────────────────────────────────────────────────────
    def get_llm(self):
        """Retourne l'instance OllamaClient (lazy-loaded)"""
        if self._llm is None:
            if DEBUG:
                print("[DEBUG] Création instance OllamaClient")
            self._llm = OllamaClient()
        return self._llm
    
    # ─────────────────────────────────────────────────────────────────────
    # CLEANUP
    # ─────────────────────────────────────────────────────────────────────
    def cleanup(self):
        """Ferme tous les modèles et ressources"""
        if DEBUG:
            print("[DEBUG] Cleanup ModelManager...")
        
        if self._speaker:
            self._speaker.close()
        if self._microphone:
            self._microphone.close()
