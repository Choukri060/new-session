# CHANGELOG V5.6.0 (lot 4) — base V5.5.0
## MS-14 Aperçu local (PARTIEL, API)
- `GET/POST /api/preview` (jeton) : `list`, `start` (confirmation), `stop`. Serveur statique en lecture seule lié à **127.0.0.1** (port libre), contrôle du Host, un aperçu par projet (max 4).
- Jamais servis : fichiers/dossiers cachés (`.env`, `.git`…), noms de secrets/signature (`*.jks`, `google-services.json`…), liens symboliques, `..`, dossier d'état du Studio. Pas de listing de dossier.
## Corrections Scan / sécurité
- `/capture/<id>.png` exigeait aucune autorisation : jeton requis (en-tête ou `?t=`, l'UI Lab Web/Android l'ajoute).
- `SCAN_LOCK` n'est plus tenu pendant l'appel du worker d'image (jusqu'à 100 s) : enregistrement → traitement hors verrou → fusion ; l'état Scan reste lisible, pas de doublon.
- Note « result » : si la moitié du barème n'est pas un multiple de 0,25 (ex. 0,125), la notation est **refusée** avec message (aucun arrondi inventé) au lieu d'écrire 0,125.
## Non fait
UI (boutons aperçu/CONT/isolation), affichage de `failure_kind` dans l'UI, iframe d'aperçu, aperçu Android, MS-10+ .
