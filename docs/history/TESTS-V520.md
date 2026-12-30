# TESTS — V5.2.0

Environnement des tests exécutés : Linux (conteneur), Python 3.13, OpenCV 5.1 headless, Chromium (Playwright) ; **pas de Windows, pas de téléphone, pas de PowerShell, pas de fournisseur IA contacté**. Horodatage : 2026-12-09.
Légende : PASS réel · PASS synthétique · FAIL · NOT_TESTED · BLOCKED.

## Reproduire
```
cd <dossier contenant MathSpace-AI-Command-Center-V520.py>
python -m unittest tests.test_v520 -v        # 18 tests, ~5 s, exit 0 attendu
```
Résultat observé : `Ran 18 tests ... OK` (exit 0), aussi lancé avec `-W error::ResourceWarning`.
Mock : un faux CLI `codex` (script shell) simule un échec 401 ; les autres tests utilisent des dossiers temporaires et un dépôt Git factice.

## Tests automatisés (tous PASS synthétique)
| Test | Couvre |
|---|---|
| test_token_non_ascii | MS-20 : plus de TypeError |
| test_all_get_routes_need_token | MS-20 : 17 routes API GET → 403 sans jeton / 200 avec |
| test_post_needs_token_and_origin, test_bad_host_rejected_localhost_ok | MS-20 : jeton, Origin, Host |
| test_classify_failure, test_failed_session_is_classified_and_never_success | MS-06 (faux CLI) |
| test_android_kinds_and_identity, test_android_config_errors_are_field_errors, test_secret_files_never_listed, test_candidates_exclude_web_repo | MS-03, MS-04 |
| test_android_link_field_error_over_http, test_android_link_webview_over_http | MS-03, MS-04 via HTTP |
| test_boot_lock_backup_interrupted, test_state_schema_and_backup_on_disk, test_second_instance_refused | MS-13 |
| test_stop_process_kills_children | arrêt sans processus orphelin (POSIX) |
| test_scan_markers_with_dark_desk | MS-18 : 4 repères avec table sombre |
| test_invalid_post_body_is_json_error | réponses JSON d'erreur |

Vérifications manuelles supplémentaires (V5.1.2 puis V5.2.0) : analyse statique pyflakes sans alerte ; `node --check` des 7 scripts de l'interface ; chargement de la page dans Chromium (390×844) sans erreur console ni réponse ≥ 400 ; mode `MATHSPACE_PHONE=1` (pont USB refusé avec message, CPU/RAM lus).

## Section 8 de la passation
| Test | Statut | Note |
|---|---|---|
| T01 Démarrage Win 5.1 | NOT_TESTED | START-WINDOWS.ps1 écrit, jamais exécuté |
| T02 Windows CLI | NOT_TESTED | exige Windows + CLI authentifiés ; correctif V5.1.1 conservé |
| T03 Migration | PASS synthétique (partiel) | sauvegarde/lock/interruption ; pas testé sur le vrai dossier d'état |
| T04 Projets | PASS synthétique (partiel) | A non-Gradle détecté, B refusé, erreurs de champ ; Cosmos/Install et archive A réelle non testés |
| T05 CONT | NOT_TESTED | non modifié |
| T06 Exécution Web | NOT_TESTED | non commencé (MS-09) |
| T07 Preview | NOT_TESTED | non commencé (MS-14) |
| T08 Android A | NOT_TESTED / BLOCKED | pas d'appareil ni d'archive |
| T09 Mobile | NOT_TESTED | mode Termux jamais lancé sur téléphone ; compagnon non commencé |
| T10 Régression V4.7–V5.1.1 | PASS synthétique (partiel) | suite historique reçue puis exécutée : 35/35 unitaires et 5/6 scripts UI sur V5.1.1 **et** sur V5.2.0 (identiques) ; `v50_ui` échoue sur V5.1.1 aussi (vue par défaut modifiée par V5.1) et passe avec 1 ligne de navigation. Détails : REGRESSION-V520.md. Les 7 tests Windows du correctif V5.1.1 ne sont pas dans l'archive : NOT_TESTED. « Un nom conservé ne garantit pas la fonction. » |
| T11 Ressources | PARTIAL | arrêt sans orphelin PASS synthétique ; mesures CPU/RAM/temps NON faites |
| T12 Confidentialité | PARTIAL | données 100 % synthétiques ; secrets Android jamais lus ; revue complète non faite |

## Erreurs non résolues / non exécuté
Voir CHANGELOG (« Restant »). Aucun test n'a été supprimé ni modifié pour passer ; deux erreurs de test écrites par moi (extension .bin pour imwrite, fichier non fermé) ont été corrigées dans le test, pas dans le code.
