"""
Client Ollama
Gère la connexion et les requêtes au serveur LLM Ollama
"""

import ollama
from config import LLM, DEBUG


class OllamaClient:
    """Client pour communiquer avec Ollama"""
    
    def __init__(self):
        self.host = LLM["host"]
        self.model_name = LLM["model_name"]
        self.temperature = LLM["temperature"]
        self.client = ollama.Client(host=self.host)
        # Historique discussion (chat libre)
        self.conversation_history = []
        # Historique extraction (prompts + reponses extraction)
        self.extraction_history = []
        
        if DEBUG:
            print(f"[DEBUG] Vérification connexion Ollama ({self.host})...")
        
        # Vérifier la connexion
        try:
            self.client.chat(
                model=self.model_name,
                messages=[{'role': 'user', 'content': 'Salut'}],
                stream=False,
                options={'temperature': 0.0}
            )
            if DEBUG:
                print(f"[DEBUG] Ollama connecté et modèle '{self.model_name}' prêt")
        except ollama.ResponseError as e:
            error_msg = f"Impossible de se connecter à Ollama({self.host}) ou modèle '{self.model_name}' manquant\n→ Démarrez Ollama et téléchargez: ollama run {self.model_name}"
            print(f"ERREUR: {error_msg}")
            raise RuntimeError(error_msg) from e
        except Exception as e:
            error_msg = f"Erreur connexion Ollama: {e}"
            print(f"ERREUR: {error_msg}")
            raise RuntimeError(error_msg) from e
    
    def chat(self, user_message):
        """
        Envoie un message et obtient une réponse
        
        Args:
            user_message: Message de l'utilisateur
        
        Returns:
            str: Réponse du LLM
        """
        try:
            self.conversation_history.append({
                'role': 'user',
                'content': user_message
            })
            
            if DEBUG:
                print(f"[DEBUG] Requête LLM...")
            
            response = self.client.chat(
                model=self.model_name,
                messages=self.conversation_history,
                stream=False,
                options={'temperature': self.temperature}
            )
            
            response_text = response['message']['content']
            self.conversation_history.append({
                'role': 'assistant',
                'content': response_text
            })
            
            if DEBUG:
                print(f"[DEBUG] Réponse reçue")
            
            return response_text
        
        except Exception as e:
            raise RuntimeError(f"Erreur LLM: {e}")
    
    def extract_json(self, prompt_messages):
        """
        Requête spéciale pour extraction JSON (pas de historique)
        
        Args:
            prompt_messages: Liste de messages pour extraction
        
        Returns:
            str: Réponse JSON brute du LLM
        """
        try:
            if DEBUG:
                print(f"[DEBUG] Extraction JSON (UN SEUL appel)...")

            # Garder la trace exacte des messages utilises pour extraction
            self.extraction_history.append({
                'role': 'request',
                'messages': prompt_messages,
            })
            
            response = self.client.chat(
                model=self.model_name,
                messages=prompt_messages,
                stream=False,
                options={'temperature': 0.0}
            )
            
            if DEBUG:
                print(f"[DEBUG] Extraction JSON reçue")

            self.extraction_history.append({
                'role': 'response',
                'content': response['message']['content'].strip(),
            })
            
            return response['message']['content'].strip()
        
        except Exception as e:
            raise RuntimeError(f"Erreur extraction JSON: {e}")
    
    def get_conversation_history(self):
        """Retourne l'historique de conversation"""
        return self.conversation_history

    def get_extraction_history(self):
        """Retourne l'historique des appels d'extraction"""
        return self.extraction_history
