# Alternatives à Twilio — options et exigences

Objectif: comparer des solutions téléphonie qui permettent de connecter un bot vocal temps réel (ASR/LLM/TTS) à des appels.

## Critères de choix (adaptés à VoiceBot RH)

1) **Streaming audio** vers votre serveur (WebSocket/RTP) et stabilité
2) **Formats audio disponibles** (8k μ‑law vs 16k PCM) et facilité de transcoding
3) **Chemin retour audio** (bot → appelant): simple (TTS provider) ou audio custom
4) **Latence** et support du “barge‑in”
5) **Prix** (minutes, numéros, streaming) + limites de concurrence
6) **Couverture pays** + numéros locaux
7) **Conformité / RGPD** + stockage des enregistrements
8) **Simplicité d’intégration** (SDK Python, docs)

### Critères additionnels (souvent décisifs en téléphonie)

9) **Modèle de déploiement**: SaaS (provider) vs cloud obligatoire (ex: AWS Connect) vs self-hosted
10) **Scalabilité & limites**: concurrence (calls simultanés), CPS (calls per second), quotas, “burst”
11) **Anti-fraude & conformité télécom**: vérifs KYC, restrictions destinations “high-risk”, AUP
12) **BYOC / SIP Trunking**: possibilité d’utiliser votre carrier (ou au contraire lock-in)
13) **Fonctions call-center**: files d’attente, transferts, supervision, analytics, enregistrements
14) **Debuggabilité**: logs, call traces, événements temps réel, replay, dashboards

## 1) Twilio (référence)

- Points forts:
  - Très mature (numéros, IVR, webhooks, monitoring).
  - Intégration rapide pour POC.
- Points faibles typiques:
  - Audio souvent 8 kHz μ‑law (PSTN) → nécessite decode/resample.
  - Retour audio custom pas toujours trivial selon la feature utilisée.

**Mapping critères**
- Streaming caller→server: oui (selon fonctionnalité)
- Formats audio: typiquement téléphonie (8 kHz / codecs PSTN)
- Retour audio bot→caller: dépend du mode (TTS provider, lecture de fichier, ou media bidirectionnel)
- Latence/barge-in: faisable, mais à implémenter côté app (buffer, stop playback, états)
- Prix: très variable selon pays (mobile/landline), + coûts numéro + éventuellement enregistrements
- Couverture: très large
- RGPD: possible, mais il faut définir stockage/retention (PII)
- Intégration: excellente (docs/SDK), mais certaines pages pricing sont “marketing/dynamiques”

**Prix (appels sortants)**
- Les tarifs changent par destination et ne sont pas stables “à l’œil”. Pour éviter d’inventer des chiffres, recommande d’utiliser:
  - la page pricing dans la console Twilio, ou
  - l’API pricing Twilio (si votre compte y a accès).

Exemple de formule (sortant):
`cout_appel ≈ duree_min * rate_destination + frais_optionnels + (cout_numero / nb_appels)`

## 2) Vonage (Nexmo) Voice API

- Souvent cité comme alternative directe.
- Atouts possibles:
  - WebSocket media / contrôle d’appel comparable.
  - Selon le mode, peut offrir des formats plus “ML‑friendly” (à vérifier au moment du choix).
- Risques:
  - Écosystème parfois moins riche que Twilio selon besoins (reporting, add‑ons).

**Mapping critères**
- Streaming caller→server: oui (selon mode)
- Formats audio: téléphonie PSTN en général (8 kHz), et modes Internet (SIP/WebRTC/WebSocket) possibles
- Retour audio: selon mode (PSTN vs Internet calling)
- Latence/barge-in: dépend de votre implémentation (buffer + stop TTS)
- Prix: tableau par pays (très variable)
- Limites: vérifier quotas et concurrence côté dashboard
- RGPD: à vérifier selon contrat + région
- Intégration: bonne, pricing peut être exporté via “global pricing sheet”

**Exemple de prix (Tunisie, PSTN) — chiffres affichés sur la page Vonage au moment de la rédaction**
- Appel sortant vers **landline**: “from €1.30085 / minute”
- Appel sortant vers **mobile**: “from €1.30290 / minute”
- (À noter: Vonage affiche aussi “Internet calling” SIP/WebRTC/WebSocket à **$0.00462 / minute** — ce n’est pas du PSTN)

## 3) Telnyx

- Orienté télécom/SIP, souvent compétitif en prix.
- Atouts:
  - Bon contrôle call-control + options média (selon offre).
  - SIP trunking intéressant si vous avez déjà une infra.
- Risques:
  - Variabilité des features de streaming selon régions/produits.

