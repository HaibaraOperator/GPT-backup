"""Independent cubic graph sums and residues of the supplied mountain identity."""

from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations
from pathlib import Path
import json


def tree(poly, channel, pion=False):
    m = len(poly)
    if pion and m % 2:
        return F(0)
    if m <= 3:
        return F(1)

    def mass(i, j):
        return F(0) if j - i == 1 else channel(poly[i], poly[j])

    @lru_cache(None)
    def current(i, j):
        if j - i == 1:
            return F(1)
        if not pion:
            return sum(current(i, k) * current(k, j) for k in range(i + 1, j)) / mass(i, j)
        if (j - i) % 2 == 0:
            return sum(current(i, k) * current(k, j) for k in range(i + 1, j))
        return sum((-1)**(k-i) * (mass(k, j)-mass(i, k)) * current(i, k) * current(k, j)
                   for k in range(i+1, j)) / mass(i, j)

    last = m - 1
    if not pion:
        return sum(current(0, k) * current(k, last) for k in range(1, last))
    return sum((-1)**k * (mass(k, last)-mass(0, k)) * current(0, k) * current(k, last)
               for k in range(1, last))


def arc(n, i, j, full=False):
    if i == j and full:
        return [((i - 1 + h) % n) + 1 for h in range(n + 1)]
    return [((i - 1 + h) % n) + 1 for h in range((j - i) % n + 1)]


def data(n, seed=0, near=False, cut=None, zero=False):
    a = {i: F(101 + 13*i + 2*seed) for i in range(1, n+1)}
    b = {i: F(211 + 17*i + 3*seed) for i in range(1, n+1)}
    if cut is not None:
        a[cut] = F(0)
    if zero:
        b[1] = -a[n]
    X = {(i, j): F(401 + 37*i + 19*j + 7*seed)
         for i in range(1, n+1) for j in range(1, n+1)}
    for i in range(1, n+1):
        X[i, i % n + 1] = F(0)
    if near or zero:
        for i in range(1, n+1):
            for j in range(1, i+1):
                if (i, j) != (n, 1):
                    X[i, j] = a[i] + b[j]
    return a, b, X


def loop(n, radial, X, cut=None):
    total = F(0)
    for size in range(1, n+1):
        for subset in combinations(range(1, n+1), size):
            if cut is not None and cut not in subset:
                continue
            term = F(1)
            for h in subset:
                if h != cut:
                    term /= radial[h]
            for k, i in enumerate(subset):
                j = subset[(k+1) % size]
                poly = arc(n, i, j, full=(size == 1))
                if len(poly) > 2:
                    term *= tree(poly, lambda u, v: X[u, v]) / X[i, j]
            total += term
    return total


def inner(poly, a, b, X, pion=False):
    def ch(u, v):
        if u == "L":
            return b[v]
        if v == "R":
            return a[u]
        return X[u, v]
    return tree(poly, ch, pion)


def opened(n, r, a, X, pion=False):
    poly = arc(n, r, r, full=True) + ["p"]
    return tree(poly, lambda u, v: a[u] if v == "p" else X[u, v], pion)


def mountain(n, a, b, X):
    total = (1/a[n] + 1/b[1]) * inner(["L"] + list(range(1, n+1)) + ["R"], a, b, X)
    for i in range(1, n+1):
        for j in range(1, i+1):
            if (i, j) == (n, 1):
                continue
            T = inner(["L"] + list(range(j, i+1)) + ["R"], a, b, X)
            B = tree(arc(n, i, j, full=i == j), lambda u, v: X[u, v])
            total += (a[i]+b[j]-X[i, j]) / (a[i]*b[j]*X[i, j]) * T * B
    return total


def mountain_residue(n, r, a, b, X):
    if r == n:
        total = inner(["L"] + list(range(1, n+1)) + ["R"], a, b, X)
    else:
        total = ((1/a[n] + 1/b[1])
                 * inner(["L"] + list(range(1, r+1)) + ["R"], a, b, X)
                 * inner(list(range(r, n+1)) + ["R"], a, b, X))
    for i in range(r, n+1):
        for j in range(1, r+1):
            if (i, j) == (n, 1):
                continue
            B = tree(arc(n, i, j, full=i == j), lambda u, v: X[u, v])
            if i == r:
                total += ((b[j]-X[r, j])/(b[j]*X[r, j])
                          * inner(["L"] + list(range(j, r+1)) + ["R"], a, b, X)*B)
            else:
                total += ((a[i]+b[j]-X[i, j])/(a[i]*b[j]*X[i, j])
                          * inner(["L"] + list(range(j, r+1)) + ["R"], a, b, X)
                          * inner(list(range(r, i+1)) + ["R"], a, b, X)*B)
    return total


