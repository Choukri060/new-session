# CHANGELOG V6.3.0 (lot 11) — base V6.2.0
## Téléphone (≤700 px) — retour utilisateur
- **Un seul bandeau** en haut : π · recherche · ↻ · ⚗ · Projets · ● état · Site ; puis **deux rangées** d'outils (7 + 6). En-tête ≈ 100 px (avant ≈ 130–280 px). Les textes (« Actualiser », « Diagnostics », version, « Serveur local connecté ») deviennent des icônes/pastille ; la pastille garde sa couleur d'état.
- **Barre latérale 58 px** : icône au-dessus, libellé en 8 px ; les noms à plusieurs mots passent à la ligne (un mot par ligne).
## Auto-test (nouveau dossier `selftest/`)
- `selftest_api.py` (bibliothèque standard, fonctionne dans Termux) : démarre une instance **isolée** (dépôt synthétique, état temporaire, aucun CLI d'agent visible) et teste toutes les pages et routes : JSON valide, 403 sans jeton, Host/Origin étrangers refusés, entrées invalides → message 4xx (jamais 5xx), serveur vivant à la fin. Résultat sur cette machine : 61 PASS, 24 REJECTED (validation normale), 0 FAIL.
- `selftest_ui.py` (Playwright + Chromium, PC) : clique chaque bouton de chaque vue (outils, 26 vues, Studio+, /projects) et classe : OK_NETWORK, OK_UI (écran/valeur/téléchargement/presse-papiers), REJECTED, NO_EFFECT, DISABLED, JS_ERROR, SERVER_ERROR. Résultat : 0 JS_ERROR, 0 SERVER_ERROR ; 4 NO_EFFECT bénins (choix déjà actif, onglet déjà actif, « Stop » sans session, « 4 coins » sans points).
- Limites : les boutons « désactivés » (29) attendent une condition (session, consentement, sélection) et ne sont pas exercés ; les actions réelles vers un fournisseur ne sont jamais déclenchées (aucun consentement coché) ; le crawler ne remplit pas les formulaires avec des données utiles.
## Constats utiles
- Les erreurs de validation (ex. « Champ invalide: verdict ») restent peu parlantes dans l'UI historique (déjà noté).
- « Préparer la mission » (Queue) ne fait rien et n'affiche rien si aucune mission n'est choisie.
