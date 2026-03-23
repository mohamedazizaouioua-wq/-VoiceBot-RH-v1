#!/usr/bin/env python3
"""
MAIN - Point d'entrée VoiceBot RH
Lance l'entretien vocal en temps réel

Usage:
    python main.py
"""

import sys
import os
from config import validate_config, DEBUG

# Ajouter le dossier projet au path
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, PROJECT_ROOT)


def main():
    """Point d'entrée principal"""
    print("="*80)
    print("🎙️  VOICEBOT RH - ENTRETIEN VOCAL TEMPS RÉEL")
    print("="*80)
    
    # Valider config
    if not validate_config():
        print("\n❌ Configuration invalide. Veuillez corriger les erreurs ci-dessus.")
        return 1
    
    print("\n✓ Configuration valide\n")
    
    # Lancer orchestrateur
    try:
        from orchestrator import VoicebotRealTimeOrchestrator
        
        orchestrator = VoicebotRealTimeOrchestrator()
        orchestrator.run_interview()
        orchestrator.cleanup()
        
        print("\n✓ Entretien terminé avec succès")
        return 0
    
    except KeyboardInterrupt:
        print("\n⚠️  Entretien interrompu par l'utilisateur")
        return 1
    
    except Exception as e:
        print(f"\n❌ ERREUR: {e}")
        if DEBUG:
            import traceback
            traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
