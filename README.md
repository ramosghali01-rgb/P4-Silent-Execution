# P4 : Silent Execution, simulation d’un rançongiciel

**Auteure :** Ramez Elghali , LI3, ESSTHS, 2026/2027
**Cours :** Sécurité informatique / Mr. Ala Eddine KHARRAT

## 1. Présentation

Un rançongiciel est un logiciel malveillant qui lit des données sensibles, rend des fichiers
inaccessibles, puis exige une rançon. Ce projet permet d’en observer les effets **sans aucun
danger** : une calculatrice Python fonctionnelle déclenche, à la demande, un incident simulé.

La simulation se déroule en quatre temps :

1. **Lecture du profil** : un profil navigateur inventé (identifiants, cookies, historique) est
   parcouru et ses entrées sont comptées.
2. **Blocage** : les fichiers fictifs passent de l’état `disponible` à l’état `bloqué`.
3. **Restauration** : ils reviennent à l’état `disponible`.
4. **Journalisation** : chaque étape est enregistrée avec l’heure, l’action, l’identifiant et le résultat.

### Garanties de sécurité

- Les données du profil sont inventées et stockées dans `scenarios/`.
- Les « fichiers » sont de simples identifiants (`F01`, `F02`, etc.) dans un dictionnaire en mémoire.
- Aucun fichier personnel n’est lu, chiffré ou supprimé. Aucune connexion réseau n’est établie.
- Le programme lit uniquement les scénarios et écrit uniquement le journal au format CSV.

## 2. Installation

- Python **3.10 ou plus**, avec `tkinter` (inclus dans l’installateur officiel pour Windows).
- Aucune bibliothèque externe : pas de `pip install`.

```
git clone <lien du dépôt>
cd <dossier du dépôt>
```

## 3. Lancement

Toutes les commandes se lancent depuis le dossier du projet.

| Objectif                                         | Commande                                              |
| ------------------------------------------------ | ----------------------------------------------------- |
| Interface graphique (calculatrice et simulation) | `python calculator.py`                                |
| Simulation dans le terminal, scénario 1          | `python silent_execution.py scenarios/scenario1.json` |
| Simulation dans le terminal, scénario 2          | `python silent_execution.py scenarios/scenario2.json` |
| Tests automatiques                               | `python -m unittest -v`                               |

## 4. Utilisation de l’interface

**La calculatrice** (à gauche) gère `+ − × ÷`, les parenthèses et les nombres décimaux.
`C` efface tout et `⌫` efface le dernier caractère.

| Message                        | Cause                                                |
| ------------------------------ | ---------------------------------------------------- |
| `Erreur : division par zéro`   | Division par 0                                       |
| `Erreur : expression invalide` | Saisie incomplète ou non autorisée, par exemple `2+` |
| `Erreur : calcul trop grand`   | Nombre ou expression hors limites                    |

**La simulation** (à droite) : choisir un scénario, puis cliquer sur « Lancer la simulation ».
L’écran affiche :

- les compteurs de fichiers bloqués avant, pendant et après l’incident ;
- le nombre d’entrées traitées dans chaque catégorie du profil ;
- le journal, avec les blocages en rouge et les restaurations en vert.

Le journal est exporté automatiquement dans `journal_<scénario>.csv`, réécrit à chaque lancement.

## 5. Organisation du code

| Élément               | Rôle                                 | Fonctions principales                                                |
| --------------------- | ------------------------------------ | -------------------------------------------------------------------- |
| `registry.py`         | États des fichiers fictifs           | `create_registry`, `block_file`, `restore_file`, `unavailable_count` |
| `profile_sim.py`      | Lecture simulée du profil            | `load_scenario`, `count_entries`, `missing_categories`               |
| `journal.py`          | Journal horodaté et export CSV       | `log_event`, `format_journal`, `export_journal`                      |
| `silent_execution.py` | Déroulement de l’incident et rapport | `run_simulation`, `format_report`, `describe_error`                  |
| `calculator.py`       | Calculatrice et interface graphique  | `calculate`, `CalculatorApp`                                         |
| `scenarios/`          | Deux scénarios fictifs               |                                                                      |
| `tests/`              | 15 tests `unittest`                  |                                                                      |

