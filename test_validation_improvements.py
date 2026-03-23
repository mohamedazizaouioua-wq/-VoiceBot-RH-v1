#!/usr/bin/env python
"""Test improved response validation against real problematic responses"""

from utils.fallback_handler import FallbackHandler

handler = FallbackHandler()

test_cases = [
    # From the rapport_entretien_candidat.json  
    ("Oh, t'as...", 1.0, 300, 1, 
     "Q2 problematic response - fragmented"),
    
    ("Oui, je peux commencer avec ce nez.", 1.0, 400, 1,
     "Q3 problematic response - hallucination 'nez'"),
    
    # Good responses (should accept on retry 1)
    ("Je suis Ahmed", 0.95, 800, 1,
     "Good response - 3 words, high conf, sufficient audio"),
    
    ("Je travaille en informatique depuis 5 ans", 0.92, 1500, 1,
     "Good response - 7 words, high conf, sufficient audio"),
    
    # Edge cases
    ("Et pour ça", 0.95, 600, 1,
     "Only filler words - should reject as fragmented"),
    
    ("Mais ou", 0.9, 500, 1,
     "Incomplete - only filler words"),
]

print("=" * 80)
print("IMPROVED RESPONSE VALIDATION TEST")
print("=" * 80)
print("Testing against problematic responses from interview report\n")

for text, conf, audio_ms, retry, desc in test_cases:
    acceptable, reason = handler.analyze_response(
        text, conf, retry_count=retry, audio_duration_ms=audio_ms
    )
    
    status = "REJECT" if not acceptable else "ACCEPT"
    print(f"[{status}] {desc}")
    print(f"       Text: '{text}'")
    print(f"       Reason: {reason}")
    print()

print("=" * 80)
print("Config changes:")
print(f"  - min_words: 2 → 3 (require 3+ words for valid response)")
print(f"  - New fragmented response detection")
print(f"  - Hallucination detection with audio duration checks")
print("=" * 80)
