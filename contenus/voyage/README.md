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

## Ambassades et consulats (`ambassades_v1.json`)

Fabriqué par `outils/construire_ambassades.py`, à relancer chaque année ou avant une version publique.
- **Liste, adresses, téléphones, sites** : fiches Conseils aux voyageurs actuelles (diplomatie.gouv.fr, rubrique « contacts utiles »). Un poste absent de la fiche, donc fermé, n'est pas repris.
- **Positions GPS** : fichier « Coordonnées des représentations diplomatiques » du ministère (data.gouv.fr, Licence Ouverte, 08/12/2020). Si l'adresse a changé depuis, la position est marquée « approchée », et l'itinéraire dans Plans se fait par l'adresse.
- **Permanence d'urgence et courriel** : fichier de 2020, à vérifier.
- Quelques fiches refusent l'accès aux robots (« Accès refusé », 11 pays au 29/11/2026 : Argentine, Autriche, Algérie, Équateur, Guinée-Bissau, Iran, Libye, Mozambique, Nigéria, Papouasie-Nouvelle-Guinée, Soudan du Sud). Pour ces pays, les données de 2020 sont gardées et l'application affiche « non recoupées ».
- Écartés : Afghanistan, Niger et Soudan (postes fermés ou suspendus [MEMOIRE, fiches inaccessibles]), Syrie (postes marqués « fermés »), Taïwan (bureau, pas d'ambassade).
- Bilan du 29/11/2026 : 346 représentations, dont 327 recoupées avec la fiche actuelle ; 57 positions « approchées » (adresse changée depuis 2020).

La carte hors ligne de SIJAMAIS ne couvre que la France : à l'étranger, les représentations sont listées et triées par distance, et l'itinéraire s'ouvre dans Plans d'Apple. Plans sait garder des cartes hors ligne depuis iOS 17.
