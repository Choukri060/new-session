# CHANGELOG V5.8.0 (lot 6) — base V5.7.0
## Page « Studio » (`/studio`) — interface pour les lots V5.4–V5.7
- Quatre panneaux (thème galactique, FR + AR, pas de défilement global, grille responsive, panneaux défilants) : **CONT** (plan sans envoi, puis lancement d'audit avec consentement), **Agents** (statuts réels + sonde avec consentement), **Isolation** (plan/créer/libérer), **Aperçu local** (démarrer/arrêter).
- Liens ajoutés dans l'en-tête de Mission Control et de la page Projets (aucune fonction existante retirée).
- Tout passe par les API existantes (jeton local, confirmations) ; DOM construit en `textContent` (pas d'injection HTML).
## Non fait
Affichage `failure_kind` dans les onglets historiques, iframe d'aperçu, MS-11+.
