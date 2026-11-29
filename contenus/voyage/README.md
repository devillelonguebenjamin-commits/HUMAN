# Mode Voyage : contenu

Fabriqué par `outils/construire_voyage.py` (28/11/2026). Le script écrit `voyage_v1.json` et sa copie dans les ressources du cœur de l'application.

## Statut des données (à lire avant publication)

| Donnée | Statut |
|---|---|
| 112 dans les 26 pays de l'Union européenne (hors France) | Règle européenne : numéro d'urgence unique valable dans toute l'Union. Marqué vérifié |
| Numéros nationaux hors UE (40 pays), et compléments pour l'Espagne et la Grèce | **Vérifiés le 29/11/2026** sur les fiches Conseils aux voyageurs (diplomatie.gouv.fr) : 115 numéros sur 146 confirmés, 47 pays sur 66 entièrement confirmés. Les 31 numéros que les fiches ne citent pas restent « À confirmer » (Algérie et Pérou n'ont aucun numéro sur leur fiche). Revérifier avant chaque version : `python3 outils/verifier_numeros_voyage.py` |
| Traductions des 20 phrases en 10 langues | Rédigées par l'assistant, **non relues**. L'application affiche « Traduction en cours de relecture ». Faire relire chaque langue par un locuteur natif, puis passer `relu` à vrai |
| Liste de départ | Conseils généraux. Délai de la carte européenne d'assurance maladie [A VERIFIER] sur ameli.fr |

## Gratuit et premium

- **Gratuit** (protège) : numéros d'urgence du pays, 11 phrases vitales (aide, ambulance, police, incendie, perte de connaissance, blessure, médecin, hôpital, allergie grave, enfant disparu, « je ne parle pas votre langue »), Ariane, conseils aux voyageurs, proche prévenu.
- **Premium** : 9 phrases pratiques (pharmacie, diabète, grossesse, médicament, passeport perdu, vol, ambassade, perdu, adresse), liste de départ complète, dossier de voyage chiffré (Face ID) avec fiche santé traduite.

## Avocat du diable

- Un numéro d'urgence faux est pire que pas de numéro : tant qu'un pays n'est pas vérifié, l'application le dit, et le bouton « Conseils aux voyageurs » reste visible.
- La vérification a trouvé une erreur de mémoire : la police de Madagascar est le 17, pas le 117. Et des précisions : à Andorre, urgences médicales au 116 ; en Turquie, police 155 ; à Maurice, pompiers 995 ou 115. Le premier numéro affiché est désormais, partout où c'est possible, un numéro confirmé par la fiche.
- Une traduction approximative dans une urgence médicale peut tromper un soignant : relecture native obligatoire avant la sortie publique.
