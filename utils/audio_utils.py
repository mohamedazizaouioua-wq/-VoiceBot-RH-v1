"""
Utilities pour audio: conversion WAV, vérification format
"""

import wave
import os
import numpy as np

try:
    import librosa
    import soundfile as sf
    LIBROSA_AVAILABLE = True
except ImportError:
    LIBROSA_AVAILABLE = False


def ensure_wav_format(wav_file, expected_sr=16000, expected_channels=1, debug=False):
    """
    Vérifie et corrige le format WAV
    TTS génère parfois à un sample rate différent, ce qui cause du robotisme
    
    Args:
        wav_file: Chemin du fichier WAV
        expected_sr: Sample rate attendu (défaut 16000)
        expected_channels: Nombre de canaux attendus (défaut 1 = mono)
        debug: Afficher messages debug
    
    Returns:
        Chemin du fichier WAV (original ou converti)
    """
    try:
        with wave.open(wav_file, 'rb') as w:
            sr = w.getframerate()
            channels = w.getnchannels()
            
            # Si format correct, pas de conversion
            if sr == expected_sr and channels == expected_channels:
                if debug:
                    print(f"[DEBUG] Format WAV OK: {sr}Hz, {channels} canal(s)")
                return wav_file
            
            # Format incorrect → convertir
            if debug:
                print(f"[DEBUG] Format WAV incorrect: {sr}Hz/{channels}ch → Conversion en {expected_sr}Hz/mono")
            
            if not LIBROSA_AVAILABLE:
                if debug:
                    print(f"[DEBUG] ⚠️  librosa/soundfile manquants - pas de conversion possible")
                print("       Installez: pip install librosa soundfile")
                return wav_file
            
            # Charger avec librosa
            audio, _ = librosa.load(wav_file, sr=expected_sr, mono=True)
            
            # Réécrire le même fichier avec le bon format
            sf.write(wav_file, audio, expected_sr, subtype='PCM_16')
            
            if debug:
                print(f"[DEBUG] WAV converti avec succès: {wav_file}")
            
            return wav_file
    
    except Exception as e:
        if debug:
            print(f"[DEBUG] Erreur conversion WAV: {e}")
        return wav_file
