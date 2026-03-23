"""
Tests unitaires pour les modules
Run: pytest tests/ -v
"""

import pytest
import os
import sys

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)


class TestAudio:
    """Tests pour les modules audio"""
    
    def test_microphone_init(self):
        """Test initialisation microphone"""
        from audio.microphone import Microphone
        mic = Microphone()
        assert mic.sample_rate == 16000
        assert mic.channels == 1
    
    def test_speaker_init(self):
        """Test initialisation speaker"""
        from audio.speaker import Speaker
        speaker = Speaker()
        assert speaker.sample_rate == 16000


class TestVAD:
    """Tests pour le VAD"""
    
    @pytest.mark.slow
    def test_vad_init(self):
        """Test initialisation VAD"""
        from vad.silero_vad import SileroVAD
        vad = SileroVAD()
        assert vad.model is not None


class TestASR:
    """Tests pour l'ASR"""
    
    @pytest.mark.slow
    def test_asr_init(self):
        """Test initialisation ASR"""
        from asr.whisper_asr import WhisperASR
        asr = WhisperASR()
        assert asr.model is not None


class TestTTS:
    """Tests pour le TTS"""
    
    @pytest.mark.slow
    def test_tts_init(self):
        """Test initialisation TTS"""
        if not os.path.exists("mon_echantillon.wav"):
            pytest.skip("speaker_wav manquant")
        
        from tts.xtts_engine import XTTSEngine
        tts = XTTSEngine()
        assert tts.tts is not None


class TestLLM:
    """Tests pour le LLM"""
    
    @pytest.mark.slow
    def test_llm_init(self):
        """Test initialisation LLM"""
        from llm.ollama_client import OllamaClient
        try:
            llm = OllamaClient()
            assert llm.client is not None
        except RuntimeError as e:
            pytest.skip(f"Ollama n'est pas disponible: {e}")


class TestExtraction:
    """Tests pour l'extraction JSON"""
    
    def test_fix_json_valid(self):
        """Test parsing JSON valide"""
        from llm.extraction import fix_json_and_parse
        
        valid_json = '{"nom_complet": "Jean Dupont", "secteur": "IT"}'
        result = fix_json_and_parse(valid_json)
        assert result["nom_complet"] == "Jean Dupont"
        assert result["secteur"] == "IT"
    
    def test_fix_json_invalid_na(self):
        """Test parsing JSON avec N/A sans quotes"""
        from llm.extraction import fix_json_and_parse
        
        invalid_json = '{"nom_complet": "Jean Dupont", "delai_jours": N/A}'
        result = fix_json_and_parse(invalid_json)
        assert "nom_complet" in result


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
