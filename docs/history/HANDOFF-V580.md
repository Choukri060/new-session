# HANDOFF V5.8.0 lot 6
- Tests : `python3 -m unittest discover -s tests -t .` → 56 exécutés, OK, 2 ignorés sans Playwright. UI : `MS_CHROMIUM=<chemin chromium> python -m unittest tests.test_v580_ui` (Chromium réel headless, 1280×800 et 390×844 : aucune erreur console/HTTP, pas de débordement horizontal, body overflow hidden) → OK.
- NOT_RUN : régression historique. NOT_TESTED : Windows, Termux, vrai téléphone, auth réelle des CLI, RTL visuel arabe (non relu à l'œil).
