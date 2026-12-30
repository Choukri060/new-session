# new-session — MathSpace Studio (Command Center)

Outil local (Python 3.11+, bibliothèque standard) pour piloter le développement de MathSpace : 26 missions de coordination, 120 Skills, Control Kit G01–G08, agents CLI (Claude / Codex / OpenCode / Ollama), isolation par worktrees, aperçu local, Scan Studio, synchronisation USB. Fonctionne sur Windows, Linux et Android (Termux).
Interface FR + AR, serveur lié à `127.0.0.1` uniquement, jeton local obligatoire.

## Contenu
| Dossier | Rôle |
|---|---|
| `studio/` | **Source de vérité** : `MathSpace-AI-Command-Center-V640.py` (version courante V6.4.0), `tests/`, `selftest/`, `diffs/` (chaîne V5.2.0 → V6.4.0), `SHA256SUMS.txt`, CHANGELOG/HANDOFF courants |
| `packaging/termux/` | Installateur Android/Termux (mode rapide direct, mode complet Ubuntu-proot + outils IA) et README arabe |
| `packaging/windows/` | `START-WINDOWS.ps1`, installateur d'outils IA, README arabe |
| `site-card/` | Carte cachée « Développement du site » (3 clics sur le logo) pour le site |
| `releases/V520/` | Livrable V5.2.0 **gelé** destiné à la reprise par ChatGPT (ne pas modifier) |
| `docs/history/` | CHANGELOG / HANDOFF de chaque lot (V5.2.0 → V6.3.0) |

## Démarrer
```bash
# PC (Windows PowerShell, depuis le dossier du paquet)   -> .\START-WINDOWS.ps1
# Linux / test rapide :
python3 studio/MathSpace-AI-Command-Center-V640.py --repo <dépôt MathSpace> --no-browser
./build-packages.sh        # construit dist/MathSpace-Termux-V640.zip et dist/MathSpace-Windows-V640.zip
```

## Tests
```bash
cd studio
python3 -m unittest discover -s tests -t .                       # 61 tests, données synthétiques, CLI factices
python3 selftest/selftest_api.py --out /tmp/rapport              # toutes les routes, instance isolée
MS_CHROMIUM=<chromium> python3 -m unittest tests.test_v600_ui    # UI réelle (Playwright requis)
```

## État honnête
- Testé : Linux (suite ci-dessus, Chromium headless), **Termux sur un vrai téléphone** : mode rapide, interface, auto-test API (61 PASS / 24 REJECTED / 0 FAIL).
- **Non testé** : Windows réel (`START-WINDOWS.ps1`), mode complet Termux (Ubuntu-proot + outils IA, correctif `--bind` non vérifié sur appareil), authentification réelle des CLI, première mission réelle de bout en bout, régression historique V5.1.1.
- Aucune donnée d'élèves, clé, jeton ni matériel de signature dans ce dépôt. Le dossier `Command-Center-Sessions` (états, sauvegardes) ne doit jamais être commité.
- Règles : lecture seule par défaut ; pas de push/merge/déploiement automatiques ; aucune connexion simulée ; écriture seulement dans un worktree isolé.
