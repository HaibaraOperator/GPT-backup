"""Exact six-point checks of the HOSF large-z coefficients and residue moments."""
from pathlib import Path
import json

import sympy as s

from checks import triangulations


z = s.Symbol("z")
alpha, beta, gamma = s.symbols("alpha beta gamma", nonzero=True)
edges = ("13", "14", "15", "24", "25", "26", "35", "36", "46")
X = dict(zip(edges, s.symbols("X13 X14 X15 X24 X25 X26 X35 X36 X46")))
slopes = {"13": 0, "14": alpha, "15": alpha + gamma,
          "24": beta, "25": beta + gamma, "26": beta - alpha,
          "35": gamma, "36": -alpha, "46": 0}
D = {e: X[e] + slopes[e] * z for e in edges}
R = {"16": X["14"] + X["36"],
     "15": X["14"] + X["35"] - X["15"],
     "25": X["24"] + X["35"] - X["25"],
     "26": X["24"] + X["36"] - X["26"]}
terms = {
    "16": R["16"] / (D["14"] * D["36"])
          * (1 / X["13"] + 1 / D["24"])
          * (1 / D["35"] + 1 / X["46"]),
    "15": R["15"] / (D["14"] * D["35"] * D["15"])
          * (1 / X["13"] + 1 / D["24"]),
    "25": R["25"] / (D["24"] * D["35"] * D["25"])
          * (1 / D["15"] + 1 / D["26"]),
    "26": R["26"] / (D["24"] * D["36"] * D["26"])
          * (1 / D["35"] + 1 / X["46"]),
}
expected_leading = {
    "16": -R["16"] / (alpha**2 * X["13"] * X["46"]),
    "15": R["15"] / (alpha * gamma * (alpha + gamma) * X["13"]),
    "25": R["25"] / (beta * gamma * (alpha + gamma) * (beta - alpha)),
    "26": -R["26"] / (alpha * beta * (beta - alpha) * X["46"]),
}
powers = {"16": 2, "15": 3, "25": 4, "26": 3}
for name, term in terms.items():
    numerator, denominator = s.fraction(s.cancel(term))
    npoly, dpoly = s.Poly(numerator, z), s.Poly(denominator, z)
    assert dpoly.degree() - npoly.degree() == powers[name]
    assert s.cancel(npoly.LC() / dpoly.LC() - expected_leading[name]) == 0

# Lagrange's polynomial identity proves all the generic moment cancellations.
lagrange_checks = 0
for count in (4, 5):
    roots = s.symbols(f"r0:{count}")
    for degree in range(count):
        moment = sum(r**degree / s.prod(r - other for other in roots if other != r)
                     for r in roots)
        assert s.cancel(moment - int(degree == count - 1)) == 0
        lagrange_checks += 1

sample = dict(zip(X.values(), map(s.Integer, (1, -1, -15, -6, -30, -14, -6, 4, 1))))
sample.update({alpha: s.Integer(1), beta: s.Integer(3), gamma: s.Integer(2)})
expected_poles = {"16": [1, 2, 3, 4], "15": [1, 2, 3, 5],
                  "25": [2, 3, 5, 6, 7], "26": [2, 3, 4, 7]}
expected_residues = {
    "16": [s.Rational(x, 4) for x in (2, 1, 4, -7)],
    "15": [s.Rational(x, 27) for x in (3, 4, -12, 5)],
    "25": [s.Rational(x, 600) for x in (-19, 35, -20, -5, 9)],
    "26": [s.Rational(x, 20) for x in (-2, -5, 10, -3)],
}
records = []
sample_terms = {}
for name, term in terms.items():
    value = s.cancel(term.subs(sample))
    sample_terms[name] = value
    numerator, denominator = s.fraction(value)
    roots = sorted(s.solve(denominator, z))
    assert roots == expected_poles[name]
    derivative = s.diff(denominator, z)
    residues = [s.cancel(numerator.subs(z, r) / derivative.subs(z, r)) for r in roots]
    assert residues == expected_residues[name]
    assert all(residues)
    moments = [sum(r**m * residue for r, residue in zip(roots, residues))
               for m in range(powers[name])]
    assert all(moment == 0 for moment in moments[:-1])
    assert moments[-1] == expected_leading[name].subs(sample)
    partial_fractions = sum(residue / (z - r) for r, residue in zip(roots, residues))
    assert s.cancel(value - partial_fractions) == 0
    records.append({"term": name, "source": str(R[name].subs(sample)),
                    "poles": list(map(str, roots)), "residues": list(map(str, residues)),
                    "moments": list(map(str, moments)), "power": powers[name]})

direct = sum(s.prod(1 / D[f"{a}{b}"].subs(sample) for a, b in tri)
             for tri in triangulations(tuple(range(1, 7))))
assert s.cancel(direct - sum(sample_terms.values())) == 0
report = {"generic_leading_coefficients": 4, "lagrange_identities": lagrange_checks,
          "individual_nonzero_residues": sum(len(row["residues"]) for row in records),
          "vanishing_moments": sum(power - 1 for power in powers.values()),
          "direct_14_diagram_amplitude_match": True, "sample": records}
Path(__file__).with_suffix(".json").write_text(json.dumps(report, indent=2))
print(json.dumps(report, indent=2))