**Mapping critères**
- Streaming caller→server: oui (Voice API / call-control, SIP)
- Formats audio: téléphonie/SIP (souvent 8 kHz), dépend des codecs négociés; vous pouvez mieux contrôler via SIP
- Retour audio: possible (call-control, SIP)
- Latence/barge-in: bon contrôle via events + votre runtime
- Prix: combine souvent un coût “Voice API” + un coût “SIP Trunking”
- Limites: attention aux seuils CPS (surcharges possibles)
- RGPD/compliance: Telnyx affiche des programmes conformité (à confirmer selon besoin)
- Intégration: bonne, orientée devs + SIP

**Prix (États‑Unis) — extrait pricing Telnyx**
- Voice API / Call Control: “Make outbound calls $0.002 per minute + the SIP Trunking fee”
- SIP Trunking (US): “International calls starting at $0.005 per minute”

Donc (US, ordre de grandeur) pour un appel sortant PSTN: **≈ $0.007/min** (0.002 + 0.005) *minimum*, hors options.

## 4) SignalWire

**Mapping critères**
- Streaming caller→server: oui (SIP/WebRTC + features stream/tap)
- Formats audio: SIP/WebRTC (codec dépend), PSTN classique (8 kHz). SignalWire affiche aussi une tarification de transcodage Opus.
- Retour audio: possible via API (et TTS/streaming disponibles)
- Latence/barge-in: faisable; présence d’outils “live” (ex: live transcription)
- Prix: très lisible sur leur page (au moins pour US/local)
- Limites: ils proposent des offres “High Throughput Calling” (capacité)
- RGPD/compliance: ils mettent en avant GDPR/SOC2 etc (à valider contractuellement)
- Intégration: bonne (docs + SWML)

**Prix (extraits SignalWire)**
- PSTN Local (10DLC): **$0.00660/min** (inbound) et **$0.00800/min** (outbound)
- SIP: **$0.00300/min** (inbound/outbound)
- Numéro local: **$0.50/mois**
- Audio <Stream>/Tap: **$0.00300/min** (si vous utilisez ce feature)

## 5) Plivo

**Mapping critères**
- Streaming caller→server: à valider selon le produit exact (Plivo a des offres orientées “channels/agents”)
- Formats audio: PSTN classique (8 kHz) en général
- Retour audio: dépend du produit / approche
- Latence/barge-in: côté app
- Prix: leur page affiche un “starts at” et dépend du pays sélectionné
- RGPD/compliance: plutôt Enterprise selon besoins
- Intégration: SDK + console

**Exemple de prix (Tunisie) — extrait page Plivo au moment de la rédaction**
- Voice (PSTN/SIP trunking) “To make a call starts at **$1.20100/min**”
- Ils affichent aussi “WhatsApp Call” (autre canal) à **$0.0138/min** pour make a call

- Alternatives “API voice” proches du modèle Twilio.
- Atouts:
  - Migration possible si vous avez déjà du TwiML‑like.
- Risques:
  - Vérifier spécifiquement: streaming audio temps réel + retour audio.

## 6) Amazon Connect / solutions Contact Center

- Si le but est un vrai call-center RH.
- Atouts:
  - Scalabilité, conformité, intégrations entreprise.
- Risques:
  - Plus lourd pour un POC/démo; coûts et complexité d’archi.

**Critère spécifique (déploiement)**
- Amazon Connect implique un **déploiement dans AWS** (choix d’une région, IAM, configuration de l’instance). C’est SaaS mais *dans l’écosystème AWS*.

**Mapping critères**
- Streaming caller→server: possible via intégrations/flows, mais ce n’est pas le même modèle qu’un CPaaS pur (Connect est “contact center”).
- Formats audio: téléphonie + web calling (Connect gère la couche télécom)
- Retour audio: natif (Polly/TTS, flows), et intégration avec d’autres systèmes
- Latence/barge-in: out-of-the-box sur beaucoup de features contact center, mais “voicebot custom” dépend du design
- Prix: plusieurs composantes (service voice + téléphonie + numéro + options analytics)
- Couverture: large (selon Global Telephony)
- Conformité: bon fit entreprise, mais dépend de votre politique PII/RGPD
- Intégration: très bonne si vous êtes déjà AWS; plus lourde sinon

**Prix (extraits Amazon Connect, a la carte, US)**
- Voice service usage: **$0.018/min** (inbound/outbound)
- Exemple outbound telco (US destination dans l’exemple): **$0.0048/min**
- Numéro DID (exemple US): **$0.030/jour**

