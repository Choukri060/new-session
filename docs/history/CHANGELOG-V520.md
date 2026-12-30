# CHANGELOG — MathSpace AI Command Center V5.2.0 (cumulatif sur V5.1.1)

Base reçue : `MathSpace-AI-Command-Center-V511-Windows-Fix1.py`, SHA-256 `855f207bc231db2342e9274501874bf13e5caca346f8d77ba6bd804792b2ccfc`, 138 définitions de premier niveau (identique à la base de la passation).
Nouveau : `MathSpace-AI-Command-Center-V520.py`, SHA-256 `03d810d0362eec6753390039717a994cdb1d590ccff92676a9828fd856e729eb`, 152 définitions : **138 conservées (aucune supprimée), 14 ajoutées**.
Inchangés (comparés par égalité en Python) : `COORD_PROGRAM` (26 missions, IDs, propriétaires, dépendances), `MODULES`, `LEVELS`, `TOOLS`, `ACCEPTANCE_CASES`, `COMMANDS`, `TERMINAL_COMMANDS`, `AGENTS`, `WORK_AGENTS`, `RULES`. L'interface HTML ne change que de 58 caractères (envoi du jeton sur 2 requêtes GET).
Aucun changement de schéma de données existant. Retour arrière : relancer l'ancien .py ; les sauvegardes datées sont dans `Command-Center-Sessions/backups/`.

**Aucun point n'est déclaré FIXED sans test.** « Synthétique » = données/CLI factices sur Linux ; « réel » = appareil/PC/fournisseur réel (aucun test réel n'a été possible).

## Bilan MS-01 … MS-20

