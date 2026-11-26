# Affectation équitable des étudiants aux PFE - Programmation par contraintes (MiniZinc)
 
Formulation d'un problème d'affectation de 30 étudiants à 42 sujets de PFE/stage, supervisés par 6 encadrants, comme un **problème d'optimisation par contraintes** (COP) résolu avec MiniZinc. L'objectif combine la **satisfaction des vœux** et l'**équilibre de charge** des encadrants. La solution exacte est comparée à deux méthodes de référence : une variante de Gale-Shapley et un tirage au sort simulé 1 000 fois.
 
> Mini-projet P3 - Programmation par contraintes, INSEA, filière Sciences de la Décision et Recherche Opérationnelle (CP-INSEA-SDRO-2A). Rapport complet : [`CP-Pojet.pdf`](CP-Pojet.pdf).
 
## Résultats en bref
 
| | CP (MiniZinc) | Gale-Shapley | Aléatoire (moyenne de 1 000 tirages) |
|---|---|---|---|
| Étudiants affectés | **30 / 30** | 26 / 30 | 26,3 |
| Satisfaction totale (sur 150) | **105** | 97 | 75,1 |
| Score objectif | **1 030** | 955 | ≈ 732 |
 
Le solveur affecte tous les étudiants et prouve l'optimalité de la solution, en moins d'une seconde. Le détail est dans la section [Résultats](#résultats).
 
## Problème
 
- Chaque sujet est proposé par un encadrant et ne peut être attribué qu'à **un seul étudiant**.
- Chaque étudiant a classé **5 vœux** (rang 1 = premier choix) et ne peut recevoir qu'un sujet **compatible** avec son profil.
- Chaque encadrant peut suivre **au plus k = 7 étudiants**.
- Il faut maximiser la satisfaction des étudiants tout en évitant de surcharger certains encadrants.
Le rapport part du constat que le tirage au sort ou l'ordre d'arrivée, souvent utilisés, favorisent les premiers traités et sont difficiles à justifier objectivement.
 
## Données
 
| Paramètre | Valeur |
|---|---|
| Étudiants `n` | 30 |
| Sujets `P` | 42 (7 par encadrant : sujets 1 à 7 pour l'encadrant 1, 8 à 14 pour l'encadrant 2, etc.) |
| Encadrants `E` | 6 |
| Capacité par encadrant `k` | 7 |
| Poids `α` (satisfaction) / `β` (déséquilibre) | 10 / 5 |
 
- `pref[i][j]` : rang du sujet `j` pour l'étudiant `i`, de 1 à 5 pour les vœux et 6 pour les autres sujets.
- `compatible[i][j]` : 1 si le sujet figure dans les vœux de l'étudiant et correspond à sa filière (Recherche opérationnelle, Data science ou Actuariat et finance), 0 sinon. Sur les 150 vœux exprimés, 98 sont compatibles.
- `responsable[j]` : encadrant du sujet `j`.
## Modèle CP
 
**Variables :** `sujet[i]` (sujet attribué à l'étudiant `i`), `encadrant[i]`, `charge[e]` (nombre d'étudiants de l'encadrant `e`) et `desequilibre`.
 
**Contraintes :**
 
1. `alldifferent(sujet)` : un sujet n'est attribué qu'à un seul étudiant.
2. `encadrant[i] = responsable[sujet[i]]` : cohérence entre sujet et encadrant.
3. `charge[e] = count(encadrant, e)` : calcul de la charge.
4. `charge[e] <= k` : capacité maximale.
5. `compatible[i, sujet[i]] = 1` : compatibilité profil/sujet.
6. `desequilibre = max(charge) - min(charge)`.
**Satisfaction et objectif (à maximiser) :**
 
$$
S_{tot} = \sum_{i=1}^{n} sat(i, s_i), \qquad sat(i,j) = \begin{cases} 6 - pref_{i,j} & \text{si } pref_{i,j} \le 5 \\ 0 & \text{sinon} \end{cases}
$$
 
$$
\max\; Z = 10 \cdot S_{tot} - 5 \cdot \Delta
$$
 
Un étudiant rapporte 5 points pour son premier vœu, 4 pour le deuxième, jusqu'à 1 point pour le cinquième. Les poids 10 et 5 sont un choix arbitraire qui donne plus d'importance à la satisfaction qu'à l'équilibre.
 
**Recherche :** `int_search(sujet, first_fail, indomain_min)`.
 
## Méthodes de référence
 
- **Gale-Shapley (variante SPA simplifiée) :** les étudiants proposent leurs sujets compatibles par ordre de préférence. Une proposition est acceptée si le sujet est libre et si l'encadrant n'est pas à capacité, sinon l'étudiant passe au vœu suivant. Les étudiants sont traités dans l'ordre 1 à 30.
- **Aléatoire :** tirage au sort simulé 1 000 fois (graine 42). À chaque simulation, l'ordre des étudiants est aléatoire et le sujet est choisi au hasard parmi les sujets compatibles, libres et dont l'encadrant n'est pas plein.
## Résultats
 
| Métrique | CP (MiniZinc) | Gale-Shapley | Aléatoire (moyenne) |
|---|---|---|---|
| Étudiants affectés | **30 / 30** | 26 / 30 | 26,3 |
| Score objectif 10·S − 5·Δ | **1 030** | 955 | ≈ 732 |
| Satisfaction totale | **105** | 97 | 75,1 |
| Satisfaction moyenne, tous les étudiants (0 à 5) | **3,500** | 3,233 | 2,502 |
| Satisfaction moyenne, étudiants affectés (0 à 5) | 3,500 | **3,731** | 2,860 |
| Déséquilibre de charge Δ | 4 | **3** | 3,68 |
| Variance de la charge | 2,000 | **1,556** | 1,715 |
 
**Rangs obtenus**
 
| Rang | 1 | 2 | 3 | 4 | 5 | Non affecté |
|---|---|---|---|---|---|---|
| CP (MiniZinc) | 14 | 4 | 0 | 7 | 5 | 0 |
| Gale-Shapley | 11 | 7 | 1 | 4 | 3 | 4 |
 
**Charge des encadrants 1 à 6 :** 7, 6, 3, 6, 4, 4 pour CP, contre 6, 6, 3, 4, 4, 3 pour Gale-Shapley (capacité maximale : 7).
 
**Ce qu'il faut retenir**
 
- CP affecte les 30 étudiants et obtient la meilleure satisfaction totale (+39,8 % par rapport à l'aléatoire, contre +29,2 % pour Gale-Shapley).
- Gale-Shapley donne une meilleure satisfaction moyenne sur les étudiants qu'il affecte (3,73 contre 3,50) et un déséquilibre plus faible, mais il laisse 4 étudiants sans sujet.
- Le déséquilibre de CP vient de l'encadrant 1, qui atteint 7 étudiants parce que l'étudiant 30 obtient son premier choix (sujet 4). Le gain de 5 points de satisfaction vaut 50 points d'objectif, pour 5 points perdus sur l'équilibre.
- CP et Gale-Shapley surpassent nettement l'aléatoire.
- Sur cette instance, Gale-Shapley coûte moins de 1 ms. Le solveur CP trouve et prouve l'optimum en moins d'une seconde.
<details>
<summary>Affectation détaillée des 30 étudiants : sujet (rang) pour CP et Gale-Shapley</summary>
CP et Gale-Shapley diffèrent pour 13 étudiants. Plusieurs affectations optimales existent pour CP, donc le détail peut varier d'un solveur à l'autre, pas les indicateurs globaux.
 
| Étudiant | CP | Gale-Shapley |
|---|---|---|
| 1 | 29 (1) | 29 (1) |
| 2 | 12 (1) | 12 (1) |
| 3 | 19 (1) | 19 (1) |
| 4 | 9 (4) | 9 (4) |
| 5 | 2 (4) | 16 (2) |
| 6 | 34 (5) | 34 (5) |
| 7 | 38 (2) | 38 (2) |
| 8 | 32 (4) | 32 (4) |
| 9 | 16 (1) | 33 (2) |
| 10 | 37 (1) | 37 (1) |
| 11 | 14 (4) | 14 (4) |
| 12 | 6 (1) | 6 (1) |
| 13 | 22 (2) | 1 (1) |
| 14 | 8 (1) | 8 (1) |
| 15 | 36 (1) | 36 (1) |
| 16 | 40 (5) | 13 (2) |
| 17 | 5 (2) | 5 (2) |
| 18 | 21 (2) | 21 (2) |
| 19 | 24 (5) | 26 (3) |
| 20 | 11 (1) | 11 (1) |
| 21 | 7 (4) | 23 (1) |
| 22 | 1 (1) | 3 (5) |
| 23 | 27 (5) | 27 (5) |
| 24 | 23 (4) | non affecté |
| 25 | 33 (4) | non affecté |
| 26 | 13 (5) | non affecté |
| 27 | 28 (1) | 28 (1) |
| 28 | 3 (1) | 4 (4) |
| 29 | 26 (1) | non affecté |
| 30 | 4 (1) | 7 (2) |
 
</details>
## Ce que la programmation par contraintes permet en plus
 
Contrairement à Gale-Shapley, le modèle CP accepte des politiques d'équité supplémentaires, ajoutées sous forme de contraintes :
 
| Contrainte ajoutée | Résultat sur cette instance |
|---|---|
| Charge minimale de 4 étudiants par encadrant : `constraint forall(e in 1..E)(charge[e] >= 4);` | Faisable : satisfaction 104, déséquilibre 2, même score de 1 030 |
| Aucun étudiant au-delà de son rang 4 : `constraint forall(i in 1..n)(pref[i, sujet[i]] <= 4);` | **Infaisable** : l'instance impose au moins un étudiant au rang 5 |
| Satisfaction minimale par groupe ou filière | Non testé |
| Exploration du compromis satisfaction/équité en faisant varier `α` et `β` | Non testé |
 
## Exécution
 
1. Installer [MiniZinc](https://www.minizinc.org) (gratuit, avec les solveurs Gecode, Chuffed et CP-SAT).
2. Lancer le modèle :
```bash
   minizinc --solver cp-sat affectation_pfe1.mzn data_30etudiants1.dzn
```
   Avec MiniZinc IDE : ouvrir `affectation_pfe1.mzn`, puis lancer l'exécution en sélectionnant `data_30etudiants1.dzn`. Les solveurs Gecode, Chuffed et CP-SAT donnent le même optimum (score 1 030).
3. Lancer la comparaison des trois méthodes :
```bash
   pip install numpy
   python GS1.py
```
 
`GS1.py` contient les données copiées depuis le `.dzn` ainsi que les résultats de MiniZinc intégrés dans le code : il ne relance pas le solveur. Il calcule Gale-Shapley et les 1 000 tirages aléatoires.
 
## Adapter le projet à un autre problème
 
Ce projet est un **socle réutilisable** : le modèle (`affectation_pfe1.mzn`) est séparé des données (`.dzn`), donc il s'adapte à d'autres problèmes d'affectation en **ajustant le modèle au besoin** et en fournissant de nouvelles données. Pour un problème d'une autre nature, on garde la démarche (données séparées, objectif pondéré, solveur interchangeable) et on réécrit les contraintes.
 
| Dans ce projet | Autre contexte |
|---|---|
| Étudiant | Employé, tâche, groupe, cours, commande |
| Sujet | Poste, créneau, salle, machine, ressource |
| Encadrant | Équipe, atelier, enseignant, responsable de zone |
| Vœux (`pref`) | Préférences, coûts, délais, priorités |
| Compatibilité (`compatible`) | Compétences requises, disponibilités, règles d'éligibilité |
| Capacité `k` | Charge maximale, nombre de places |
 
Applications possibles : emplois du temps, affectation du personnel, ordonnancement, logistique, industrie 4.0.
 
| Besoin | Modification |
|---|---|
| Instance de taille différente | Changer le `.dzn` (`n`, `P`, `E`, `k` et les matrices) ; pour `GS1.py`, remplacer aussi les données écrites dans le script |
| Plus ou moins d'importance à la satisfaction ou à l'équité | Modifier `alpha` et `beta` (avec `beta = 0`, l'équité est ignorée) |
| Plusieurs étudiants par sujet | Remplacer `alldifferent(sujet)` par une capacité par sujet : `count(sujet, j) <= cap[j]` |
| Contraintes supplémentaires (exclusions, quotas, regroupements) | Ajouter des contraintes dans le modèle |
| Autre indicateur d'équité | Remplacer `max(charge) - min(charge)` (par exemple par la variance de la charge) |
 
## Limites
 
- La variante de Gale-Shapley utilisée est simplifiée : les sujets n'ont pas de préférences sur les étudiants et un sujet attribué n'est jamais repris. Son résultat dépend donc de l'ordre de traitement des étudiants (ici de 1 à 30), ce qui explique en partie les 4 non-affectations.
- La compatibilité est restreinte aux vœux de l'étudiant dans sa filière : 52 vœux sur 150 sont hors compatibilité et ne peuvent pas être satisfaits, ce qui limite la satisfaction maximale.
- Les poids `α = 10` et `β = 5` sont arbitraires : d'autres valeurs donnent d'autres compromis.
- L'instance est petite (30 étudiants). Sur des centaines d'étudiants, la résolution exacte peut devenir plus lente qu'une méthode polynomiale comme Gale-Shapley.
## Contenu du dépôt
 
- `affectation_pfe1.mzn` : modèle MiniZinc
- `data_30etudiants1.dzn` : jeu de données (30 étudiants, 42 sujets, 6 encadrants)
- `GS1.py` : comparaison CP, Gale-Shapley et aléatoire
- `CP-Pojet.pdf` : rapport complet
- `README.md` : ce fichier
## Références
 
- Abraham, D. J., Irving, R. W., Manlove, D. F. (2007). *Two algorithms for the Student-Project Allocation problem*. Journal of Discrete Algorithms, 5(1), 73-90.
- Gale, D., Shapley, L. S. (1962). *College admissions and the stability of marriage*. American Mathematical Monthly, 69(1), 9-15.
- Manlove, D. F. (2013). *Algorithmics of Matching Under Preferences*. World Scientific.
## Équipe
 
Groupe P3 : Soulaymane JOUDI, Ismail ABOUTALIB, Ahmed Hatim NAJI, Taha MADANI, Abir NISSAR.
 
Contact : sjoudi@insea.ac.ma
 