Donc, pour un appel sortant “simple” (US, ordre de grandeur):
`cout ≈ duree_min*(0.018 + 0.0048) + (0.03 / appels_du_jour)`

## 7) Self-hosted SIP (Asterisk/FreePBX) + trunk (BYO)

- Atouts:
  - Contrôle total du RTP, codecs, retour audio.
  - Peut fournir un flux PCM plus “propre” pour ASR.
- Risques:
  - DevOps plus lourd (SIP, NAT, sécurité, anti-fraude).
  - Time-to-demo plus long.

**Mapping critères**
- Streaming caller→server: oui (RTP direct) → meilleur contrôle audio
- Formats audio: contrôlable (vous choisissez codecs), possible d’obtenir du PCM 16 kHz (selon chaîne)
- Retour audio: total contrôle
- Latence/barge-in: excellent contrôle, mais tout est à faire
- Prix: dépend du trunk + infra (VM/serveur) + ops
- Couverture: dépend du carrier
- RGPD: vous contrôlez storage/retention (mais vous portez la responsabilité)
- Intégration: plus complexe (SIP/RTP), mais très flexible

## Recommandation pragmatique pour votre projet

- **Pour une démo en 1 semaine**: Twilio reste souvent le plus “POC‑friendly”, à condition d’anticiper les contraintes audio (8k μ‑law, frames 20ms) et le chemin retour audio.
- **Si votre priorité est l’audio 16 kHz PCM + streaming simple**: évaluer **Vonage** et **Telnyx** en priorité (vérifier formats exacts et retour audio dans leurs docs actuelles).
- **Si vous visez un produit long terme**: faire un mini “spike” comparatif (2–3 jours) basé sur:
  - 1 appel entrant
  - capture audio → ASR
  - retour audio bot
  - mesure latence bout‑en‑bout

## Mini-matrice (à remplir)

| Solution | Streaming caller→server | Format audio | Retour audio custom | Latence observée | Coût/min | RGPD | Notes |
|---|---|---|---|---|---|---|---|
| Twilio | Oui | 8k μ-law (souvent) | Selon mode | TBD | Variable/pays | TBD | Mature |
| Vonage | Oui | PSTN 8k + Internet calling | Selon mode | TBD | Variable/pays | TBD | Alternative directe |
| Telnyx | Oui | SIP/PSTN | Oui | TBD | ≈ $0.007/min (US min) | TBD | SIP-friendly |
| SignalWire | Oui | SIP/WebRTC/PSTN | Oui | TBD | $0.008/min (US local outbound) | TBD | Pricing clair |
| Plivo | À vérifier | PSTN | À vérifier | TBD | Variable/pays (TN: $1.201/min “starts at”) | TBD | Plus enterprise |
| Amazon Connect | Oui (contact-center) | Géré par AWS | Oui | TBD | Multi-composants | TBD | Déploiement AWS |
| Asterisk (self) | Oui (RTP) | Contrôlable | Oui | TBD | trunk+infra | TBD | DevOps lourd |

## Estimation coût par appel sortant (méthode)

Le coût d’un appel sortant dépend surtout de:
- pays/destination (landline vs mobile),
- type de numéro (local vs toll-free),
- durée moyenne,
- options (AMD, enregistrement, transcription),
- et parfois de frais fixes (numéro/mois, ou numéro/jour).

### Formule générique

Soit $D$ = durée (minutes).

`cout_appel ≈ D * (cout_plateforme_par_min + cout_telecom_destination_par_min) + options + (frais_fixes / nb_appels)`

### Exemple A — US, 5 minutes (Amazon Connect, a la carte)

- Variable: $5 * (0.018 + 0.0048) = $0.114
- Fixe numéro: $0.030/jour → à amortir (ex: 30 appels/jour ⇒ $0.001/appel)

Total ≈ **$0.115** par appel de 5 min (hors taxes/surcharges).

### Exemple B — US, 5 minutes (Telnyx, ordre de grandeur minimal)

- Telnyx Voice API: $0.002/min
- Telnyx SIP Trunking outbound (international calls starting): $0.005/min

Variable: $5 * (0.002 + 0.005) = **$0.035** (minimum annoncé, selon destination exacte)

### Exemple C — Tunisie, 3 minutes (Vonage / Plivo — valeurs affichées sur leurs pages)

- Vonage (TN): landline “from €1.30085/min” ⇒ 3 min ≈ **€3.90**
- Plivo (TN): PSTN “starts at $1.20100/min” ⇒ 3 min ≈ **$3.60**

Ces exemples montrent que la destination (Tunisie vs US) change tout. Pour trancher, il faut figer le pays cible et le mix mobile/landline.
