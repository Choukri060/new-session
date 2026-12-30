# HANDOFF V5.3.0 lot 1
- V520 = livrable gelé pour ChatGPT (ZIP séparé). V530 = fichier distinct ; diff : `diffs/V520_to_V530.patch`.
- Tests (synthétiques, dossiers temporaires, CLI factices) : `python3 -m unittest discover -s tests -t .` → 32 exécutés, OK, 1 ignoré. V520 sur V530 : 18/18. Régression historique : 35/35 + 5/6 UI (identique à V511/V520).
- NOT_TESTED : Windows réel, PowerShell (START-WINDOWS.ps1, INSTALL-AI-TOOLS-WINDOWS.ps1), Termux/téléphone, authentification réelle des CLI, ADB.
- Connu non corrigé : SCAN_LOCK jusqu'à 100 s ; `written=='result'` peut donner 0.125 ; `/capture/<id>.png` non authentifié ; l'UI n'affiche pas failure_kind.
- Aucun push, déploiement, secret, jeton, signature ni donnée élève inclus.
- Suite (CONT) : MS-08 → MS-09 → MS-14, puis P1/P2.
