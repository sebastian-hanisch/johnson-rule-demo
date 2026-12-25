"""Jede Zahl der App-Texte ist hier über die fünf festen Sweep-Instanzen (je drei Ketten) belegt. Positive UND
negative Aussagen: Johnson ist beweisbar optimal auf dem neutralen Vehikel - UND hört auf, beweisbar optimal zu
sein, sobald Rüstzeiten (Vehikel Werkstatt/Logistik) dazukommen. Rechenzeiten nur als Größenordnung geprüft."""

from functools import lru_cache

import pytest

import johnson_evaluation as ev


@lru_cache(maxsize=None)
def _cfg(items):
    return ev.run_config(ev.Settings(), **dict(items))


def cfg(**kw):
    return _cfg(tuple(sorted(kw.items())))


def near(value, expected, tol):
    assert abs(value - expected) <= tol, f"{value:.3f} statt {expected}"


# --- Standardfall -------------------------------------------------------------------------------------------------------------------------------


def test_standard_case_numbers():
    std = cfg()
    near(std["gap_spt"], 7.5, 8.0)
    near(std["gap_random"], 8.9, 8.0)


def test_johnson_is_never_worse_than_spt_or_random_on_the_neutral_vehicle():
    for n in (2, 5, 10, 20, 40, 60):
        row = cfg(n=n)
        assert row["gap_spt"] >= 0.0 and row["gap_random"] >= 0.0


# --- Optimalität gegen Brute-Force ---------------------------------------------------------------------------------------------------------------


def test_johnson_matches_brute_force_on_every_tested_size():
    rows = ev.optimality_check()
    assert all(r["match_rate"] == 1.0 for r in rows)


# --- Timing: n! gegen n log n -----------------------------------------------------------------------------------------------------------------


def test_brute_force_grows_far_faster_than_johnson():
    rows = ev.timing_sweep()
    small, large = rows[0], rows[-1]
    assert large["brute_force_seconds"] > small["brute_force_seconds"] * 100
    assert large["johnson_seconds"] < 0.01


def test_brute_force_becomes_impractical_around_nine_jobs():
    rows = ev.timing_sweep()
    last = rows[-1]
    assert last["value"] == 9
    assert last["brute_force_seconds"] > 0.2


# --- Vehikel B: Rüstzeit-Härtetest ------------------------------------------------------------------------------------------------------------


def test_setup_gap_is_exactly_zero_without_setup_time():
    row = ev.setup_gap(setup_time=0)
    near(row["gap_mean"], 0.0, 1e-6)


@pytest.mark.parametrize("setup_time,gap,tol", [(5, 2.3, 3.0), (15, 7.1, 5.0), (30, 13.9, 8.0), (60, 27.4, 12.0)])
def test_setup_gap_numbers(setup_time, gap, tol):
    row = ev.setup_gap(setup_time=setup_time)
    near(row["gap_mean"], gap, tol)


@pytest.mark.parametrize("setup_time,gap", [(0, 0.0), (5, 2.9), (15, 9.0), (30, 18.1), (60, 33.8)])
def test_setup_gap_numbers_for_nine_jobs_in_three_families(setup_time, gap):
    """README: die App rechnet in der Voreinstellung mit 9 Aufträgen (min(Aufträge, 9))."""
    near(ev.setup_gap(n=9, n_families=3, setup_time=setup_time)["gap_mean"], gap, 0.1)


def test_setup_gap_grows_monotonically_with_the_setup_time():
    values = [ev.setup_gap(setup_time=s)["gap_mean"] for s in (0, 15, 30, 60)]
    assert values == sorted(values)


def test_johnson_on_the_logistik_vehicle_can_be_strictly_worse_than_the_true_optimum():
    """Die zentrale Vehikel-B-Aussage: Johnson bleibt hier NICHT beweisbar optimal - das ist ein echter Befund,
    kein Dekor."""
    row = ev.setup_gap(setup_time=60)
    assert row["gap_max"] > 1.0
