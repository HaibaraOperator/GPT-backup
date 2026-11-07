"""Recompute weight-three restrictions and export usable numerator conditions.

All channel names remain Xij. The catalogue denotes loci of the diagonal
disk integral, not different orderings or distinct scalar theories.
"""
from collections import Counter
from functools import lru_cache
from itertools import combinations
from pathlib import Path
import json
import sympy as s
from sympy.polys.rings import ring
from sympy.polys.domains import QQ
from audit_145_disks import basis, diagrams

ROOT = Path(__file__).resolve().parent
records = json.loads((ROOT / 'catalogue_145.json').read_text())['records']
previous = {r['id']: r for r in json.loads((ROOT / 'catalogue_145_audit.json').read_text())}


def restricted(record):
    bs = basis(record['n'])
    matrix = s.Matrix([[row.get('%d%d' % e, 0) for e in bs] for row in record['rows']])
    reduced, pivots = matrix.rref()
    free = [i for i in range(len(bs)) if i not in pivots]
    R, *variables = ring(','.join('X%d%d' % bs[i] for i in free), QQ)
    forms = {bs[i]: variables[j] for j, i in enumerate(free)}
    for j, pivot in enumerate(pivots):
        forms[bs[pivot]] = -sum((QQ.from_sympy(reduced[j, i]) * forms[bs[i]]
                                for i in free), R.zero)
    assert all(forms.values())
    x = lambda a, b: forms.get(tuple(sorted((a, b))), R.zero)
    denominator = s.prod(forms.values())
    sectors = {4: R.zero, 5: R.zero, 6: R.zero}
    counts = Counter()
    for size, cuts, face in diagrams(record['n']):
        if not size:
            continue
        counts[size] += 1
        complement = s.prod(forms[e] for e in bs if e not in cuts)
        if size == 4:
            weight = (x(face[0], face[2]) + x(face[1], face[3])) ** 2
        elif size == 5:
            weight = -2 * sum((x(face[i], face[(i + 2) % 5]) for i in range(5)), R.zero)
        else:
            weight = 6
        sectors[size] += weight * complement
    polynomial = sum(sectors.values(), R.zero)
    value = s.factor(s.cancel(polynomial.as_expr() / denominator.as_expr()))
    numerator, den = s.fraction(value)
    assert (value == 0) == previous[record['id']]['zero_D3']
    symbols = {e: s.Symbol('X%d%d' % e) for e in bs}
    equations = [sum(row.get('%d%d' % e, 0) * symbols[e] for e in bs)
                 for row in record['rows']]
    # Components proportional to a channel cannot give a regular zero.
    allowed_factors, excluded_factors = [], []
    if numerator != 0:
        for factor, power in s.factor_list(numerator)[1]:
            is_channel = any(not (ratio := s.cancel(factor / form.as_expr())).free_symbols
                             and ratio != 0 for form in forms.values())
            (excluded_factors if is_channel else allowed_factors).append(str(factor))
    result = {
        'id': record['id'], 'n': record['n'],
        'locus_equations_equal_zero': list(map(str, equations)),
        'channel_substitutions': {'X%d%d' % e: str(forms[e].as_expr()) for e in bs},
        'regularity': 'Every original planar channel Xij must be nonzero.',
        'D3': str(value), 'numerator': str(numerator), 'denominator': str(den),
        'identically_zero': value == 0,
        'additional_regular_zero_candidates_OR': allowed_factors,
        'excluded_channel_factors': excluded_factors,
        'graph_counts': dict(counts),
    }
    if record['id'] == 'Z6.6.11':
        result['sectors'] = {str(k): str(s.factor(s.cancel(v.as_expr() / denominator.as_expr())))
                             for k, v in sectors.items()}
    return result


@lru_cache(None)
def rooted(poly, values):
    """Independent exact-rational root-face recursion at orders zero and three."""
    if len(poly) < 3:
        return s.S.One, s.S.Zero
    channels = dict(values)
    x = lambda a, b: channels.get(tuple(sorted((a, b))), s.S.Zero)
    total = [s.S.Zero, s.S.Zero]
    for size in range(3, min(6, len(poly)) + 1):
        for middle in combinations(range(1, len(poly) - 1), size - 2):
            positions = (0,) + middle + (len(poly) - 1,)
            face = tuple(poly[i] for i in positions)
            children = [poly[a:b+1] for a, b in zip(positions, positions[1:])]
            propagators = s.prod(x(c[0], c[-1]) for c in children if len(c) > 2)
            amplitudes = [rooted(c, values) for c in children]
            leading = s.prod(a[0] for a in amplitudes)
            if size == 3:
                total[0] += leading / propagators
                total[1] += sum(a[1] * s.prod(b[0] for j, b in enumerate(amplitudes) if j != i)
                                for i, a in enumerate(amplitudes)) / propagators
            else:
                if size == 4:
                    weight = (x(face[0], face[2]) + x(face[1], face[3])) ** 2
                elif size == 5:
                    weight = -2 * sum(x(face[i], face[(i + 2) % 5]) for i in range(5))
                else:
                    weight = 6
                total[1] += weight * leading / propagators
    return tuple(total)