checks = []


def check(name, actual, expected):
    assert actual == expected, (name, actual, expected)
    checks.append(name)


for n in range(2, 9):
    for seed in range(2):
        a, b, X = data(n, seed)
        check(f"generic mountain n={n} seed={seed}", mountain(n, a, b, X), loop(n, a, X)+loop(n, b, X))
        for r in range(1, n+1):
            # A single sector is enough for a generic plus-pole residue.
            a, b, X = data(n, seed, cut=r)
            target = opened(n, r, a, X)
            check(f"graph cut tree n={n} r={r} seed={seed}", loop(n, a, X, cut=r), target)
            check(f"residue decomposition n={n} r={r} seed={seed}", mountain_residue(n, r, a, b, X), target)

    a, b, X = data(n, near=True)
    P = 1/a[n]+1/b[1]
    check(f"near mountain loop-tree n={n}", loop(n, a, X)+loop(n, b, X),
          P*inner(["L"]+list(range(1, n+1))+["R"], a, b, X))
    for r in range(1, n+1):
        a, b, X = data(n, near=True, cut=r)
        if r == n:
            expected = inner(["L"]+list(range(1, n+1))+["R"], a, b, X)
        else:
            expected = ((1/a[n]+1/b[1])
                        * inner(["L"]+list(range(1, r+1))+["R"], a, b, X)
                        * inner(list(range(r, n+1))+["R"], a, b, X))
        check(f"near mountain cut n={n} r={r}", opened(n, r, a, X), expected)
        if n % 2 == 0 and r % 2 == 0:
            if r == n:
                expected_pi = inner(["L"]+list(range(1, n+1))+["R"], a, b, X, True)
            else:
                expected_pi = ((1/a[n]+1/b[1])
                               * inner(["L"]+list(range(1, r+1))+["R"], a, b, X, True)
                               * inner(list(range(r, n+1))+["R"], a, b, X, True))
            check(f"NLSM induced tree cut n={n} r={r}", opened(n, r, a, X, True), expected_pi)
        if r < n:
            a, b, X = data(n, cut=r, zero=True)
            check(f"regular nonendpoint mountain tree zero n={n} r={r}", opened(n, r, a, X), F(0))
    print(f"n={n}: checks passed", flush=True)

for seed in range(2):
    n, rho = 6, F(31 + seed)
    a, b, X = data(n, seed, zero=True)
    X[4, 1] -= rho
    coeff = rho/(a[4]*b[1]*X[4, 1])
    T6 = inner(["L", 1, 2, 3, 4, "R"], a, b, X)
    B4 = tree([4, 5, 6, 1], lambda u, v: X[u, v])
    check(f"proper defect full loop n=6 seed={seed}", loop(n, a, X)+loop(n, b, X), coeff*T6*B4)
    a, b, X = data(n, seed, cut=2, zero=True)
    X[4, 1] -= rho
    coeff = rho/(a[4]*b[1]*X[4, 1])
    rhs = coeff*(1/b[2]+1/a[1])*(1/X[2, 4]+1/a[3])*(1/X[4, 6]+1/X[5, 1])
    check(f"proper defect three A4 trees n=6 seed={seed}", opened(n, 2, a, X), rhs)
    rhs_pi = -coeff*(b[2]+a[1])*(X[2, 4]+a[3])*(X[4, 6]+X[5, 1])
    check(f"proper defect three pion A4 trees n=6 seed={seed}", opened(n, 2, a, X, True), rhs_pi)

report = {"passed": len(checks), "checks": checks,
          "scope": "Exact rational tests at stated points, not all-kinematics symbolic proofs; analytic residue derivations are in Section 12."}
Path(__file__).with_name("mountain_residue_checks.json").write_text(json.dumps(report, indent=2)+"\n")
print(json.dumps({"passed": len(checks)}))
