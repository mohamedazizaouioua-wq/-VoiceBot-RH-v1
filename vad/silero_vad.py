"""
Voice Activity Detection (Silero VAD)
Détection de parole en temps réel
"""

import torch
import numpy as np
from config import AUDIO, VAD, DEBUG


class SileroVAD:
    """Détection de parole avec Silero VAD"""
    
    def __init__(self, device=None):
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.sample_rate = AUDIO["sample_rate"]
        
        if DEBUG:
            print(f"[DEBUG] Chargement Silero VAD sur {self.device}...")
        
        # Charger le modèle
        self.model, self.utils = torch.hub.load(
            repo_or_dir=VAD["repo"],
            model=VAD["model_name"],
            force_reload=False
        )
        self.model = self.model.to(self.device)
        
        if DEBUG:
            print(f"[DEBUG] Silero VAD chargé")
    
    def get_speech_probability(self, audio_chunk_int16):
        """
        Retourne la probabilité que le chunk contienne de la parole
        
        Args:
            audio_chunk_int16: np.array int16 du chunk audio
        
        Returns:
            float: probabilité [0, 1]
        """
        try:
            # Normaliser à [-1, 1]
            audio_float32 = torch.from_numpy(audio_chunk_int16.copy()).float() / 32768.0
            audio_float32 = audio_float32.to(self.device)
            
            # Inférence
            speech_prob = self.model(audio_float32, self.sample_rate).item()
            return speech_prob
        
        except Exception as e:
            print(f"Erreur VAD: {e}")
            return 0.0
    
    def visualize_probability(self, prob, bar_length=35):
        """Crée une barre visuelle de la probabilité"""
        filled = int(bar_length * prob)
        bar = "█" * filled + "░" * (bar_length - filled)
        return f"[{bar}] {prob*100:.1f}%"
