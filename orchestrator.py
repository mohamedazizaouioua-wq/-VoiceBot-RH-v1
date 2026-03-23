"""
Orchestrateur VoiceBot RH
Orchestre le pipeline: Micro → VAD → ASR → LLM → TTS → Speaker
"""

import time
import json
import wave
import numpy as np
import threading
from config import (
    AUDIO, INTERVIEW_QUESTIONS, DEBUG, TEMP_RECORDING_PATH,
    TEMP_TTS_PATH, REPORT_OUTPUT_PATH, BARGE_IN
)
from models.model_manager import ModelManager
from llm.extraction import extract_interview_data
from audio.speaker import Speaker
from utils.fallback_handler import FallbackHandler
from utils.compatibility_gate import CompatibilityGate


class VoicebotRealTimeOrchestrator:
    """Orchestrateur principal pour entretien temps réel"""
    
    def __init__(self):
        self.model_manager = ModelManager()
        self.fallback_handler = FallbackHandler()
        self.compatibility_gate = CompatibilityGate()
        
        # Session tracking
        self.session_start_time = time.time()
        self.interview_start_time = None
        
        if DEBUG:
            print("[DEBUG] VoicebotRealTimeOrchestrator initialisé")
    
    def _listen_and_transcribe(self):
        """
        Écoute le micro, détecte fin de parole avec VAD, transcrit avec ASR
        
        Returns:
            (user_text, confidence, silence_duration, audio_duration_ms): tuple
            - user_text: Texte transcrit
            - confidence: Score confiance [0, 1]
            - silence_duration: Durée silence timeout (0 si parole détectée)
            - audio_duration_ms: Durée réelle d'audio enregistré en millisecondes
        """
        print("[VoiceBot écoute]...")
        
        microphone = self.model_manager.get_microphone()
        vad = self.model_manager.get_vad()
        asr = self.model_manager.get_asr()
        
        microphone.open()
        
        audio_buffer = []
        silence_frames = 0
        speech_detected = False
        
        silence_threshold = int(AUDIO["sample_rate"] * 1 / AUDIO["chunk_size"])  # 1 sec silence
        TIMEOUT_SECONDS = 5.0  # Timeout global: si pas de parole en 5 sec = silence
        
        try:
            start_time = time.time()
            
            while True:
                try:
                    # ⏱️ TIMEOUT GLOBAL: Si 5 sec écoulées sans parole = silence
                    elapsed = time.time() - start_time
                    if elapsed > TIMEOUT_SECONDS and not speech_detected:
                        print(f"\n⏱️  TIMEOUT ({elapsed:.1f}s): Pas de parole détectée = SILENCE")
                        microphone.close()
                        return "[SILENCE_TIMEOUT]", 0.0, elapsed, 0
                    
                    # Lire chunk du mic
                    audio_chunk_bytes, audio_int16 = microphone.read_chunk()
                    audio_buffer.append(audio_chunk_bytes)
                    
                    # VAD
                    speech_prob = vad.get_speech_probability(audio_int16)
                    
                    # Affichage progrès
                    if DEBUG and speech_prob > 0.35:
                        bar = vad.visualize_probability(speech_prob)
                        print(f"\r[VAD] {bar}", end="", flush=True)
                    
                    # Détection de parole
                    if speech_prob > 0.3:
                        speech_detected = True
                        silence_frames = 0
                    elif speech_detected:
                        silence_frames += 1
                        if silence_frames > silence_threshold:
                            break  # Fin de parole détectée
                
                except IOError as e:
                    if DEBUG:
                        print(f"[DEBUG] Erreur lecture: {e}")
                    continue
            
            if not speech_detected:
                print("\n⚠️  Pas de parole détectée")
                microphone.close()
                silence_duration = time.time() - start_time
                return "Pas de réponse détectée.", 0.0, silence_duration, 0
            
            print()  # Nouvelle ligne après barre VAD
            
            # Calculer la durée réelle d'audio enregistré
            # Chaque chunk = AUDIO["chunk_size"] échantillons (samples) par canal.
            # En paInt16, cela correspond à chunk_size * 2 bytes.
            chunks_recorded = len(audio_buffer)
            audio_duration_ms = (chunks_recorded * AUDIO["chunk_size"] / AUDIO["sample_rate"]) * 1000
            
            if DEBUG:
                print(f"[DEBUG] Audio sauvegardé ({chunks_recorded} chunks = {audio_duration_ms:.0f}ms)")
            
            # Sauvegarder audio
            with wave.open(TEMP_RECORDING_PATH, 'wb') as wf:
                wf.setnchannels(AUDIO["channels"])
                wf.setsampwidth(2)  # 16-bit
                wf.setframerate(AUDIO["sample_rate"])
                wf.writeframes(b''.join(audio_buffer))
            
            # Transcription ASR
            if DEBUG:
                print("[DEBUG] Transcription ASR...")
            
            user_text, confidence = asr.transcribe(TEMP_RECORDING_PATH)
            
            print(f"✓ [TRANSCRIPTION]: '{user_text}'")
            print(f"  Confiance: {confidence:.4f}")
            print(f"  Durée audio: {audio_duration_ms:.0f}ms\n")
            
            microphone.close()
            silence_duration = 0.0  # Parole détectée = pas de silence
            # Retourner aussi la durée d'audio pour détecter les hallucinations
            return user_text, confidence, silence_duration, audio_duration_ms
        
        except Exception as e:
            print(f"ERREUR CRITIQUE _listen_and_transcribe: {e}")
            microphone.close()
            return None, 0.0, 0.0, 0
    
    def _speak(self, text):
        """Synthétise et joue un texte"""
        speaker = self.model_manager.get_speaker()
        tts = self.model_manager.get_tts()

        try:
            print(f"\n[VoiceBot parle]: {text}")

            # Synthèse TTS
            wav_file = tts.synthesize(text, TEMP_TTS_PATH)

            # Lecture (avec ou sans barge-in)
            if BARGE_IN.get("enabled", False):
                self._play_with_barge_in(speaker, wav_file)
            else:
                speaker.open()
                speaker.play_audio_file(wav_file)

        except Exception as e:
            print(f"ERREUR _speak: {e}")

        finally:
            # _play_with_barge_in ouvre/ferme déjà ses flux.
            try:
                speaker.close()
            except Exception:
                pass

    def _play_with_barge_in(self, speaker, wav_file):
        """Joue un WAV et interrompt si parole détectée (barge-in)."""
        stop_event = threading.Event()

        # Préparer VAD + micro pour surveiller la parole pendant que le bot parle.
        # ⚠️ Sans casque, le micro peut capter la voix du bot et déclencher un faux barge-in.
        microphone = self.model_manager.get_microphone()
        vad = self.model_manager.get_vad()

        vad_threshold = float(BARGE_IN.get("vad_threshold", 0.60))
        min_speech_ms = float(BARGE_IN.get("min_speech_ms", 160))
        warmup_ms = float(BARGE_IN.get("warmup_ms", 250))

        # Convertir min_speech_ms en nb de frames (une frame = chunk_size/sample_rate sec)
        frame_ms = (AUDIO["chunk_size"] / AUDIO["sample_rate"]) * 1000.0
        required_frames = max(1, int(np.ceil(min_speech_ms / frame_ms)))

        def _playback():
            try:
                speaker.open()
                speaker.play_audio_file(wav_file, stop_event=stop_event)
            except Exception as e:
                if DEBUG:
                    print(f"[DEBUG] Playback thread error: {e}")
            finally:
                try:
                    speaker.close()
                except Exception:
                    pass

        # Démarrer lecture en thread
        playback_thread = threading.Thread(target=_playback, daemon=True)
        playback_thread.start()

        # Surveiller la parole pendant la lecture
        consecutive_speech = 0
        start_ms = time.time() * 1000.0

        try:
            microphone.open()

            while playback_thread.is_alive() and not stop_event.is_set():
                now_ms = time.time() * 1000.0
                if now_ms - start_ms < warmup_ms:
                    # Pendant le warmup, on lit et on jette juste le flux (évite déclenchements immédiats)
                    microphone.read_chunk()
                    continue

                _, audio_int16 = microphone.read_chunk()
                speech_prob = vad.get_speech_probability(audio_int16)

                if speech_prob >= vad_threshold:
                    consecutive_speech += 1
                else:
                    consecutive_speech = 0

                if consecutive_speech >= required_frames:
                    if DEBUG:
                        print(
                            f"[DEBUG] BARGE-IN: parole détectée (prob≈{speech_prob:.2f}, frames={consecutive_speech}/{required_frames}) → stop TTS"
                        )
                    stop_event.set()
                    break

        finally:
            try:
                microphone.close()
            except Exception:
                pass

            # Attendre la fin du thread pour éviter une fuite de ressource
            playback_thread.join(timeout=2.0)
    
    def _get_response_with_fallback(self, question_text, question_num):
        """
        Obtient une réponse avec système de relance intelligente
        
        Args:
            question_text: La question à poser
            question_num: Numéro de la question (pour logs)
        
        Returns:
            dict: Détails complets de la question
            - user_text: Texte final retenu
            - confidence: Score confiance final
            - is_complete: True si réponse acceptée
            - validation_reason: Raison principale d'acceptation/rejet
            - compatibility_score: Score compatibilite final [0, 1]
            - compatibility_reason: Détail du verdict de compatibilite
            - attempts: Liste de toutes les tentatives (acceptées/refusées)
        """

        user_text = None
        confidence = 0.0
        is_complete = False
        validation_reason = "unknown"
        compatibility_score = 0.0
        compatibility_reason = "not_evaluated"
        attempts = []
        
        for retry_count in range(1, self.fallback_handler.max_retries + 1):
            if DEBUG:
                print(f"\n[TENTATIVE {retry_count}/{self.fallback_handler.max_retries}]")
            
            # Boucle spéciale pour gérer les silences
            # (redémarrer sans incrémenter retry_count)
            while True:
                # Écouter réponse
                user_text, confidence, silence_duration, audio_duration_ms = self._listen_and_transcribe()
                
                # Analyser la réponse
                is_acceptable, reason = self.fallback_handler.analyze_response(
                    user_text, confidence, silence_duration, retry_count=retry_count,
                    audio_duration_ms=audio_duration_ms
                )

                # Si la reponse passe les gates ASR/fallback, verifier compatibilite Q/R
                if is_acceptable:
                    is_compatible, compatibility_score, comp_reason = self.compatibility_gate.evaluate(
                        question_num,
                        question_text,
                        user_text,
                    )
                    if not is_compatible:
                        is_acceptable = False
                        reason = "incompatible"
                        compatibility_reason = comp_reason
                    else:
                        compatibility_reason = comp_reason

                attempts.append({
                    "phase": "question_response",
                    "retry_count": retry_count,
                    "transcription": user_text,
                    "asr_confidence": float(f"{confidence:.4f}"),
                    "silence_duration_sec": float(f"{silence_duration:.2f}"),
                    "audio_duration_ms": float(f"{audio_duration_ms:.1f}"),
                    "decision_reason": reason,
                    "is_accepted": is_acceptable,
                    "compatibility_score": compatibility_score,
                    "compatibility_reason": compatibility_reason,
                })
                
                # Log decision
                self.fallback_handler.log_decision(question_num, reason, retry_count, is_acceptable)
                
                # ✅ Réponse acceptée?
                if is_acceptable:
                    is_complete = True
                    validation_reason = compatibility_reason
                    if DEBUG:
                        print(f"  ✓ Réponse acceptée")
                    break  # Sortir de la boucle while ET la boucle for
                
                # 🔇 GESTION SPÉCIALE: SILENCE (pas de parole du tout)
                if reason in ["silence", "silence_timeout"]:
                    if DEBUG:
                        print(f"  [SILENCE] Vérifier si utilisateur est actif")
                    
                    # Demander "Êtes-vous encore là?"
                    check_msg = "Êtes-vous encore là? Dites quelque chose SVP."
                    self._speak(check_msg)
                    
                    # Attendre réponse à la vérification
                    confirmation, conf_score, _, _ = self._listen_and_transcribe()

                    attempts.append({
                        "phase": "still_there_check",
                        "retry_count": retry_count,
                        "transcription": confirmation,
                        "asr_confidence": float(f"{conf_score:.4f}"),
                        "decision_reason": "still_there_check",
                        "is_accepted": confirmation != "[SILENCE_TIMEOUT]",
                    })
                    
                    # Vérifier réponse
                    if confirmation == "[SILENCE_TIMEOUT]":
                        # Silence à 2ème tentative = Arrêt définitif
                        if retry_count >= self.fallback_handler.max_retries:
                            print(f"  [SILENCE #2] Pas de réponse après vérification → Terminer")
                            is_complete = False
                            validation_reason = "silence_timeout"
                            return {
                                "user_text": user_text,
                                "confidence": confidence,
                                "is_complete": is_complete,
                                "validation_reason": validation_reason,
                                "compatibility_score": compatibility_score,
                                "compatibility_reason": compatibility_reason,
                                "attempts": attempts,
                            }
                        else:
                            # Silence à 1ère tentative, aller à la 2ème
                            print(f"  [SILENCE #1] Pas de réponse → Aller à retry 2")
                            break  # Sortir de la boucle while pour passer au retry suivant
                    
                    elif "non" in confirmation.lower():
                        # Utilisateur dit explicitement non
                        print(f"  [Utilisateur: non] Arrêt de l'entretien")
                        is_complete = False
                        validation_reason = "user_stopped"
                        return {
                            "user_text": user_text,
                            "confidence": confidence,
                            "is_complete": is_complete,
                            "validation_reason": validation_reason,
                            "compatibility_score": compatibility_score,
                            "compatibility_reason": compatibility_reason,
                            "attempts": attempts,
                        }
                    
                    else:
                        # Utilisateur a répondu (oui ou autre)
                        print(f"  [Utilisateur actif] Répéter la question")
                        self._speak(question_text)
                        # Boucler pour réécouter la MÊME question (sans incrémenter retry_count)
                        continue
                
                # ❌ Réponse rejetée (pas du silence, mais autre raison)
                # Relancer ou abandonner?
                if self.fallback_handler.should_retry(retry_count):
                    # Obtenir message de relance
                    fallback_msg = self.fallback_handler.get_fallback_message(reason, retry_count)
                    self._speak(fallback_msg)
                    # Continuer la boucle while (réécouter sans incrémenter retry_count)
                    validation_reason = reason
                    continue
                else:
                    # Abandon
                    if DEBUG:
                        print(f"  ✗ Abandon après {retry_count} tentatives")
                    is_complete = False
                    validation_reason = reason
                    break  # Sortir de la boucle while
            
            # Si réponse acceptée, sortir de la boucle for
            if is_complete:
                break
        
        return {
            "user_text": user_text,
            "confidence": confidence,
            "is_complete": is_complete,
            "validation_reason": validation_reason,
            "compatibility_score": compatibility_score,
            "compatibility_reason": compatibility_reason,
            "attempts": attempts,
        }
    
    def run_interview(self):
        """Lance l'entretien complet"""
        self.interview_start_time = time.time()
        
        print("\n" + "="*80)
        print("--- DÉBUT DE L'ENTRETIEN VOCAL EN TEMPS RÉEL ---")
        print("="*80)
        print("Parlez après chaque question du VoiceBot. Il attendra un court silence.\n")
        
        try:
            # Initialiser LLM avant de commencer
            llm = self.model_manager.get_llm()
        except RuntimeError as e:
            print(f"❌ ERREUR CRITIQUE: {e}")
            print("\nAssurez-vous que:")
            print("  1. Ollama est lancé (ollama serve)")
            print(f"  2. Le modèle est téléchargé (ollama run phi3:mini)")
            return
        
        # Stocker Q+R pour extraction globale
        interview_data = []
        interview_incomplete = False  # Track si entretien incomplet
        
        for i, question_text in enumerate(INTERVIEW_QUESTIONS):
            print(f"\n=== Question {i+1}/{len(INTERVIEW_QUESTIONS)} ===")
            
            # Poser la question
            self._speak(question_text)
            
            # ✅ NOUVELLE LOGIQUE: Utilisé fallback handler
            response_result = self._get_response_with_fallback(
                question_text,
                question_num=i+1
            )

            user_response = response_result["user_text"]
            asr_confidence = response_result["confidence"]
            is_complete = response_result["is_complete"]
            validation_reason = response_result["validation_reason"]
            compatibility_score = response_result["compatibility_score"]
            compatibility_reason = response_result["compatibility_reason"]
            attempts = response_result["attempts"]
            
            # Si abandon complet
            if not is_complete:
                interview_incomplete = True
                user_response = "Pas de réponse détectée."
                print(f"⚠️  Question {i+1} non reçue - passons à la suivante")
            
            # Stocker la Q+R
            interview_data.append({
                "question_num": i + 1,
                "question": question_text,
                "response": user_response,
                "asr_confidence": float(f"{asr_confidence:.4f}"),
                "is_complete": is_complete,  # Nouveau flag
                "validation_reason": validation_reason,
                "compatibility_score": compatibility_score,
                "compatibility_reason": compatibility_reason,
                "attempts": attempts,
            })
            
            print(f"  ✓ Q{i+1} enregistrée")
        
        # Fin entretien
        print("\n" + "="*80)
        print("ENTRETIEN TERMINÉ - EXTRACTION DES DONNÉES EN COURS...")
        print("="*80)
        
        if interview_incomplete:
            print("⚠️  ENTRETIEN INCOMPLET - Certaines réponses manquent")
        
        self._speak("Merci beaucoup pour vos réponses. Je traite maintenant vos informations.")
        
        # Extraction des données: seulement réponses validées
        validated_for_extraction = []
        for item in interview_data:
            if item.get("is_complete"):
                validated_for_extraction.append({
                    "question_num": item.get("question_num"),
                    "question": item.get("question"),
                    "response": item.get("response"),
                })

        extracted_data = extract_interview_data(validated_for_extraction, llm)
        
        print("\n[EXTRACTION GLOBALE - Résultats]")
        print(json.dumps(extracted_data, indent=2, ensure_ascii=False))
        
        # Générer rapport final
        self._generate_final_report(interview_data, extracted_data, llm, interview_incomplete)
    
    def _generate_final_report(self, interview_data, extracted_data, llm, interview_incomplete=False):
        """Génère le rapport final JSON"""
        interview_duration = time.time() - self.interview_start_time
        asr_confidences = [item["asr_confidence"] for item in interview_data]
        asr_avg = np.mean(asr_confidences) if asr_confidences else 0.0
        compatibility_scores = [item.get("compatibility_score", 0.0) for item in interview_data]
        compatibility_avg = np.mean(compatibility_scores) if compatibility_scores else 0.0
        
        # Compter réponses complètes vs incomplètes
        complete_count = sum(1 for item in interview_data if item.get("is_complete", True))
        total_count = len(interview_data)
        incompatible_count = sum(
            1 for item in interview_data
            if str(item.get("validation_reason", "")).endswith("_incompatible") or item.get("validation_reason") == "incompatible"
        )
        total_attempts = sum(len(item.get("attempts", [])) for item in interview_data)
        
        final_report = {
            "session": {
                "timestamp_debut": time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(self.interview_start_time)),
                "timestamp_fin": time.strftime('%Y-%m-%d %H:%M:%S'),
                "duree_entretien_sec": float(f"{interview_duration:.2f}"),
                "interview_incomplete": interview_incomplete,
                "raison_incompletude": "Réponses manquantes" if interview_incomplete else "Complète",
            },
            "candidat": {
                "nom_complet": extracted_data.get("nom_complet", "N/A"),
                "secteur": extracted_data.get("secteur", "N/A"),
                "poste_actuel": extracted_data.get("poste_actuel", "N/A"),
                "experience": extracted_data.get("experience", "N/A"),
                "disponibilite": extracted_data.get("disponibilite", "N/A"),
                "delai_jours": extracted_data.get("delai_jours", "N/A"),
            },
            "metriques": {
                "total_questions": total_count,
                "questions_completes": complete_count,
                "questions_incompletes": total_count - complete_count,
                "total_tentatives": total_attempts,
                "asr_confidence_moyenne": float(f"{asr_avg:.4f}"),
                "compatibility_score_moyen": float(f"{compatibility_avg:.4f}"),
                "reponses_incompatibles": incompatible_count,
                "extraction_success": "error" not in extracted_data,
            },
            "interview_data": interview_data,
            "extraction_raw": extracted_data,
            "llm_history": {
                "conversation": llm.get_conversation_history(),
                "extraction": llm.get_extraction_history(),
            },
        }
        
        # Sauvegarder rapport
        try:
            with open(REPORT_OUTPUT_PATH, "w", encoding="utf-8") as f:
                json.dump(final_report, f, indent=4, ensure_ascii=False)
            print(f"\n✓ Rapport sauvegardé: {REPORT_OUTPUT_PATH}")
            
            # Résumé final
            print(f"\n{'='*80}")
            print(f"📊 RÉSUMÉ FINAL")
            print(f"{'='*80}")
            print(f"Status: {'❌ INCOMPLET' if interview_incomplete else '✅ COMPLET'}")
            print(f"Questions: {complete_count}/{total_count} répondues")
            print(f"Confiance ASR moy: {asr_avg:.2%}")
            print(f"Durée: {interview_duration:.1f}s")
            
        except Exception as e:
            print(f"ERREUR sauvegarde rapport: {e}")
    
    def cleanup(self):
        """Ferme les ressources"""
        self.model_manager.cleanup()
        if DEBUG:
            print("[DEBUG] Orchestrateur fermé")


if __name__ == "__main__":
    orchestrator = VoicebotRealTimeOrchestrator()
    try:
        orchestrator.run_interview()
    finally:
        orchestrator.cleanup()
