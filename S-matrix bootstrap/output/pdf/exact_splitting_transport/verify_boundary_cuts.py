"""Exact checks for the illustrated boundary-cut addendum."""

import itertools
import json
from pathlib import Path

import sympy as s


def triangulations(n):
    diagonals = [
        (i, j) for i in range(n) for j in range(i + 2, n)
        if (i, j) != (0, n - 1)
    ]

    def crossing(e, f):
        a, b = e
        c, d = f
        return a < c < b < d or c < a < d < b

    return [
        edges for edges in itertools.combinations(diagonals, n - 3)
        if not any(crossing(e, f) for e, f in itertools.combinations(edges, 2))
    ]


def t5(u, v, a, b, c):
    return 1 / (u * v) + 1 / (a * b) + 1 / (u * c) + 1 / (v * a) + 1 / (b * c)


checks = {}


def check(name, condition):
    assert condition, name
    checks[name] = True


u, v, a, b, c = s.symbols("u v a b c", nonzero=True)
pent = triangulations(5)
channel = {(0, 2): u, (0, 3): v, (1, 3): a, (1, 4): b, (2, 4): c}
enumerated = sum(s.prod(1 / channel[e] for e in tri) for tri in pent)
check("pentagon_triangulation_count_5", len(pent) == 5)
check("pentagon_matches_T5", s.cancel(enumerated - t5(u, v, a, b, c)) == 0)
rhs = (u + a - v) / (u * a * v) + (u + b) / (u * b) * (1 / a + 1 / c)
check("generic_five_term_HOSF", s.cancel(enumerated - rhs) == 0)
check("h_zero_triple_factor", s.cancel(enumerated.subs(v, u + a) - (1/u + 1/b)*(1/a + 1/c)) == 0)
check("h_beta_zero", s.cancel(enumerated.subs({v: u + a, b: -u})) == 0)
left_point = dict(zip((u, v, a, b, c), (2, 5, 3, -2, 7)))
check("left_regular_point_zero", enumerated.subs(left_point) == 0)
check("left_no_uncut_zero_denominator", all(x != 0 for x in left_point.values()))
right_point = dict(zip((u, v, a, b, c), (13, 17, 19, 23, 29)))
right_value = enumerated.subs(right_point)
check("right_partner_nonzero", right_value != 0)
terms25 = [
    s.prod(1 / channel[e] for e in l).subs(left_point)
    * s.prod(1 / channel[e] for e in r).subs(right_point)
    for l, r in itertools.product(pent, repeat=2)
]
check("double_cut_has_25_graph_pairs", len(terms25) == 25)
check("all_25_individual_terms_nonzero", all(x != 0 for x in terms25))
check("double_cut_25_term_sum_zero", sum(terms25) == 0)
check("opened_octagon_count_132", len(triangulations(8)) == 132)

# Right hexagon after C13: (p,3,4,5,6,1), with the induced surface split.
ss, tt = s.symbols("s t", nonzero=True)
hex_channels = {
    (0, 2): u, (0, 3): v, (0, 4): v + tt,
    (1, 3): a, (1, 4): a + tt, (1, 5): b,
    (2, 4): tt, (2, 5): c, (3, 5): ss,
}
hex_tris = triangulations(6)
hex_sum = sum(s.prod(1 / hex_channels[e] for e in tri) for tri in hex_tris)
check("hexagon_triangulation_count_14", len(hex_tris) == 14)
check("induced_A6_split_14_terms", s.cancel(hex_sum - (1/ss + 1/tt)*enumerated) == 0)

# p_i denotes 2 ell.k_i; s_ij denotes 2 k_i.k_j. Set ell^2=0.
p1, p2, p3, s12, s13, s23 = s.symbols("p1 p2 p3 s12 s13 s23")
Y2, Y3, Y4 = p1, p1 + p2 + s12, p1 + p2 + p3 + s12 + s13 + s23
X13, X14 = s12, s12 + s13 + s23
h = Y2 + X13 - Y3
beta = Y2 + X14
check("physical_h_equals_minus_2ell_k2", s.expand(h + p2) == 0)
check("physical_beta_on_Y4_cut", s.expand((beta - Y4) + p2 + p3) == 0)
check("physical_beta_on_h_zero_equals_minus_2ell_k3", s.expand((beta - Y4).subs(p2, 0) + p3) == 0)

report = {
    "passed": len(checks),
    "checks": checks,
    "right_partner_value": str(right_value),
    "zero_example_terms": [str(term) for term in terms25],
    "scope": "Exact cut algebra only; no full one-loop enumeration or phase-space integration.",
}
Path(__file__).with_name("boundary_cut_checks.json").write_text(json.dumps(report, indent=2) + "\n")
print(json.dumps({"passed": len(checks), "right_partner_value": str(right_value)}, indent=2))
