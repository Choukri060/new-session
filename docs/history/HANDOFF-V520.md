# HANDOFF — pour ChatGPT / reprise

Base : V5.1.1 `855f207bc231db2342e9274501874bf13e5caca346f8d77ba6bd804792b2ccfc` (138 définitions).
Nouveau : `MathSpace-AI-Command-Center-V520.py` `03d810d0362eec6753390039717a994cdb1d590ccff92676a9828fd856e729eb` (152 définitions, 0 supprimée).
Registre des 26 missions : **inchangé** (égalité Python de COORD_PROGRAM, mêmes IDs/propriétaires/dépendances). Aucune mission, objectif G01–G08 ou Skill modifié ; aucun statut Control Kit touché.

## Fait (avec preuves → CHANGELOG.md, TESTS.md)
MS-03 (côté serveur), MS-04 (nouveau type `webview-assets-apk`), MS-06 (classification, HEAD/branche, API), MS-13 (verrou, schéma, sauvegarde datée, interruption durable), MS-20 (jetons sur tous les GET), détection des repères de scan avec table sombre, arrêt par groupe de processus, mode Termux (proot) livré non testé. 18 tests automatisés PASS synthétique.

## Pas fait / à reprendre
MS-02 (test réel Windows), MS-05 (polling/seuils), MS-07 à MS-12, MS-14 à MS-16, MS-17 compagnon, MS-18 hors scan, MS-19. UI : affichage de l'erreur à côté du champ Android, bouton Candidats, affichage de failure_kind/HEAD.

## Propriétaires / fichiers réservés
Aucune réservation prise ni modifiée. Un seul fichier de code touché : le .py (copie distincte, la base n'est pas écrasée). Aucun fichier du dépôt Web, d'Android A, ni de `Command-Center-Sessions` n'a été touché.

## État Web / Android
Web : rien modifié sur le site (priorité inchangée : tâches du site d'abord ; aucun des correctifs ci-dessus ne bloque le travail Web). Android A : aucune source fournie ; liaison possible sans Gradle, identité A à confirmer localement (message explicite si non confirmée).

## Prochain CONT précis
1. Sur le PC : `.\START-WINDOWS.ps1` puis T01 ; lancer une petite session Codex puis Claude (T02) et noter `failure_kind` renvoyé par `/api/job?id=…`.
2. Lier Application A via « Lier Android » (dossier APK/assets/patch) ; vérifier `identity.verified`.
3. Ensuite seulement : MS-07 (registre multi-projets) puis MS-08 (cycle CONT) — ne pas les fusionner avec l'UI.
4. Ne rien transmettre : `Command-Center-Sessions/` (dont `backups/`), le ZIP brut d'Android A, secrets, données d'élèves.

## Rappel d'honnêteté
Aucun test réel (Windows, téléphone, fournisseurs, appareil Android) n'a été exécuté. Les ✔ ci-dessus sont des PASS synthétiques sur Linux.
