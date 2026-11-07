"""Exact rational checks of all radial cuts of the six-point surface split."""

from verify_mountain_residues import F, data, loop, opened
from pathlib import Path
import json


def split(radial, lower, s, t):
    X = dict(lower)
    X[5, 1] = s
    for i in range(1, 4):
        X[i, 6] = lower[i, 5] + t
    X[4, 6] = t
    X[5, 6] = X[6, 1] = F(0)
    for j in range(2, 6):
        X[6, j] = lower[5, j] + t
    X[6, 6] = lower[5, 5] + 2*t
    Y = dict(radial)
    Y[6] = radial[5] + t
    return Y, X


checks = []


def check(name, actual, expected):
    assert actual == expected, (name, actual, expected)
    checks.append(name)


for seed in range(2):
    y, _, x = data(5, seed)
    s, t = F(17+seed), F(31+seed)
    P = 1/s + 1/t
    Y, X = split(y, x, s, t)
    check(f"full split seed={seed}", loop(6, Y, X), P*loop(5, y, x))
    Y, X = split(y, x, -t, t)
    check(f"uncut boundary zero seed={seed}", loop(6, Y, X), F(0))
    for q in range(1, 6):
        cut_y = dict(y)
        cut_y[q] = F(0)
        Y, X = split(cut_y, x, s, t)
        parent = opened(6, q, Y, X)
        check(f"graph/tree q={q} seed={seed}", loop(6, Y, X, cut=q), parent)
        check(f"inherited split q={q} seed={seed}", parent, P*opened(5, q, cut_y, x))
        Y, X = split(cut_y, x, -t, t)
        check(f"inherited zero q={q} seed={seed}", opened(6, q, Y, X), F(0))
    cut_y = dict(y)
    cut_y[5] = -t
    Y, X = split(cut_y, x, s, t)
    parent = opened(6, 6, Y, X)
    check(f"shifted graph/tree seed={seed}", loop(6, Y, X, cut=6), parent)
    check(f"shifted split zero seed={seed}", parent, F(0))
    Y, X = split(cut_y, x, -t, t)
    check(f"shifted boundary zero seed={seed}", opened(6, 6, Y, X), F(0))

report = {
    "passed": len(checks),
    "checks": checks,
    "scope": "Two exact rational samples; all six radial cuts. Analytic proof is in section 9.5.",
}
Path(__file__).with_name("boundary_residue_checks.json").write_text(json.dumps(report, indent=2)+"\n")
print(json.dumps({"boundary_residue_checks_passed": len(checks)}))
