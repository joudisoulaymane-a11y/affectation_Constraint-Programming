"""
Comparaison des méthodes d'affectation PFE — Version corrigée
=============================================================
Projet P3 · CP-INSEA-SDRO-2A
Méthodes : CP (résultats MiniZinc réels), Gale-Shapley (SPA), Aléatoire (1000 sims)

Corrections apportées :
  1. cp_minizinc()     → résultats réels du solveur MiniZinc (remplace cp_greedy)
  2. gale_shapley()    → SPA correct (deux niveaux capacité : sujet + encadrant)
                         + gestion explicite du blocage encadrant plein
  3. random_assignment() → ordre des étudiants aléatoire à chaque simulation
  4. compute_metrics() → satisfaction moyenne sur affectés uniquement (+ globale)
"""

import numpy as np
import random
import time

# ============================================================
# DONNÉES (extraites de data_30etudiants1.dzn)
# ============================================================
n = 30   # étudiants
P = 42   # sujets
E = 6    # encadrants
k = 7    # capacité max par encadrant

# responsable[j] = encadrant du sujet j (0-indexed)
responsable = [0]*7 + [1]*7 + [2]*7 + [3]*7 + [4]*7 + [5]*7

# pref[i][j] = rang du sujet j pour l'étudiant i (1=top, 6=non compatible)
pref = [
    [6,2,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,4,6,6,6,6,6,6,6,6,6,1,5,6,6,6,6,6,6,6,3,6,6,6,6],
    [6,6,6,6,6,6,6,6,3,6,6,1,6,6,6,6,6,6,2,6,6,6,6,6,4,6,6,6,5,6,6,6,6,6,6,6,6,6,6,6,6,6],
    [6,6,6,6,5,6,6,6,6,6,6,6,6,2,6,6,6,6,1,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,4,3,6,6,6,6,6],
    [6,6,3,6,6,2,1,6,4,6,6,6,5,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6],
    [6,4,5,6,6,6,6,6,6,6,1,6,6,6,6,2,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,3,6,6,6,6,6,6],
    [6,6,2,6,6,6,3,6,6,6,6,4,6,6,6,6,6,6,6,6,1,6,6,6,6,6,6,6,6,6,6,6,6,5,6,6,6,6,6,6,6,6],
    [6,6,1,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,3,6,6,6,6,6,4,6,6,6,2,6,6,5,6],
    [6,6,6,6,6,6,1,6,6,6,6,2,6,3,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,4,5,6,6,6,6,6,6,6,6,6],
    [6,6,6,6,6,6,6,6,6,6,6,5,6,6,6,1,4,6,3,6,6,6,6,6,6,6,6,6,6,6,6,6,2,6,6,6,6,6,6,6,6,6],
    [6,2,6,6,6,6,6,6,6,6,6,6,6,6,3,6,6,6,6,6,6,6,4,6,6,6,6,6,6,6,6,6,6,6,5,6,1,6,6,6,6,6],
    [5,6,6,6,6,6,6,6,6,6,6,6,6,4,6,6,6,3,6,6,6,6,6,6,6,6,6,6,6,6,2,6,1,6,6,6,6,6,6,6,6,6],
    [6,6,6,6,6,1,6,6,6,6,6,6,6,6,6,4,6,6,2,3,6,6,6,6,6,6,6,6,6,6,6,6,6,6,5,6,6,6,6,6,6,6],
    [1,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,2,6,6,6,6,6,6,6,6,6,6,5,6,6,6,6,6,4,3,6,6],
    [6,6,6,6,6,6,6,1,6,6,6,6,6,6,4,5,6,6,6,6,2,6,6,3,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6],
    [6,6,6,6,6,6,2,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,3,6,4,6,6,6,6,6,6,6,5,1,6,6,6,6,6,6],
    [6,6,3,6,6,6,6,6,6,1,6,6,2,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,5,6,4],
    [6,6,6,6,2,6,6,6,6,6,6,6,6,5,6,6,6,3,4,6,6,6,6,6,6,6,6,6,1,6,6,6,6,6,6,6,6,6,6,6,6,6],
    [3,6,6,6,6,6,6,6,6,6,6,6,6,5,6,6,6,6,1,6,2,6,6,6,6,4,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6],
    [6,1,6,6,6,6,6,6,6,6,6,6,6,6,6,2,6,6,6,6,6,4,6,5,6,3,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6],
    [6,6,6,6,3,6,6,6,6,4,1,6,2,6,6,6,5,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6],
    [6,6,6,6,6,6,4,6,6,6,6,6,6,6,6,6,5,6,6,6,6,6,1,6,6,6,2,6,6,3,6,6,6,6,6,6,6,6,6,6,6,6],
    [1,6,5,6,6,2,6,3,6,6,6,6,4,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6],
    [6,6,6,6,6,6,6,6,3,6,6,6,6,6,6,6,6,6,1,6,6,6,6,6,6,6,5,6,6,2,6,6,6,6,6,6,6,6,6,6,6,4],
    [6,6,6,6,6,6,6,6,6,5,6,2,6,6,6,6,6,6,1,6,6,6,4,6,6,6,3,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6],
    [6,2,6,6,6,6,6,6,3,6,6,6,6,6,6,1,6,5,6,6,6,6,6,6,6,6,6,6,6,6,6,6,4,6,6,6,6,6,6,6,6,6],
    [6,6,6,6,6,6,6,6,3,6,6,4,5,6,6,6,6,6,1,6,6,6,6,6,6,6,6,6,2,6,6,6,6,6,6,6,6,6,6,6,6,6],
    [6,6,6,6,6,6,6,6,6,6,2,6,4,6,6,6,6,6,6,6,5,6,6,6,6,6,6,1,6,6,6,6,6,6,6,6,6,6,6,3,6,6],
    [6,6,1,4,6,6,6,6,6,6,6,6,2,6,6,6,6,6,6,6,3,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,5,6],
    [6,6,6,6,6,6,6,6,5,6,6,6,2,3,6,6,6,6,6,6,4,6,6,6,6,1,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6],
    [6,6,6,1,6,6,2,6,6,3,6,6,4,6,6,6,6,6,6,6,5,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6,6],
]

