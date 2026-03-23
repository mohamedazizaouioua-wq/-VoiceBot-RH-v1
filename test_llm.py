import ollama
import sys
import os

# --- Configuration du client Ollama ---
ollama_host = 'http://localhost:11434'
client = ollama.Client(host=ollama_host)
model_name = "phi3:mini" # Le modèle spécifique choisi pour la démo

# --- Vérification que le serveur Ollama est accessible (nouvelle méthode) ---
print(f"Tentative de connexion à Ollama sur {ollama_host} et test du modèle '{model_name}'...")
try:
    # On essaie d'interroger le modèle directement avec une petite question de test.
    # Si le serveur n'est pas lancé ou le modèle pas téléchargé, cette requête échouera.
    test_response = client.chat(
        model=model_name,
        messages=[{'role': 'user', 'content': 'Salut'}],
        stream=False, # Pas besoin de streaming pour un simple test
        options={'temperature': 0.0} # Pour une réponse rapide et déterministe
    )
    print(f"Connexion réussie à Ollama et modèle '{model_name}' répond bien.")

except ollama.ResponseError as e:
    print(f"Erreur : Impossible de se connecter au serveur Ollama sur {ollama_host} OU le modèle '{model_name}' n'est pas prêt.")
    print("1. Assurez-vous que le logiciel Ollama est bien lancé en arrière-plan (vérifiez http://localhost:11434).")
    print(f"2. Assurez-vous que le modèle '{model_name}' est téléchargé et prêt (`ollama run {model_name}`).")
    print(f"Détail de l'erreur : {e}")
    sys.exit(1)
except Exception as e:
    print(f"Une erreur inattendue est survenue lors de la connexion à Ollama: {e}")
    sys.exit(1)


# --- Définition de la persona pour le VoiceBot RH (Prompt Engineering) ---
system_prompt = """Tu es un VoiceBot RH amical, professionnel et bienveillant. 
Ton rôle est de pré-qualifier des candidats pour un poste de développeur web junior. 
Tu dois poser des questions claires, écouter attentivement et rester neutre.
Si une question n'est pas comprise, tu dois demander de reformuler.
Tu ne dois jamais inventer d'informations ni donner de conseils.
Réponds en français. Commence toujours par une phrase de bienvenue simple avant de poser ta question."""

# --- Exemple de question du candidat (qui viendrait de l'ASR) ---
user_question_from_asr = "Bonjour, je m'appelle Alice et je suis intéressée par le poste de développeur web."

print(f"\nQuestion du candidat (venant de l'ASR) : '{user_question_from_asr}'")

# --- Requête au LLM pour générer une réponse ---
print("Génération de la réponse du VoiceBot...")
response_llm = client.chat(
    model=model_name,
    messages=[
        {'role': 'system', 'content': system_prompt},
        {'role': 'user', 'content': user_question_from_asr}
    ]
)

# Récupérer la réponse textuelle du LLM
llm_text_response = response_llm['message']['content']
print(f"\nRéponse du VoiceBot (LLM) :")
print(llm_text_response)

# --- Simulation d'extraction de données (utilisée pour le rapport final) ---
# Un prompt séparé peut être utilisé pour extraire des informations structurées.
extraction_prompt = f"Extrait le ou les métiers mentionnés dans cette réponse du candidat : '{user_question_from_asr}'. Réponds uniquement avec un JSON valide sous la forme: {{\"metier\": \"[metier_trouve]\"}} ou {{\"metier\": \"N/A\"}}."

print("\nSimulation d'extraction de données (JSON)...")
extraction_response_llm = client.chat(
    model=model_name,
    messages=[
        {'role': 'system', 'content': "Tu es un extracteur de données JSON. Réponds uniquement avec le JSON demandé."},
        {'role': 'user', 'content': user_question_from_asr}, # On réutilise la question du candidat
        {'role': 'user', 'content': extraction_prompt} # On ajoute un prompt d'extraction
    ]
)
llm_json_response = extraction_response_llm['message']['content']
print(f"Données extraites par le LLM :\n{llm_json_response}")

print("\nTest LLM terminé avec succès.")