"""
Speaker I/O
Synthèse et lecture audio sur le haut-parleur
"""

import pyaudio
import wave
import os
from config import AUDIO, TEMP_TTS_PATH, DEBUG
from utils.audio_utils import ensure_wav_format
from utils.text_utils import add_punctuation


class Speaker:
    """Gère la lecture audio sur le haut-parleur"""
    
    def __init__(self):
        self.p = pyaudio.PyAudio()
        self.stream = None
        self.format = getattr(pyaudio, AUDIO["format"])
        self.channels = AUDIO["channels"]
        self.sample_rate = AUDIO["sample_rate"]
        self.chunk_size = AUDIO["chunk_size"]
        
        if DEBUG:
            print(f"[DEBUG] Speaker init: {self.sample_rate}Hz, {self.channels}ch")
    
    def open(self):
        """Ouvre le flux de sortie (haut-parleur)"""
        try:
            self.stream = self.p.open(
                format=self.format,
                channels=self.channels,
                rate=self.sample_rate,
                output=True,
                frames_per_buffer=self.chunk_size
            )
            if DEBUG:
                print("[DEBUG] Flux haut-parleur ouvert")
        except Exception as e:
            raise RuntimeError(f"Impossible d'ouvrir le flux haut-parleur: {e}")
    
    def close(self):
        """Ferme le flux de sortie"""
        if self.stream:
            try:
                self.stream.stop_stream()
                self.stream.close()
                if DEBUG:
                    print("[DEBUG] Flux haut-parleur fermé")
            except Exception as e:
                print(f"Avertissement: Erreur fermeture haut-parleur: {e}")
    
    def play_audio_file(self, wav_file, stop_event=None):
        """Joue un fichier WAV sur le haut-parleur.

        Args:
            wav_file: Chemin du fichier WAV.
            stop_event: threading.Event optionnel. Si défini et `is_set()`, la lecture s'arrête.
        """
        if not self.stream:
            raise RuntimeError("Flux haut-parleur pas ouvert. Appelez open() d'abord.")
        
        try:
            wf = wave.open(wav_file, 'rb')
            
            if DEBUG:
                frame_rate = wf.getframerate()
                n_frames = wf.getnframes()
                print(f"[DEBUG] Lecture audio: {n_frames} frames @ {frame_rate}Hz")
            
            data = wf.readframes(self.chunk_size)
            while data:
                if stop_event is not None and stop_event.is_set():
                    if DEBUG:
                        print("[DEBUG] Lecture audio interrompue (stop_event)")
                    break
                self.stream.write(data)
                data = wf.readframes(self.chunk_size)
            
            wf.close()
            
            if DEBUG:
                print("[DEBUG] Lecture audio terminée")
        
        except Exception as e:
            raise IOError(f"Erreur lecture fichier audio: {e}")
    
    def __del__(self):
        """S'assure que le flux est fermé"""
        self.close()
        if self.p:
            try:
                self.p.terminate()
            except:
                pass
