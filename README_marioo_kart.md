# Kart Cup - projet POO IPS (2026)

Jeu de course 2D pour **deux joueurs sur le même clavier**, basé sur le squelette MVC fourni en cours. Les deux circuits du projet d'équipe sont conservés ; un circuit supplémentaire « Kart Cup » a été ajouté.

## Installation et lancement

Installer Python 3.10+ puis, dans le dossier contenant `main.py` :

```bash
python -m pip install -r requirements.txt
python main.py
```

Sur Windows, `py -m pip install -r requirements.txt` et `py main.py` conviennent également.

## Commandes

| Action | Joueur 1 (rouge) | Joueur 2 (bleu) |
|---|---|---|
| Accélérer | Z (ou W) | Flèche haut |
| Freiner / marche arrière | S | Flèche bas |
| Tourner à gauche | Q (ou A) | Flèche gauche |
| Tourner à droite | D | Flèche droite |

**Menus :** Entrée pour continuer, flèches pour sélectionner un circuit ; Échap pour revenir au choix ; **R** pour recommencer la course.

Les touches d'utilisation d'objets (Espace / Entrée) ne sont pas exploitées : les objets ne sont pas obligatoires pour les IPS.

## Règles

Chaque circuit comporte deux départs, trois checkpoints (C1, C2, C3), des boosts (>>) et une ligne d'arrivée à damier. Tous les checkpoints doivent être atteints avant de valider un tour, dans l’ordre C1, C2, C3. Le premier à terminer **deux tours** gagne. Sortir de la carte ou rouler dans le vide renvoie au dernier checkpoint, vitesse nulle ; si aucun n'a été atteint, retour au départ.

Terrains : route (grande adhérence), herbe, terre, glace (très glissante), vide. L'inertie, les frottements et la différence entre le cap et la vitesse permettent un dérapage automatique.

## Organisation

- `main.py` : lance pygame et le contrôleur.
- `constants.py` : paramètres généraux et état des menus.
- `controller/` : boucle de jeu et clavier.
- `model/` : logique des voitures, des terrains, blocs, circuits et tours.
- `view/` : menus, piste et informations de course.
- `assets/` : sprites des deux karts.

## Provenance et travail collectif

Le projet s'appuie sur le squelette Python/Pygame du cours et sur les circuits réalisés en groupe. Les modifications de cette version incluent le 2e joueur, les blocs, la physique à deux composantes et le circuit Kart Cup.

## Utilisation de l'IA — à vérifier avant le dépôt

Une assistance IA (ChatGPT) a été utilisée pour analyser le sujet, proposer et écrire une partie du code, intégrer les fichiers, créer les sprites, et aider aux tests et à la documentation. **Chaque membre doit relire cette déclaration, vérifier qu'elle correspond à son utilisation réelle et pouvoir expliquer le code.**

## Vérification

Lancer `python -m unittest discover -s tests -v`. Un test manuel sous Pygame reste nécessaire pour contrôler le ressenti du pilotage et le rendu sur votre machine.
