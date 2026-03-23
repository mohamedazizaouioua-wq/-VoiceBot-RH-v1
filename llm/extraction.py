"""
Extraction JSON robuste
Parser JSON avec gestion d'erreurs (3 niveaux)
"""

import json
import re
from config import DEBUG


def fix_json_and_parse(json_string):
    """
    Parse JSON même si malformé (N/A sans quotes, etc)
    
    Stratégie 3 niveaux:
    1. Essayer json.loads() direct
    2. Si échoue, fixer avec regex (": N/A" → ": "N/A")
    3. Si échoue encore, parser manuellement avec regex
    
    Args:
        json_string: String JSON potentiellement malformé
    
    Returns:
        dict: Données parsées
    """
    if DEBUG:
        print(f"[DEBUG] Parsing JSON (3 niveaux)...")
    
    # NIVEAU 1: Essayer direct
    try:
        data = json.loads(json_string)
        if DEBUG:
            print(f"[DEBUG] ✓ JSON parsé directement")
        return data
    except json.JSONDecodeError:
        if DEBUG:
            print(f"[DEBUG] ✗ JSON invalide, essai fix #1...")
    
    # NIVEAU 2: Fixer avec regex
    try:
        # Remplacer ": N/A" par ": "N/A"
        fixed_json = re.sub(r':\s*N/A\b', ': "N/A"', json_string)
        data = json.loads(fixed_json)
        if DEBUG:
            print(f"[DEBUG] ✓ JSON fixé avec regex (N/A quotes)")
        return data
    except json.JSONDecodeError:
        if DEBUG:
            print(f"[DEBUG] ✗ Regex fix échouée, essai fallback parser...")
    
    # NIVEAU 3: Fallback parser (regex manuel)
    try:
        data = {}
        # Extraire les valeurs avec regex: "clé": valeur
        pattern = r'"(\w+)"\s*:\s*(?:"([^"]*)"|([^,}]*))'
        matches = re.findall(pattern, json_string)
        
        for key, quoted_val, unquoted_val in matches:
            val = quoted_val if quoted_val else unquoted_val
            val = val.strip() if val else "N/A"
            
            # Nettoyer les valeurs
            if val == "N/A":
                val = "N/A"
            elif val.strip() == "":
                val = "N/A"
            else:
                val = val.strip()
            
            data[key] = val
        
        if data and len(data) >= 5:  # Au moins 5 champs pour valider
            if DEBUG:
                print(f"[DEBUG] ✓ Fallback parser OK ({len(data)} champs)")
            return data
        else:
            if DEBUG:
                print(f"[DEBUG] ✗ Pas assez de champs extraits")
            raise ValueError("Pas assez de champs extraits")
    
    except Exception as e:
        if DEBUG:
            print(f"[DEBUG] ✗ Tous les parsers ont échoué: {e}")
        return {"error": "Impossible de parser JSON", "raw_response": json_string}


def extract_interview_data(interview_data, llm_client):
    """
    Extraction OPTIMISÉE: Regroupe TOUTES les Q+R et envoie au LLM UNE FOIS
    
    Args:
        interview_data: Liste de dicts {"question": ..., "response": ...}
        llm_client: Instance OllamaClient
    
    Returns:
        dict: Données candidat extraites
    """
    from llm.prompts import EXTRACTION_PROMPT_TEMPLATE, EXTRACTION_SYSTEM_PROMPT
    
    if not interview_data:
        return {}
    
    # Préparer le texte d'entretien groupé
    interview_text = "ENTRETIEN CANDIDAT RH\n" + "="*50 + "\n\n"
    
    for i, item in enumerate(interview_data, 1):
        q_num = item.get("question_num", i)
        interview_text += f"QUESTION {q_num}:\n{item['question']}\n\n"
        interview_text += f"RÉPONSE {q_num}:\n{item['response']}\n\n"
        interview_text += "─"*50 + "\n\n"
    
    # Créer LE SEUL PROMPT OPTIMISÉ
    extraction_prompt = EXTRACTION_PROMPT_TEMPLATE.format(interview_text=interview_text)
    
    # Envoyer AU LLM (UN SEUL appel)
    try:
        extracted_json = llm_client.extract_json([
            {
                'role': 'system',
                'content': EXTRACTION_SYSTEM_PROMPT
            },
            {
                'role': 'user',
                'content': extraction_prompt
            }
        ])
        
        if DEBUG:
            print(f"[DEBUG] Réponse extraction brute: {extracted_json[:150]}...")
        
        # Gérer les cas où la réponse est wrapped en markdown
        if "```json" in extracted_json:
            extracted_json = extracted_json.split("```json")[1].split("```")[0].strip()
        elif "```" in extracted_json:
            extracted_json = extracted_json.split("```")[1].split("```")[0].strip()
        
        # ✅ UTILISER LE PARSER ROBUSTE
        extracted_data = fix_json_and_parse(extracted_json)
        
        return extracted_data
    
    except Exception as e:
        print(f"ERREUR extraction: {e}")
        return {"error": str(e)}
