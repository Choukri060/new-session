# CHANGELOG V6.0.0 (lot 8) — base V5.9.0
Retour utilisateur (capture téléphone) : la page `/studio` ressemblait peu à l'interface d'origine.
- Nouveau menu **Studio+** dans Mission Control (même thème, même barre latérale) qui intègre CONT, agents, isolation et aperçu (iframe same-origin de `/studio?embed=1`, en-tête masqué ; non reconstruite à chaque rafraîchissement).
- Téléphone (≤700 px) : la barre latérale d'icônes identiques et sans nom devient une **barre d'onglets horizontale avec libellés**.
- `/studio` est le seul document pouvant être encadré (X-Frame-Options SAMEORIGIN, frame-ancestors 'self') ; toutes les autres pages restent DENY.
- Le lanceur Termux ouvre maintenant `/` (interface d'origine).
- Tests : glob des scripts élargi à V*.py ; nouveau tests/test_v600_ui.py (Chromium réel, 1280×800 et 412×915, aucune erreur console/HTTP).
## Non fait
Les vues historiques (Scan, Sync, etc.) n'ont pas été re-conçues pour mobile au-delà de la barre d'onglets ; l'étiquette d'en-tête affiche encore « V5.1.1 ».
