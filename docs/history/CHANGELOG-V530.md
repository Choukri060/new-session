# CHANGELOG V5.3.0 (lot 1) — base : V5.2.0 (gelé, sha256 03d810d0…e729eb)
## Ajouté — MS-07 Registre multi-projets (PARTIEL)
- `projects_action` : detect | add | refresh | remove | update ; routes `GET /projects` (page), `GET/POST /api/projects`.
- Détection : type Gradle / webview-assets-apk / web / python ; Android B (`mathspacenative`) refusé ; fichiers de signature/secrets jamais lus.
- Le dossier de sessions du Studio (`Command-Center-Sessions`) est exclu des candidats (données élèves).
- Option `--state-dir` (dossier d'état isolé pour les tests).
## Inchangé
Les 26 missions, modules, outils, cas d'acceptation, formats de données V5.1.1/V5.1.2/V5.2.0.
## Non fait dans ce lot
MS-07 : liaison aux outils/aperçu, résolution S01, lien depuis l'UI principale. MS-08, 09, 14 et tout P1/P2 : NOT_STARTED.
