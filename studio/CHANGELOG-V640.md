# CHANGELOG V6.4.0 (lot 12) — base V6.3.0
Retour utilisateur (captures téléphone réel) :
- Menu latéral : les noms de deux mots (Mission Control, Studio Terminal…) se coupent en **deux lignes, un mot sous l'autre** sur téléphone (inline sur PC) ; plus de libellé collé au bord. `text-size-adjust` fixé pour éviter le grossissement automatique des polices.
- Auto-test : `find_script` plantait quand le dossier courant avait été supprimé (`getcwd`), cas rencontré après `rm -rf ~/ms-pkg` depuis ce dossier. Corrigé + testé (cwd supprimé).
- Instruction de mise à jour : faire `cd ~` avant de supprimer `~/ms-pkg`.
