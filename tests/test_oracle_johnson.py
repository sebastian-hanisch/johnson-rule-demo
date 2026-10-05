"""Orakel-Test: Johnson-Cmax gegen eine unabhängige Rechnung (Permutationen + geschlossene Formel für Cmax, eigene
Simulation für die Rüstzeit-Variante) auf zufälligen kleinen Instanzen mit vielen Gleichständen."""

import itertools
import random

import numpy as np

import johnson_algorithm as A


def _cmax_formula(p1, p2, order):
    """Zweimaschinen-Flow-Shop ohne Rüstzeit: Cmax = max_k (Summe p1 bis k + Summe p2 ab k)."""
    a = [int(p1[j]) for j in order]
    b = [int(p2[j]) for j in order]
    return max(sum(a[: k + 1]) + sum(b[k:]) for k in range(len(order)))


def _cmax_sim(p1, p2, order, fam, setup):
    free1 = free2 = 0
    last = None
    out = 0
    for j in order:
        s = int(setup[last][fam[j]]) if last is not None else 0
        fin1 = free1 + s + int(p1[j])
        free1 = fin1
        fin2 = max(fin1, free2 + s) + int(p2[j])
        free2 = fin2
        out = fin2
        last = fam[j]
    return out


def test_johnson_cmax_equals_enumerated_optimum_with_independent_formula():
    rng = random.Random(7)
    for _ in range(150):
        n = rng.randint(1, 6)
        hi = rng.choice([2, 3, 5, 100])
        p1 = np.array([rng.randint(1, hi) for _ in range(n)])
        p2 = np.array([rng.randint(1, hi) for _ in range(n)])
        opt = min(_cmax_formula(p1, p2, perm) for perm in itertools.permutations(range(n)))
        res = A.johnson(p1, p2)
        assert sorted(res.order.tolist()) == list(range(n))
        assert res.cmax == opt
        assert _cmax_formula(p1, p2, res.order) == opt
        assert A.brute_force_optimal(p1, p2).cmax == opt


def test_setup_variant_matches_independent_simulation_and_enumeration():
    rng = random.Random(11)
    for _ in range(60):
        n = rng.randint(1, 5)
        p1 = np.array([rng.randint(1, 20) for _ in range(n)])
        p2 = np.array([rng.randint(1, 20) for _ in range(n)])
        fam = [rng.randint(0, 2) for _ in range(n)]
        s = rng.choice([0, 5, 30])
        setup = [[0 if a == b else s for b in range(3)] for a in range(3)]
        order = rng.sample(range(n), n)
        assert A.evaluate_order(p1, p2, order, np.array(fam), np.array(setup)).cmax == _cmax_sim(p1, p2, order, fam, setup)
        opt = min(_cmax_sim(p1, p2, perm, fam, setup) for perm in itertools.permutations(range(n)))
        assert A.brute_force_optimal(p1, p2, np.array(fam), np.array(setup)).cmax == opt
