"""
Automatic Speech Recognition (Faster-Whisper)
Transcription parole → texte
"""

import torch
import os
from faster_whisper import WhisperModel
from config import ASR, DEBUG, TEMP_RECORDING_PATH


class WhisperASR:
    """Transcription audio avec Faster-Whisper"""
    
    def __init__(self, device=None):
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.model_size = ASR["model_size"]
        self.compute_type = ASR["compute_type"]
        self.language = ASR["language"]
        
        if DEBUG:
            print(f"[DEBUG] Chargement Faster-Whisper ({self.model_size}, compute_type={self.compute_type}) sur {self.device}...")
        
        try:
            self.model = WhisperModel(
                self.model_size,
                device=self.device,
                compute_type=self.compute_type
            )
            if DEBUG:
                print(f"[DEBUG] Faster-Whisper chargé")
        except Exception as e:
            raise RuntimeError(f"Impossible de charger Faster-Whisper: {e}")
    
    def transcribe(self, audio_file):
        """
        Transcrit un fichier audio
        
        Args:
            audio_file: Chemin du fichier WAV/MP3
        
        Returns:
            (text, language_probability): tuple (transcription, confiance)
        """
        try:
            if not os.path.exists(audio_file):
                raise FileNotFoundError(f"Fichier audio introuvable: {audio_file}")
            
            if DEBUG:
                print(f"[DEBUG] Transcription de {audio_file}...")
            
            segments, info = self.model.transcribe(
                audio_file,
                language=self.language
            )
            
            # Concaténer les segments
            text = " ".join([segment.text for segment in segments]).strip()
            confidence = info.language_probability
            
            if DEBUG:
                print(f"[DEBUG] Transcription OK: {len(text)} chars")
            
            return text, confidence
        
        except Exception as e:
            raise RuntimeError(f"Erreur transcription Whisper: {e}")
