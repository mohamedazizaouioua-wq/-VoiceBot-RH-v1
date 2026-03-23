import torch
from TTS.api import TTS
import os

device = "cuda" if torch.cuda.is_available() else "cpu"
print(f"Utilisation du périphérique : {device}")

print("Chargement du modèle XTTS (Kokoro)...")
try:
    tts = TTS("tts_models/multilingual/multi-dataset/xtts_v2").to(device)
except Exception as e:
    print(f"Erreur lors du chargement du modèle TTS: {e}")
    print("Vérifiez votre connexion internet et les dépendances.")
    exit()

text_to_say = "Bonjour, ceci est un test avec le modèle Kokoro. La qualité de la voix devrait être très naturelle."

# --- Spécifier le fichier 'speaker_wav' ---
# Le fichier doit être dans le dossier de votre projet.
speaker_wav_path = "mon_echantillon.wav" 

if not os.path.exists(speaker_wav_path):
    print(f"\nERREUR GRAVE : Le fichier speaker_wav '{speaker_wav_path}' est introuvable.")
    print("Veuillez créer un court fichier audio .wav (ex: 5 secondes de votre voix),")
    print("le nommer 'mon_echantillon.wav' et le placer dans le dossier de votre projet 'voicebot-rh'.")
    exit()
# --- FIN DE LA VÉRIFICATION ---

print(f"Génération de l'audio en utilisant la voix de '{speaker_wav_path}'...")
tts.tts_to_file(
    text=text_to_say, 
    file_path="output_kokoro.wav",
    language="fr", # Spécifier la langue française
    speaker_wav=speaker_wav_path # <-- UTILISATION DE LA VARIABLE ICI
)

print("\nFichier 'output_kokoro.wav' créé avec succès ! Vous pouvez l'écouter.")