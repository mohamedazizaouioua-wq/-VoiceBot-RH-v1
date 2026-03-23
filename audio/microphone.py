"""
Microphone I/O
Capture audio du microphone avec PyAudio
"""

import pyaudio
import numpy as np
from config import AUDIO, DEBUG


class Microphone:
    """Gère la capture audio du microphone"""
    
    def __init__(self):
        self.p = pyaudio.PyAudio()
        self.stream = None
        self.format = getattr(pyaudio, AUDIO["format"])
        self.channels = AUDIO["channels"]
        self.sample_rate = AUDIO["sample_rate"]
        self.chunk_size = AUDIO["chunk_size"]
        
        if DEBUG:
            print(f"[DEBUG] Microphone init: {self.sample_rate}Hz, {self.channels}ch, chunk={self.chunk_size}")
    
    def open(self):
        """Ouvre le flux d'entrée (microphone)"""
        try:
            self.stream = self.p.open(
                format=self.format,
                channels=self.channels,
                rate=self.sample_rate,
                input=True,
                frames_per_buffer=self.chunk_size
            )
            if DEBUG:
                print("[DEBUG] Flux microphone ouvert")
        except Exception as e:
            raise RuntimeError(f"Impossible d'ouvrir le flux microphone: {e}")
    
    def close(self):
        """Ferme le flux d'entrée"""
        if self.stream:
            try:
                self.stream.stop_stream()
                self.stream.close()
                if DEBUG:
                    print("[DEBUG] Flux microphone fermé")
            except Exception as e:
                print(f"Avertissement: Erreur fermeture microphone: {e}")
    
    def read_chunk(self):
        """Lit un chunk audio du microphone"""
        if not self.stream:
            raise RuntimeError("Flux microphone pas ouvert. Appelez open() d'abord.")
        
        try:
            audio_chunk = self.stream.read(self.chunk_size, exception_on_overflow=False)
            # Convertir en tensor numpy (int16)
            audio_int16 = np.frombuffer(audio_chunk, dtype=np.int16)
            return audio_chunk, audio_int16
        except Exception as e:
            raise IOError(f"Erreur lecture microphone: {e}")
    
    def __del__(self):
        """S'assure que le flux est ferme"""
        self.close()
        if self.p:
            try:
                self.p.terminate()
            except:
                pass
