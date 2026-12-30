# HANDOFF V5.6.0 lot 4
- Tests : `python3 -m unittest discover -s tests -t .` → 50 exécutés, OK, 1 ignoré (Playwright). Nouveaux : tests/test_v560.py (7, dont serveur réel).
- MS-14 PARTIAL (API testée, pas d'UI). Scan : SCAN_LOCK, 0.125, capture sans jeton → corrigés (tests synthétiques ; aucune photo réelle de copie).
- NOT_RUN : régression historique (harnais indisponible). NOT_TESTED : Windows, Termux, ADB, auth réelle des CLI.
- Les autres appels worker (reprocess/pdf) tiennent encore SCAN_LOCK : à traiter.
