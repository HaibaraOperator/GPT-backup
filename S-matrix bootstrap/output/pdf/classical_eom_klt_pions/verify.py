"""Exact checks for the classical EOM and stringy-pion note."""
from functools import lru_cache
from itertools import combinations
import json
from pathlib import Path
import sympy as s

tau, kappa = s.symbols("tau kappa")
checks = []


def check(name, residual):
    result = s.factor(residual)
    assert result == 0, (name, result)
    checks.append({"check": name, "result": "PASS"})
    print(name + ": PASS", flush=True)


def edge(a, b):
    return tuple(sorted((a, b)))


@lru_cache(None)
def q(e):
    return s.Symbol("q%d%d" % e)


def dissections(polygon):
    boundary = {edge(polygon[i], polygon[(i + 1) % len(polygon)])
                for i in range(len(polygon))}
    chords = [e for e in combinations(sorted(polygon), 2) if e not in boundary]

    def crossing(e, f):
        a, b = sorted(polygon.index(v) for v in e)
        c, d = sorted(polygon.index(v) for v in f)
        return a < c < b < d or c < a < d < b

    for count in range(len(polygon) - 2):
        for cuts in combinations(chords, count):
            if any(crossing(e, f) for e, f in combinations(cuts, 2)):
                continue
            faces = [polygon]
            for a, b in cuts:
                for index, face in enumerate(faces):
                    if a in face and b in face:
                        i, j = sorted((face.index(a), face.index(b)))
                        if j - i not in (1, len(face) - 1):
                            faces[index:index + 1] = [face[i:j + 1],
                                                     face[j:] + face[:i + 1]]
                            break
                else:
                    raise AssertionError("Cut did not split a face")
            yield cuts, faces


@lru_cache(None)
def direct(polygon):
    terms = []
    for cuts, faces in dissections(polygon):
        if any(len(f) % 2 == 0 for f in faces):
            continue
        weight = s.prod(s.catalan((len(f) - 3) // 2)
                        * kappa ** ((len(f) - 3) // 2) for f in faces)
        terms.append(weight * s.prod(q(e) for e in cuts))
    return s.expand(sum(terms))


def geometric(polygon):
    return s.expand(sum(tau ** sum(len(f) - 3 for f in faces)
                        * s.prod(q(e) - tau / 2 for e in cuts)
                        for cuts, faces in dissections(polygon)))


def root(polygon):
    if len(polygon) == 3:
        return s.Integer(1)
    ans = q(edge(polygon[1], polygon[-1])) * direct(polygon[1:])
    ans += q(edge(polygon[0], polygon[-2])) * direct(polygon[:-1])
    for j in range(2, len(polygon) - 2):
        ans += (q(edge(polygon[0], polygon[j]))
                * q(edge(polygon[j], polygon[-1])) + kappa) \
                * direct(polygon[:j + 1]) * direct(polygon[j:])
    return s.expand(ans)


phi = s.Symbol("phi")
H = phi ** 2 / (1 - tau * phi)
Psi = phi + tau * H / 2
check("Change of current", Psi ** 2 - H - tau ** 2 * H ** 2 / 4)
for n in range(3, 9):
    p = tuple(range(1, n + 1))
    check("Geometric vs Catalan trees n=%d" % n,
          geometric(p) - direct(p).subs(kappa, -tau ** 2 / 4))
    check("BKNT recursion n=%d" % n, root(p) - direct(p))

a, b, c, d, e, f, g, h, i = s.symbols("Y13 Y24 Y35 Y46 Y15 Y26 Y14 Y25 Y36")
ys = {(1, 3): a, (2, 4): b, (3, 5): c, (4, 6): d, (1, 5): e,
      (2, 6): f, (1, 4): g, (2, 5): h, (3, 6): i}
subs = {q(e): (-kappa * y if sum(e) % 2 == 0 else 1 / y)
        for e, y in ys.items()}
six = ((a+b)*(d+e)/g + (b+c)*(e+f)/h + (c+d)*(f+a)/i
       - (a+b+c+d+e+f) - kappa*(a*c*e+b*d*f))
five = 1 - (a+b)/g - (b+c)/h + kappa*a*c
check("Shifted five-point", direct((1, 2, 3, 4, 5)).subs(subs)/kappa - five)
check("Shifted six-point", direct((1, 2, 3, 4, 5, 6)).subs(subs)/kappa**2 - six)
mixed = 1 - (b+c)/h - (c+d)/i + kappa*b*d
R14 = 1 - kappa*a*b - (a+b)/g
R15 = 1 + kappa*a*e + (a-e)/h
R16 = -a-f
split = R14*(-d-e) + R15*(-b-c) + R16*mixed
check("Pion HOSF joining", split-six)
locus = {g: (a+b)/(1-kappa*a*b), e: (a+h)/(1-kappa*a*h)}
check("First joining zero", R14.subs(locus, simultaneous=True))
check("Second joining zero", R15.subs(locus, simultaneous=True))
check("Double-zero splitting", (split-R16*mixed).subs(locus, simultaneous=True))
soft = {e: 0, f: 0, g: d, i: a}
check("Adler cancellation", split.subs(soft, simultaneous=True))
check("Mixed zero on soft intersection",
      mixed.subs({i: a, h: -a, d: (a+b)/(1-kappa*a*b)}, simultaneous=True))
check("Massless pole residue", s.cancel(g*six).subs(g, 0) - (a+b)*(d+e))
Path(__file__).with_name("verification.json").write_text(
    json.dumps({"checks": checks, "total": len(checks)}, indent=2) + "\n")
