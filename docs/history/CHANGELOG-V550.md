# CHANGELOG V5.5.0 (lot 3) — base V5.4.0
## MS-09 Isolation / prévention des conflits (PARTIEL, API seulement)
- `GET/POST /api/isolation` (jeton local requis). Actions : `list`, `plan` (aucune création), `create` (confirmation requise), `check`, `release` (confirmation requise).
- `create` : branche locale `studio/<mission>-<horodatage>` + `git worktree` **hors du dépôt** (`<état>/worktrees/`), partant du HEAD ; le dépôt principal (branche, HEAD, fichiers) n'est pas touché. Jamais de push, fusion, PR, publication ni checkout sur `main`.
- Réservation des périmètres d'écriture : deux réservations actives sur des chemins qui se chevauchent sont refusées (écrivain unique par chemin partagé). Chemins absolus ou avec `..` refusés.
- `release` : refusée si le worktree est modifié ou illisible ; sans `--force` ; la **branche et ses commits sont conservés** (aucune suppression de branche).
- Registre `isolation-v55.json` (schema=1) ; s'il est corrompu il n'est pas écrasé.
## Corrigé pendant le lot
- `iso_norm` utilisait `lstrip('./')` (retirait des caractères, transformait `../x` en `x`) ; remplacé par un retrait du seul préfixe `./`, détecté par test.
## Non fait
Branchement automatique des sessions en écriture sur un worktree, UI, protection côté Android (A01+), MS-14 aperçu, P1/P2.
