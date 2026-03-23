"""
Réenregistr un bon sample de voix pour le clonage TTS Kokoro
Capture 5-10 secondes de votre voix à haute qualité
"""

import pyaudio
import wave
import numpy as np

FORMAT = pyaudio.paInt16
CHANNELS = 1
SAMPLE_RATE = 16000
CHUNK_SIZE = 1024
RECORD_SECONDS = 10

print("="*80)
print("ENREGISTREMENT SAMPLE VOIX POUR KOKORO TTS")
print("="*80)
print("\n📋 INSTRUCTIONS:")
print("  1. Appuyez sur ENTRÉE")
print("  2. PARLEZ CLAIREMENT pendant 5-10 secondes")
print("     Dites par exemple: 'Bonjour, mon nom est Jean. Je suis développeur web.'")
print("  3. Appuyez sur ENTRÉE pour arrêter")
print("\n✓ Important: Parlez FORT et CLAIREMENT (microphone près de la bouche)\n")

input("→ Prêt? Appuyez sur ENTRÉE pour démarrer...")

p = pyaudio.PyAudio()
stream = p.open(format=FORMAT,
                channels=CHANNELS,
                rate=SAMPLE_RATE,
                input=True,
                frames_per_buffer=CHUNK_SIZE)

print("\n[ENREGISTREMENT EN COURS]")
print("Parlez maintenant...\n")

frames = []
try:
    for i in range(0, int(SAMPLE_RATE / CHUNK_SIZE * RECORD_SECONDS)):
        data = stream.read(CHUNK_SIZE)
        frames.append(data)
        # Afficher barre de progression
        progress = (i + 1) / (SAMPLE_RATE / CHUNK_SIZE * RECORD_SECONDS)
        bar = "█" * int(30 * progress) + "░" * (30 - int(30 * progress))
        print(f"[{bar}] {int(progress * 100)}%", end="\r")

except KeyboardInterrupt:
    print("\n(Arrêt anticipé)")

stream.stop_stream()
stream.close()
p.terminate()

print("\n[SAUVEGARDE]", end="")

# Sauvegarder
wav_filename = "mon_echantillon.wav"
with wave.open(wav_filename, 'wb') as wf:
    wf.setnchannels(CHANNELS)
    wf.setsampwidth(p.get_sample_size(FORMAT))
    wf.setframerate(SAMPLE_RATE)
    wf.writeframes(b''.join(frames))

print(" ✓")

# Vérifier la qualité
audio_data = np.frombuffer(b''.join(frames), dtype=np.int16)
audio_normalized = audio_data.astype(float) / 32768.0
rms = np.sqrt(np.mean(audio_normalized ** 2))
duration = len(audio_data) / SAMPLE_RATE

print(f"\n✓ Enregistrement sauvegardé: {wav_filename}")
print(f"  Durée: {duration:.1f} sec")
print(f"  Volume (RMS): {rms:.4f}")

if rms < 0.05:
    print(f"  ⚠ Attention: Volume faible. Réenregistrez plus fort!")
elif rms > 0.3:
    print(f"  ⚠ Attention: Son distordu. Réenregistrez moins fort!")
else:
    print(f"  ✓ Volume OK")

print("\n" + "="*80)
print("Vous pouvez maintenant lancer: python voicebot_realtime_orchestrator.py")
print("="*80 + "\n")