```
ID : MS-01   État : PARTIAL
Cause confirmée : lancement fragile (chemin relatif, fichier absent, port).
Fichiers/fonctions : START-WINDOWS.ps1 (nouveau) ; studio_boot()/main() affichent dépôt + dossier des sessions.
Tests exécutés : aucun sur Windows (PowerShell indisponible ici). Python : refus 2e instance testé (synthétique).
Tests restant à faire : T01 sur Windows 5.1 avec chemin contenant espaces/accents.
Impact : aucun sur les données.  Prochaine action : propriétaire exécute START-WINDOWS.ps1.

ID : MS-02   État : NOT_STARTED (correctif V5.1.1 conservé tel quel)
Cause : exige Windows réel (.cmd/.bat, stdin UTF-8, Codex/Claude/OpenCode authentifiés).
Fichiers : fixed_cli()/run() inchangés ; pas de shell=True réintroduit.
Tests restant : T02 réel.

ID : MS-03   État : PARTIAL
Cause confirmée : android_config() levait « Champ invalide: path » via string() sur champ vide.
Fichiers : class FieldError, android_config(), android_candidates(), route GET /api/android-candidates, Handler.do_POST (renvoie {error, field}).
Tests : synthétique PASS (champ vide/absent/espaces, dossier inexistant, dépôt Web ou parent/enfant refusés ; HTTP 400 avec field='path').
Restant : l'UI n'affiche pas encore l'erreur à côté du champ ni un bouton « Candidats » (API prête, UI NON modifiée). Pas de recherche récursive de C: (profondeur ≤2 sous les dossiers connus).

ID : MS-04   État : PARTIAL
Cause confirmée : android_repo/android_config/coord_android exigeaient Gradle + applicationId.
Fichiers : android_kind(), android_identity(), android_info(), bounded_files(), android_repo(), android_config(), coord_android().
Comportement : type `gradle` (inchangé) ou `webview-assets-apk` (≥1 .apk ou patch_*.py). Identité A « confirmée » seulement si `com.choukrisadiki.mathspace` apparaît en clair dans des textes ≤200 Ko et que B (`mathspacenative`) n'apparaît pas ; sinon la liaison est enregistrée mais les missions A restent bloquées (message explicite). B seul : refusé. Empreinte SHA-256 des APK (≤150 Mo). Fichiers de secrets (.jks, .keystore, local.properties, google-services.json, .env…) jamais listés, lus ni hachés.
Tests : synthétique PASS (gradle, webview, B seul, inconnu, secrets exclus, HTTP).
Restant / limites : non testé avec la vraie archive A (non fournie) ; le manifeste binaire et le certificat de l'APK ne sont PAS analysés ; dev_snapshot/terminal « git » exigent une racine Git (un dossier WebView sans Git y apparaît « bloqué ») ; les consommateurs (queue, conversations, orchestration) utilisent android_repo() mais n'ont été testés qu'à travers lui.

ID : MS-05   État : PARTIAL
Fichiers : system() ajoute `at` et `kind:'instant'`.
Restant : polling borné/backoff/onglets masqués, seuils, pause/reprise, mesure Studio vs autres processus : NON faits. Aucun gain annoncé.

ID : MS-06   État : PARTIAL
Cause : échecs non distingués ; exit/HEAD absents des sessions.
Fichiers : classify_failure(), job_tail(), git_head(), worker_job(), job_detail() (champ failure_kind), job_list() (+error_kind, head, branch), new_job().
Classes : success / interrupted / timeout / launch / auth / quota / network / sandbox / tool-error (heuristique textuelle, pas une preuve). Un échec n'est jamais « success » (testé).
Tests : synthétique PASS, y compris session réelle via l'API avec un faux CLI `codex` (401 → failure_kind=auth, exit=1, HEAD/branche enregistrés).
Restant : l'UI n'affiche pas encore failure_kind/HEAD (visibles via l'API) ; le flux stdout progressif et arrêt/retry préexistaient, non modifiés.

ID : MS-07 … MS-12   État : NOT_STARTED (MS-09 : seulement l'arrêt par groupe de processus POSIX, voir « Autres corrections »)
Raison : changements d'architecture (registre multi-projets, cycle CONT, worktrees isolés, PTY, planification) ; la passation interdit de reconstruire le Studio et exige des preuves réelles que je ne peux pas produire ici. À traiter ensuite un par un, MS-07 puis MS-08 d'abord.

ID : MS-13   État : PARTIAL
Fichiers : studio_boot(), backup_state(), mark_interrupted(), pid_alive() ; main() (verrou libéré à l'arrêt).
Comportement : verrou `studio.lock` (une seule instance écrivaine par dossier d'état ; pid_alive via OpenProcess sous Windows, jamais os.kill) ; `schema.json` (version Studio, schéma 1, historique) ; sauvegarde datée des JSON (≤5 Mo chacun, 200 Mo au total ; ni logs ni originaux de scans) dans `backups/AAAAMMJJ-HHMMSS/` à la première ouverture d'une nouvelle version ; sessions « running » laissées par un arrêt → « interrupted » durable, jamais relancées.
Tests : synthétique PASS. NON testé sur le vrai dossier V5.1.1 de l'utilisateur. Un verrou périmé dont le PID est réutilisé bloque le démarrage : message indiquant le fichier à supprimer.
Restant : import/export sélectif du registre, verrou inter-processus fin des registres.
ATTENTION confidentialité : `backups/` copie des JSON (index de scans, notes). Ne jamais l'envoyer à un fournisseur ou au cloud.

ID : MS-14 … MS-16   État : NOT_STARTED
Raison : nécessitent preview locale servie, APK/ADB réels, navigateur réel sur le dépôt Web (non disponible).

ID : MS-17   État : PARTIAL
Livré : mode « Termux autonome » via proot Ubuntu (install-termux.sh, setup-ubuntu.sh, run.sh), MATHSPACE_PHONE=1 : pont USB désactivé avec message clair, lecture CPU/RAM Linux, Chromium --no-sandbox, pas d'ouverture de navigateur.
Tests : AUCUN sur un téléphone (bash -n seulement). Le mode « compagnon PC » n'est PAS commencé. Ne pas considérer START-TERMUX comme validé.

ID : MS-18   État : PARTIAL
Corrigé : détection des 4 repères échouait si la table était plus sombre que la feuille (RETR_EXTERNAL → RETR_LIST dans scan_worker). Test synthétique PASS (0 → 4 repères, méthode four-markers, QR lu).
Restant : OCR manuscrit, caméra réelle, classement/dédoublonnage étendus, politique d'arrondi des 25 % (written=='result' peut donner 0,125 si max=0,25) — NON traités.

ID : MS-19   État : NOT_STARTED   (sync USB inchangée ; désactivée seulement en mode téléphone)

ID : MS-20   État : PARTIAL
Corrigé : (1) crash sur en-tête X-MS-Token non ASCII (compare_digest) ; (2) 10 routes GET (/api/jobs, job, queue, state, commands, thread, workflows, skills, skill-audit, captures) répondaient sans jeton : désormais 403 sans jeton (test de toutes les routes API) ; (3) Host `localhost` accepté, Origin aligné ; (4) KeyError/RuntimeError renvoient du JSON 400 au lieu de couper la connexion ; (5) secrets Android exclus (MS-04).
Restant : `/capture/<id>.png` reste sans jeton (balise <img>; id aléatoire 128 bits) ; SCAN_LOCK tenu jusqu'à 100 s ; minimisation d'environnement des sous-processus CLI non revue ; pas d'audit complet par rôle.
```

## Autres corrections (hors liste MS)
- `stop_process` (POSIX) : arrêt du groupe de processus (SIGTERM puis SIGKILL) ; sous Windows inchangé (taskkill /T). Les CLI lancent leurs enfants dans une nouvelle session. Test synthétique PASS.
- `--port` lit aussi `MATHSPACE_PORT`.
- Version affichée : V5.2.0.
