# CHANGELOG V6.1.0 (lot 9) — base V6.0.0
Retour utilisateur (captures téléphone) : garder la logique de la page web (barre latérale à boutons) et comprimer les boutons pour éviter le défilement horizontal, sur deux rangées.
- Téléphone (≤700 px) : **barre latérale verticale conservée** (88 px, icône + libellé qui passe à la ligne) ; les boutons d'outils (ChatGPT, Claude, …) passent sur **deux rangées** sans défilement horizontal ; barre de recherche/actions compactée.
- Sélecteur d'agent vide → « (aucun agent détecté) ». Étiquette d'en-tête : V6.1.
- Tests UI : desktop 1280×800, téléphone 412×915 et 360×740 (sidebar verticale < 100 px, ≤ 2 rangées de boutons, pas de débordement horizontal).
## Non fait
Autres vues historiques non repensées pour mobile ; libellé « PaddleOCR » coupé en deux lignes à 360 px.