def low_point_checks():
    x = {e: s.Symbol('X%d%d' % e) for e in basis(5)}
    q5 = sum((x[tuple(sorted((f[0], f[2])))] + x[tuple(sorted((f[1], f[3])))]) ** 2 / s.prod(x[e] for e in cuts)
             for size, cuts, f in diagrams(5) if size == 4)
    d5 = q5 - 2 * sum(x.values())
    split = x[2,4] - x[1,4] - x[2,5]
    target = ((x[1,3] + x[2,5]) ** 2 * (1/x[1,4] + 1/x[3,5])
              + (x[1,4] + x[3,5]) ** 2 * (1/x[1,3] + 1/x[2,5]))
    assert s.cancel((d5-target).subs(x[2,4], x[1,4]+x[2,5])) == 0
    cyclic = [x[e] for e in [(1,3),(2,4),(3,5),(1,4),(2,5)]]
    for i in range(5):
        # H_i: y_i+y_(i-1)=0, y_(i+1)-y_(i-2)-y_(i-1)=0.
        sub = {cyclic[i]: -cyclic[(i-1)%5],
               cyclic[(i+1)%5]: cyclic[(i-2)%5] + cyclic[(i-1)%5]}
        assert s.cancel(d5.subs(sub, simultaneous=True)) == 0
    # At six points the residual weight-three contact has degree zero.
    # One regular exact split point therefore fixes its constant to +6.
    six = dict(zip(basis(6), map(s.Integer, [2,3,5,7,9,4,11,13,17])))
    six_value = rooted(tuple(range(1,7)), tuple(six.items()))[1]
    child = dict(zip(basis(5), [six[1,4],six[1,5],six[3,5],six[3,6],six[4,6]]))
    child_A, child_D3 = rooted(tuple(range(1,6)), tuple(child.items()))
    split_D3 = ((six[1,3]+six[2,6])**2 * child_A
                + (1/six[1,3]+1/six[2,6]) * child_D3)
    assert six_value == split_D3
    assert split_D3 - (six_value-6) == 6
    return str(s.factor(d5))


if __name__ == '__main__':
    print('Five-point beta-product and five hidden-zero planes checked.', low_point_checks(), flush=True)
    results = []
    for record in records:
        if record['n'] not in (6,7):
            continue
        result = restricted(record)
        # The old rational witness is only input data, not the expected answer.
        point = previous[record['id']]['witness']
        values = tuple((e, s.Rational(point['X%d%d' % e])) for e in basis(record['n']))
        independent = rooted(tuple(range(1, record['n'] + 1)), values)[1]
        substitution = {s.Symbol(k): s.Rational(v) for k, v in point.items()}
        assert independent == s.sympify(result['D3']).subs(substitution)
        rooted.cache_clear()
        results.append(result)
        print(result['id'], 'zero' if result['identically_zero'] else
              '%d non-channel numerator factors' % len(result['additional_regular_zero_candidates_OR']), flush=True)
        (ROOT/'weight_three_zero_relations.json').write_text(json.dumps(results, indent=2))
    lines = ['# Weight-three zero conditions for the scalar diagonal disk integral', '',
             'Normalization: Z_n = A_n + zeta(2) alpha\'^2 D2_n + zeta(3) alpha\'^3 D3_n + ... .', '',
             'These are restrictions to the supplied catalogue, not a classification of all possible zeros.',
             'Each row below must be used WITH its original locus equations. All original planar channels must be nonzero.',
             'For nonzero D3, set its numerator to zero. Candidate factors are alternatives (OR), not simultaneous equations.',
             'A candidate still needs to be intersected with the stated regularity domain.',
             'Factors proportional to an original channel have been excluded. These coefficient zeros do not imply a zero of the full string integral.', '',
             'The weight-three rules are w4=(X_ac+X_bd)^2, w5=-2 sum of pentagon diagonals, w6=6.',
             'They are inserted once in otherwise cubic planar trees. Each propagator is 1/Xij.',
             'Checks: exact five-point beta-product slice; five intrinsic five-point zero planes; exact rational root-face recursion for every catalogue entry.', '',
             '## Identically vanishing entries', '']
    lines += [r['id'] for r in results if r['identically_zero']]
    for r in results:
        lines += ['', '## ' + r['id'], '', 'Original locus (each expression equals zero):', '```text']
        lines += r['locus_equations_equal_zero']
        lines += ['```', '', 'Restricted coefficient:', '```text', 'D3 = ' + r['D3'], '```']
        if r['identically_zero']:
            lines += ['No additional condition is needed at weight three.']
        else:
            lines += ['', 'Additional numerator-factor candidates (OR):', '```text']
            lines += r['additional_regular_zero_candidates_OR'] or ['NONE: no regular extra zero on this locus.']
            lines += ['```']
        if 'sectors' in r:
            lines += ['', 'Quartic/quintic/sextic sectors:', '```text', json.dumps(r['sectors'], indent=2), '```']
    (ROOT/'weight_three_zero_relations.md').write_text('\n'.join(lines)+'\n')
    print('COUNTS', Counter((r['n'], r['identically_zero']) for r in results))
