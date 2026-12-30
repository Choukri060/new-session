# CHANGELOG V5.7.0 (lot 5) — base V5.6.0
## MS-10 Statut réel des agents (PARTIEL, API)
- `GET/POST /api/agents` (jeton). États : ABSENT, BROKEN, INSTALLED (authentification **non prouvée**), CONNECTED (sonde réelle réussie, avec date), AUTH_REQUIRED, FAILED ; Ollama RUNNING/INSTALLED_NOT_RUNNING/ABSENT (API locale 127.0.0.1:11434) ; Qwen via les modèles Ollama ; ChatGPT = LINK_ONLY ou API_CONFIGURED_UNTESTED (clé API ≠ abonnement ChatGPT, valeurs jamais renvoyées).
- Action `probe` (claude/codex/opencode) : consentement obligatoire, message fixe « Reply with exactly: OK », exécuté hors dépôt (dossier d'état), lecture seule ; CONNECTED seulement si exit 0 **et** réponse OK. Résultat gardé dans `agents-v57.json` (sans sortie complète).
- Aucune réinstallation d'outil ; aucune connexion simulée.
## Corrigé
- V5.4.0 avait introduit une fonction `job_tail` homonyme qui masquait l'existante (limite 6000→4000 pour la classification d'échec) ; renommée `mission_tail`.
## Non fait
UI du statut, sonde ChatGPT API, sonde Ollama par génération, MS-11+.
