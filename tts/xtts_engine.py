"""
Text-to-Speech (XTTS-v2 Kokoro)
Synthèse texte → audio avec clonage de voix
"""

import torch
import os
from TTS.api import TTS
from config import TTS as TTS_CONFIG, DEBUG, TEMP_TTS_PATH
from utils.text_utils import add_punctuation
from utils.audio_utils import ensure_wav_format


class XTTSEngine:
    """Synthèse vocale avec XTTS-v2 (Kokoro)"""
    
    def __init__(self, device=None):
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.model_name = TTS_CONFIG["model_name"]
        self.language = TTS_CONFIG["language"]
        self.speaker_wav_path = TTS_CONFIG["speaker_wav_path"]
        self.speed = TTS_CONFIG["speed"]
        
        # Vérifier que le speaker WAV existe
        if not os.path.exists(self.speaker_wav_path):
            raise FileNotFoundError(
                f"Le fichier speaker_wav '{self.speaker_wav_path}' est introuvable.\n"
                f"Créez-le: python test_record_speaker.py"
            )
        
        if DEBUG:
            print(f"[DEBUG] Chargement TTS ({self.model_name}) sur {self.device}...")
        
        try:
            self.tts = TTS(self.model_name).to(self.device)
            if DEBUG:
                print(f"[DEBUG] TTS XTTS-v2 chargé")
        except Exception as e:
            raise RuntimeError(f"Impossible de charger TTS: {e}")
    
    def synthesize(self, text, output_file=TEMP_TTS_PATH):
        """
        Synthétise un texte en audio WAV
        
        Args:
            text: Texte à synthétiser
            output_file: Chemin du fichier WAV de sortie
        
        Returns:
            output_file: Chemin du fichier généré
        """
        try:
            # Améliorer ponctuation
            text_improved = add_punctuation(text)
            
            if DEBUG:
                print(f"[DEBUG] Synthèse TTS: '{text_improved}'")
            
            # Générer audio
            self.tts.tts_to_file(
                text=text_improved,
                file_path=output_file,
                language=self.language,
                speaker_wav=self.speaker_wav_path,
                speed=self.speed
            )
            
            # Fixer le format WAV (16kHz, mono)
            ensure_wav_format(output_file, debug=DEBUG)
            
            if DEBUG:
                print(f"[DEBUG] WAV généré: {output_file}")
            
            return output_file
        
        except Exception as e:
            raise RuntimeError(f"Erreur synthèse TTS: {e}")
