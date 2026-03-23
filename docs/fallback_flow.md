# Fallback Flow - Scenarios Complets

## Objectif
Documenter tous les scenarios de fallback pour tracer exactement pourquoi une reponse est acceptee ou rejetee.

## Schema global (Mermaid)
```mermaid
flowchart TD
    A[Question posee par le bot] --> B[Ecoute utilisateur]
    B --> C{Silence > 5s ?}
    C -- Oui --> D[Poser: Etes-vous encore la ?]
    D --> E{Reponse check ?}
    E -- Non/silence --> F[Retry suivant]
    E -- Oui --> B

    C -- Non --> G[ASR transcription]
    G --> H[Fallback Gate]
    H --> I{Garbage / Fragment / Hallucination / Confidence / Length ?}
    I -- Oui --> J[Message de relance]
    J --> K{Retry restant ?}
    K -- Oui --> B
    K -- Non --> L[Question marquee incomplete]

    I -- Non --> M[Compatibility Gate]
    M --> N{Compatible avec la question ?}
    N -- Non --> O[Reason=incompatible + relance]
    O --> K
    N -- Oui --> P[Reponse acceptee]

    P --> Q[Stocker attempts + raison + score]
    L --> Q
    Q --> R[Question suivante]
```

## Scenarios couverts
1. Silence total > 5s
- Action: verification presence utilisateur.
- Si silence 2 fois: question incomplete.

2. Reponse bruitee
- Cas: points, repetitions, sous-titres parasites.
- Action: rejet + relance.

3. Hallucination ASR
- Cas: audio tres court + confiance trop haute.
- Action: rejet + relance.

4. Reponse hors-sujet
- Cas: phrase non compatible avec la question.
- Action: reason incompatible + relance.

5. Reponse valide
- Action: acceptee, stockee pour extraction.

## Champs traces dans le rapport
Pour chaque question:
- `question_num`
- `response`
- `is_complete`
- `validation_reason`
- `compatibility_score`
- `compatibility_reason`
- `attempts[]` (toutes tentatives, y compris refusees)

Dans les metriques:
- `total_tentatives`
- `compatibility_score_moyen`
- `reponses_incompatibles`