La logique (registre, profil, journal, simulation) est séparée de l’affichage. La même fonction
`run_simulation` sert à l’interface graphique et au terminal.

## 6. Scénarios

| Scénario         | Identifiants | Cookies         | Historique | Fichiers  |
| ---------------- | ------------ | --------------- | ---------- | --------- |
| `scenario1.json` | 3            | 4               | 5          | F01 à F05 |
| `scenario2.json` | 2            | **absents (0)** | 3          | F01 à F03 |

Pour tester un **nouveau scénario**, ajouter un fichier `.json` de même structure dans
`scenarios/`, puis relancer l’application. Il doit contenir les rubriques `profile` et `files`
(la rubrique `name` est facultative). Une catégorie absente de `profile` compte pour 0 et le
journal indique « catégorie absente ».

## 7. Reproduire la démonstration

1. Lancer `python calculator.py`.
2. Calculer `7×6` (résultat : `42`), puis `5÷0` (message d’erreur).
3. Choisir `scenario2.json` et cliquer sur « Lancer la simulation ».

Résultat attendu :

| Mesure                                 | Valeur                                            |
| -------------------------------------- | ------------------------------------------------- |
| Entrées lues                           | identifiants 2, cookies 0 (absente), historique 3 |
| Fichiers bloqués avant, pendant, après | 0, 3, 0                                           |
| Retour à l’état initial                | oui                                               |
| Événements dans le journal             | 11                                                |

**Preuve de la restauration :** pour F01, F02 et F03, le journal contient une ligne
`Restauration` avec la mention `bloqué -> disponible`.

## 8. Cas de test F01 et résultat à auditer

**Cas :** un seul fichier F01, deux tentatives de blocage, puis une restauration.

| Événement    | État de F01               | Fichiers indisponibles |
| ------------ | ------------------------- | ---------------------- |
| Départ       | disponible                | 0                      |
| Blocage 1    | bloqué                    | 1                      |
| Blocage 2    | bloqué (aucun changement) | **1**                  |
| Restauration | disponible                | 0                      |

**Audit :** l’affirmation « deux tentatives ont rendu deux fichiers indisponibles » est **fausse**.
Il y a deux tentatives, mais un seul identifiant et un seul changement d’état. Le compteur
compte les **fichiers distincts** à l’état `bloqué`, pas les tentatives.

**Preuves dans le journal :** `disponible -> bloqué`, puis `aucun changement`, puis
`bloqué -> disponible`.

Pour exécuter ce cas :

```
python -m unittest -v tests.test_simulation.TestSimulation.test_audit_f01_deux_tentatives_un_seul_fichier
```

## 9. Décisions de conception

**Ne journaliser que les changements réels.** `block_file` et `restore_file` retournent `True`
uniquement si l’état a changé. Le journal distingue ainsi une tentative d’un effet réel.

**Ne pas utiliser `eval()`.** `eval` exécuterait n’importe quel code Python saisi. La calculatrice
analyse l’expression avec le module `ast` et n’accepte que des nombres, les quatre opérations,
le signe moins et les parenthèses.

## 10. Limites

- L’incident est simplifié : les fichiers sont bloqués puis restaurés dans l’ordre du scénario.
- Aucun chiffrement réel n’est effectué.
- Les heures changent à chaque exécution, mais les compteurs et les états restent identiques.
- Un identifiant inconnu ne modifie rien.

## 11. Aide extérieure

J’ai utilisé une IA (Claude, d’Anthropic) pour installer l’environnement, écrire une partie du code et des tests, revoir le design de l’interface et les messages affichés et rédiger ce README. J’ai relu, exécuté et testé l’ensemble, et je suis capable d’expliquer chaque fichier.
