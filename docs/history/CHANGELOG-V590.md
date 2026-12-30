# CHANGELOG V5.9.0 (lot 7) — base V5.8.0
## MS-08/MS-09 : sessions d'écriture isolées
- `POST /api/jobs` (création de session) accepte `lease` (identifiant d'une réservation d'isolation active du dépôt web) : la session s'exécute **dans le worktree** (cwd), le prompt rappelle le périmètre réservé et l'interdiction de changer de branche/pousser ; le job mémorise `lease`.
- **Nouveau garde-fou** : une session `workspace-write` sur la branche protégée du dépôt (main/master/develop/trunk/release) sans `lease` est **refusée** avec message explicite. Les sessions lecture seule ne changent pas.
- Réservation inconnue, libérée ou d'un autre dépôt, ou cible Android : refusé.
## Limites
Pas encore de champ `lease` dans les formulaires de l'UI historique (API seulement) ; aucune fusion automatique : le travail reste dans la branche `studio/...` pour revue humaine.
## Comportement modifié (à savoir)
Un flux d'écriture existant qui visait directement `main`/`master` est désormais bloqué tant qu'aucun worktree n'est utilisé (voulu par MS-09).
