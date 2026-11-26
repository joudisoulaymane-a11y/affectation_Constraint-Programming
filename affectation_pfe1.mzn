include "all_different.mzn";

int: n;   % Nombre d'étudiants
int: P;   % Nombre de sujets
int: E;   % Nombre d'encadrants
int: k;   % Capacité maximale par encadrant 


array[1..n, 1..P] of int: pref;
array[1..n, 1..P] of 0..1: compatible;
array[1..P] of int: responsable;


array[1..n] of var 1..P: sujet;
array[1..n] of var 1..E: encadrant;
array[1..E] of var 0..k: charge;
var 0..n: desequilibre;


constraint alldifferent(sujet);
constraint forall(i in 1..n)(
    encadrant[i] = responsable[sujet[i]]
);
constraint forall(e in 1..E)(
    charge[e] = count(encadrant, e)
);
constraint forall(e in 1..E)(
    charge[e] <= k
);
constraint forall(i in 1..n)(
    compatible[i, sujet[i]] = 1
);
constraint desequilibre = max(charge) - min(charge);


int: alpha = 10;   % Poids de la satisfaction
int: beta  = 5;    % Poids de l'équité de charge

var int: satisfaction_totale =
    sum(i in 1..n)(
            (5 + 1 - pref[i, sujet[i]]));
var int: score = alpha * satisfaction_totale - beta * desequilibre;

% solve maximize score;
solve :: int_search(sujet, first_fail, indomain_min)
      maximize score;


output [
    "=== RÉSULTATS DE L'AFFECTATION PFE ===\n",
    "Satisfaction totale  : ", show(satisfaction_totale), "/", show(n*5), "\n",
    "Satisfaction moyenne : ", show_float(4,2, int2float(satisfaction_totale)/int2float(n)), "\n",
    "Déséquilibre charge  : ", show(desequilibre), "\n",
    "Score objectif       : ", show(score), "\n\n",
    "--- Affectations ---\n"
] ++
[
    "Étudiant " ++ show(i) ++
    " → Sujet " ++ show(sujet[i]) ++
    " (rang=" ++ show(pref[i, sujet[i]]) ++ ")" ++
    " | Encadrant " ++ show(encadrant[i]) ++ "\n"
    | i in 1..n
] ++
["\n--- Charge des encadrants ---\n"] ++
[
    "Encadrant " ++ show(e) ++ " : " ++ show(charge[e]) ++ " étudiant(s)\n"
    | e in 1..E
];