# compatible[i][j] = 1 si l'étudiant i est compatible avec le sujet j
compatible = [
    [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,1,1,0,0,0,0,0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0,1,0,0,1,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,1,0,0,0,0],
    [0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,1,0,0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0],
    [0,1,0,0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,0,0],
    [1,0,0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0],
    [0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0],
    [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,1,0,0,0,0,0,1,1,0,0],
    [0,0,0,0,0,0,0,1,0,0,0,0,0,0,1,0,0,0,0,0,1,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,0,1,0,0,0,0,0,0,0,1,1,0,0,0,0,0,0],
    [0,0,1,0,0,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,0,0],
    [0,0,0,0,1,0,0,0,0,0,0,0,0,1,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [1,0,0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,0,1,0,1,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,0,1,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [0,0,0,0,1,0,0,0,0,0,1,0,1,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,1,0,0,0,0,0,1,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [1,0,1,0,0,1,0,1,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,1,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0,0,0,1,0,1,0,0,0,0,0,0,0,1,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,1,0,0],
    [0,0,1,1,0,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [0,0,0,0,0,0,0,0,0,0,0,0,1,1,0,0,0,0,0,0,1,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [0,0,0,1,0,0,1,0,0,0,0,0,1,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
]

# ============================================================
# FONCTIONS UTILITAIRES
# ============================================================

def sat_score(rank):
    """Score de satisfaction : rang 1→5, rang 2→4, ..., rang 5→1, rang 6→0."""
    return max(0, 6 - rank) if rank <= 5 else 0


def compute_metrics(assignments, enc_load):
    """
    Calcule les métriques de comparaison.
    assignments : liste de tuples (etudiant, sujet, rang, encadrant)
                  sujet = -1 si non affecté
    enc_load    : liste de charges par encadrant (longueur E)
    """
    ranks        = [a[2] for a in assignments]
    scores       = [sat_score(r) for r in ranks]
    affectes     = sum(1 for a in assignments if a[1] != -1)

    # Satisfaction globale (non-affectés comptent 0)
    sat_moy_glob = float(np.mean(scores))

    # Satisfaction sur les affectés uniquement
    scores_aff   = [sat_score(a[2]) for a in assignments if a[1] != -1]
    sat_moy_aff  = float(np.mean(scores_aff)) if scores_aff else 0.0

    sat_tot      = sum(scores)
    dist_rangs   = {r: ranks.count(r) for r in range(1, 7)}
    deseq        = max(enc_load) - min(enc_load)
    var_charge   = float(np.var(enc_load))

    return {
        'affectes'    : affectes,
        'sat_moy_glob': sat_moy_glob,   # moyenne incluant les non-affectés (score 0)
        'sat_moy_aff' : sat_moy_aff,    # moyenne sur les affectés uniquement ← AJOUT
        'sat_tot'     : sat_tot,
        'dist'        : dist_rangs,
        'deseq'       : deseq,
        'var_charge'  : var_charge,
        'load'        : enc_load[:],
    }


# ============================================================
# MÉTHODE 1 : CP MINIZINC (résultats réels du solveur)
# ============================================================

def cp_minizinc():
    """
    Résultats réels obtenus par le solveur MiniZinc (modèle CP exact).

    === RÉSULTATS DE L'AFFECTATION PFE ===
    Satisfaction totale : 105/1260
    Satisfaction moyenne : 3.50
    Déséquilibre charge : 4
    Score objectif : 1030

    Affectations (étudiant 1-indexé → sujet 1-indexé, rang, encadrant 1-indexé) :
    """
    # (étudiant 0-indexé) → (sujet 0-indexé, rang, encadrant 0-indexé)
    minizinc_results = {
         0: (28,  1, 4),   # Étud.1  → Sujet 29, rang 1, Enc.5
         1: (11,  1, 1),   # Étud.2  → Sujet 12, rang 1, Enc.2
         2: (18,  1, 2),   # Étud.3  → Sujet 19, rang 1, Enc.3
         3: ( 8,  4, 1),   # Étud.4  → Sujet 9,  rang 4, Enc.2
         4: ( 1,  4, 0),   # Étud.5  → Sujet 2,  rang 4, Enc.1
         5: (33,  5, 4),   # Étud.6  → Sujet 34, rang 5, Enc.5
         6: (37,  2, 5),   # Étud.7  → Sujet 38, rang 2, Enc.6
         7: (31,  4, 4),   # Étud.8  → Sujet 32, rang 4, Enc.5
         8: (15,  1, 2),   # Étud.9  → Sujet 16, rang 1, Enc.3
         9: (36,  1, 5),   # Étud.10 → Sujet 37, rang 1, Enc.6
        10: (13,  4, 1),   # Étud.11 → Sujet 14, rang 4, Enc.2
        11: ( 5,  1, 0),   # Étud.12 → Sujet 6,  rang 1, Enc.1
        12: (21,  2, 3),   # Étud.13 → Sujet 22, rang 2, Enc.4
        13: ( 7,  1, 1),   # Étud.14 → Sujet 8,  rang 1, Enc.2
        14: (35,  1, 5),   # Étud.15 → Sujet 36, rang 1, Enc.6
        15: (39,  5, 5),   # Étud.16 → Sujet 40, rang 5, Enc.6
        16: ( 4,  2, 0),   # Étud.17 → Sujet 5,  rang 2, Enc.1
        17: (20,  2, 2),   # Étud.18 → Sujet 21, rang 2, Enc.3
        18: (23,  5, 3),   # Étud.19 → Sujet 24, rang 5, Enc.4
        19: (10,  1, 1),   # Étud.20 → Sujet 11, rang 1, Enc.2
        20: ( 6,  4, 0),   # Étud.21 → Sujet 7,  rang 4, Enc.1
        21: ( 0,  1, 0),   # Étud.22 → Sujet 1,  rang 1, Enc.1
        22: (26,  5, 3),   # Étud.23 → Sujet 27, rang 5, Enc.4
        23: (22,  4, 3),   # Étud.24 → Sujet 23, rang 4, Enc.4
        24: (32,  4, 4),   # Étud.25 → Sujet 33, rang 4, Enc.5
        25: (12,  5, 1),   # Étud.26 → Sujet 13, rang 5, Enc.2
        26: (27,  1, 3),   # Étud.27 → Sujet 28, rang 1, Enc.4
        27: ( 2,  1, 0),   # Étud.28 → Sujet 3,  rang 1, Enc.1
        28: (25,  1, 3),   # Étud.29 → Sujet 26, rang 1, Enc.4
        29: ( 3,  1, 0),   # Étud.30 → Sujet 4,  rang 1, Enc.1
    }

    enc_load = [0] * E
    assignments = []
    for i in range(n):
        j, r, e = minizinc_results[i]
        enc_load[e] += 1
        assignments.append((i, j, r, e))

    return assignments, enc_load


# ============================================================
# MÉTHODE 2 : GALE-SHAPLEY SPA (corrigé)
# ============================================================

def gale_shapley():
    """
    Student-Project Allocation — variante de Gale-Shapley (Abraham et al., 2007).

    Corrections v2 :
      - Gestion explicite des deux niveaux de capacité :
          * cap_sujet[j]  = 1   (alldifferent → un seul étudiant par sujet)
          * cap_enc[e]    = k   (capacité encadrant)
      - Si un étudiant propose à un sujet dont l'encadrant est plein,
        le sujet rejette la proposition → l'étudiant continue sa liste.
      - La boucle tourne jusqu'à épuisement des propositions possibles
        (pas de borne arbitraire).
    """
    # Listes de préférences ordonnées (sujets compatibles uniquement, rang < 6)
    student_prefs = []
    for i in range(n):
        ranked = sorted(
            [(pref[i][j], j) for j in range(P)
             if compatible[i][j] == 1 and pref[i][j] < 6]
        )
        student_prefs.append([j for _, j in ranked])

    next_prop   = [0] * n          # prochain index à proposer pour chaque étudiant
    free        = list(range(n))   # file des étudiants libres
    holder      = {}               # sujet j → étudiant i qui le tient
    enc_load    = [0] * E          # charge courante par encadrant

    while free:
        i     = free[0]
        prefs = student_prefs[i]

        # Cet étudiant a épuisé toutes ses préférences → définitivement libre
        if next_prop[i] >= len(prefs):
            free.pop(0)
            continue

        j   = prefs[next_prop[i]]
        next_prop[i] += 1
        enc = responsable[j]

        # Cas 1 : sujet déjà pris → rejeté (GS standard, FIFO sur les sujets)
        if j in holder:
            continue  # l'étudiant reste en tête de file, essaie le sujet suivant

        # Cas 2 : sujet libre mais encadrant plein → rejeté
        if enc_load[enc] >= k:
            continue  # l'étudiant reste en tête de file, essaie le sujet suivant

        # Cas 3 : sujet libre et encadrant disponible → accepté
        holder[j] = i
        enc_load[enc] += 1
        free.pop(0)  # l'étudiant est maintenant affecté

    # Construction du résultat
    student_map  = {i: j for j, i in holder.items()}
    enc_load_fin = [0] * E
    assignments  = []
    for i in range(n):
        if i in student_map:
            j = student_map[i]
            r = pref[i][j]
            e = responsable[j]
            enc_load_fin[e] += 1
            assignments.append((i, j, r, e))
        else:
            assignments.append((i, -1, 6, -1))

    return assignments, enc_load_fin


# ============================================================
# MÉTHODE 3 : AFFECTATION ALÉATOIRE (corrigée)
# ============================================================

def random_assignment():
    """
    Affectation aléatoire simulant un tirage au sort ou un ordre d'arrivée.

    Correction v2 : l'ordre de traitement des étudiants est lui-même aléatoire
    à chaque simulation (au lieu d'un ordre fixe 0→29 qui avantagerait toujours
    les premiers étudiants).
    """
    used     = set()
    enc_load = [0] * E
    assigned = {}

    # Ordre aléatoire des étudiants à chaque simulation ← CORRECTION
    order = list(range(n))
    random.shuffle(order)

    for i in order:
        candidates = [
            j for j in range(P)
            if compatible[i][j] == 1
            and j not in used
            and enc_load[responsable[j]] < k
        ]
        if candidates:
            j = random.choice(candidates)
            used.add(j)
            enc_load[responsable[j]] += 1
            assigned[i] = (j, pref[i][j], responsable[j])
        else:
            assigned[i] = (-1, 6, -1)

    assignments = [(i, *assigned[i]) for i in range(n)]
    return assignments, enc_load


# ============================================================
# AFFICHAGE
# ============================================================

def print_separator(char='=', width=70):
    print(char * width)


def print_metrics_table(cp_m, gs_m, r_sat_glob, r_std_glob,
                        r_sat_aff, r_std_aff, r_deq, r_var, r_aff, r_tot):
    print_separator()
    print("  TABLEAU COMPARATIF — AFFECTATION PFE  (n=30, P=42, E=6, k=7)")
    print_separator()
    W = 40
    print(f"{'Métrique':<{W}} {'CP-MZN':>10} {'GS':>8} {'Aléat.':>14}")
    print_separator('-')

    def row(label, cp_val, gs_val, rand_val):
        print(f"{label:<{W}} {cp_val:>10} {gs_val:>8} {rand_val:>14}")

    row("Étudiants affectés",
        str(cp_m['affectes']),
        str(gs_m['affectes']),
        f"{r_aff:.1f}")

    row("Satisfaction totale",
        str(cp_m['sat_tot']),
        str(gs_m['sat_tot']),
        f"{r_tot:.1f}")

    row("Sat. moyenne — tous (0–5)",
        f"{cp_m['sat_moy_glob']:.3f}",
        f"{gs_m['sat_moy_glob']:.3f}",
        f"{r_sat_glob:.3f}±{r_std_glob:.3f}")

    row("Sat. moyenne — affectés seul. (0–5)",
        f"{cp_m['sat_moy_aff']:.3f}",
        f"{gs_m['sat_moy_aff']:.3f}",
        f"{r_sat_aff:.3f}±{r_std_aff:.3f}")

    row("Déséquilibre de charge",
        str(cp_m['deseq']),
        str(gs_m['deseq']),
        f"{r_deq:.2f}")

    row("Variance de charge encadrants",
        f"{cp_m['var_charge']:.3f}",
        f"{gs_m['var_charge']:.3f}",
        f"{r_var:.3f}")

    print_separator()


def print_rank_distribution(cp_m, gs_m):
    labels = {1:'Rang 1 (top)', 2:'Rang 2', 3:'Rang 3',
              4:'Rang 4',       5:'Rang 5', 6:'Non affecté'}
    print("\n--- Distribution des rangs attribués ---")
    print(f"{'Rang':<18} {'CP-MZN':>8} {'GS':>6}")
    print('-' * 34)
    for r in range(1, 7):
        print(f"{labels[r]:<18} {cp_m['dist'].get(r,0):>8} {gs_m['dist'].get(r,0):>6}")


def print_load(cp_m, gs_m):
    print(f"\n--- Charge par encadrant (capacité max = {k}) ---")
    print(f"{'Encadrant':<12} {'CP-MZN':>8} {'GS':>6}")
    print('-' * 28)
    for e in range(E):
        print(f"{'Enc. '+str(e+1):<12} {cp_m['load'][e]:>8} {gs_m['load'][e]:>6}")


def print_assignments(cp_a, gs_a):
    print("\n--- Détail des affectations CP (MiniZinc) ---")
    for i, j, r, e in cp_a:
        s   = f"Sujet {j+1:2d} (rang {r})" if j != -1 else "NON AFFECTÉ"
        enc = f"Enc.{e+1}" if e != -1 else ""
        print(f"  Étud.{i+1:2d} → {s:<20} {enc}")

    print("\n--- Détail des affectations Gale-Shapley ---")
    for i, j, r, e in gs_a:
        s   = f"Sujet {j+1:2d} (rang {r})" if j != -1 else "NON AFFECTÉ"
        enc = f"Enc.{e+1}" if e != -1 else ""
        print(f"  Étud.{i+1:2d} → {s:<20} {enc}")


def print_discussion(cp_m, gs_m, r_sat_aff):
    print("\n--- Discussion ---")
    gs_gain = (gs_m['sat_moy_aff'] - r_sat_aff) / r_sat_aff * 100
    cp_gain = (cp_m['sat_moy_aff'] - r_sat_aff) / r_sat_aff * 100
    print(f"  CP-MZN améliore la sat. des affectés de {cp_gain:+.1f}% vs aléatoire")
    print(f"  GS     améliore la sat. des affectés de {gs_gain:+.1f}% vs aléatoire")
    print(f"  CP-MZN et GS réduisent la variance de charge vs aléatoire")
    print(f"  Avantage CP-MZN : solution optimale garantie par le solveur (Score={1030}).")
    print(f"  Contraintes indisponibles en GS : équité pondérée (α/β), ")
    print(f"    multi-objectif natif, contraintes globales arbitraires.")
    print(f"  Avantage GS : garantie de stabilité formelle.")


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":
    random.seed(42)

    # --- CP MiniZinc ---
    t0 = time.perf_counter()
    cp_a, cp_l = cp_minizinc()
    t_cp = (time.perf_counter() - t0) * 1000
    cp_m = compute_metrics(cp_a, cp_l)

    # --- Gale-Shapley ---
    t0 = time.perf_counter()
    gs_a, gs_l = gale_shapley()
    t_gs = (time.perf_counter() - t0) * 1000
    gs_m = compute_metrics(gs_a, gs_l)

    # --- Aléatoire × 1000 ---
    rands = []
    t0 = time.perf_counter()
    for _ in range(1000):
        ra, rl = random_assignment()
        rands.append(compute_metrics(ra, rl))
    t_rand = (time.perf_counter() - t0) * 1000

    r_sat_glob = float(np.mean([m['sat_moy_glob'] for m in rands]))
    r_std_glob = float(np.std( [m['sat_moy_glob'] for m in rands]))
    r_sat_aff  = float(np.mean([m['sat_moy_aff']  for m in rands]))
    r_std_aff  = float(np.std( [m['sat_moy_aff']  for m in rands]))
    r_deq      = float(np.mean([m['deseq']         for m in rands]))
    r_var      = float(np.mean([m['var_charge']    for m in rands]))
    r_aff      = float(np.mean([m['affectes']      for m in rands]))
    r_tot      = float(np.mean([m['sat_tot']       for m in rands]))

    # --- Affichage ---
    print_metrics_table(cp_m, gs_m, r_sat_glob, r_std_glob,
                        r_sat_aff, r_std_aff, r_deq, r_var, r_aff, r_tot)
    print_rank_distribution(cp_m, gs_m)
    print_load(cp_m, gs_m)
    print(f"\nTemps : CP-MZN={t_cp:.2f}ms  GS={t_gs:.2f}ms  Aléat.×1000={t_rand:.1f}ms")
    print_discussion(cp_m, gs_m, r_sat_aff)
    print_assignments(cp_a, gs_a)