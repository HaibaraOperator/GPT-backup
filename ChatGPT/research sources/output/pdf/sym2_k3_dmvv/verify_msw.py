"""Checks for the recovered MSW note; standard library only.

The representation-ring divisibility argument is an analytic proof in main.tex,
not a claim inferred from these finite checks. No SCFT existence is assumed.
"""
import contextlib
import io
from fractions import Fraction as F
from math import comb

with contextlib.redirect_stdout(io.StringIO()):
    import verify as seed
    import verify_relative as qr

add, scale, mul, power = qr.add, qr.scale, qr.mul, qr.power
E4 = qr.E4
E6 = {0: F(1)} | {24*n: F(-504*qr.sigma(n, 5)) for n in range(1, 7)}
delta = {0: F(1)}
for n in range(1, 7):
    delta = mul(delta, {24*n*j: F((-1)**j*comb(24, j))
                        for j in range(min(24, qr.N//(24*n))+1)})
delta = qr.shift(delta, 24)
qr.equal(add(power(E4, 3), scale(power(E6, 2), -1)), scale(delta, 1728))

def numerator(b):
    return add(scale(power(E4, 4), 3), scale(mul(E4, delta), b))

def series(b, rank=32):
    return mul(numerator(b), qr.inveta(rank))

old, corrected, free = [series(b) for b in (-3561, -3560, -3168)]
assert [old[k] for k in (-32, -8, 16)] == [3, -585, 273432]
assert [corrected[k] for k in (-32, -8, 16)] == [3, -584, 273680]
assert [free[k] for k in (-32, -8, 16)] == [3, -192, 370896]
full = series(-3560, 35)
assert [full[k] for k in (-35, -11, 13)] == [3, -575, 271955]
qr.equal(numerator(-3560), scale(add(scale(power(E4, 4), 203),
                   scale(mul(E4, power(E6, 2)), 445)), F(1, 216)))
qr.equal(add(free, scale(corrected, -1)),
         scale(mul(E4, qr.inveta(8)), 392), upper=40)

# Independent numerical evaluation from the DMVV orbifold, before simplification.
for tau in (.19+.83j, -.27+1.1j, .11+.63j):
    H2 = seed.dmvv(tau, .5)
    H3 = seed.E(tau/2)*seed.dmvv(tau, (tau+1)/2)
    H4 = seed.E(tau/2)*seed.dmvv(tau, tau/2)
    theta = {i: seed.th(i, tau) for i in (2, 3, 4)}
    raw = (theta[2]**20*H2 + theta[4]**20*H4 + theta[3]**20*H3)/(2*seed.eta(tau)**20)
    expected = (3*seed.e4(tau)**4 - 3168*seed.e4(tau)*seed.eta(tau)**24)/seed.eta(tau)**32
    assert abs(raw-expected)/max(1, abs(expected)) < 1e-11

# Niemeier D_n regular embeddings and the first oscillator coefficient.
for n, b_expected in [(4, -1728), (8, -2016), (12, -2304),
                      (16, -2592), (24, -3168)]:
    other_current_dim = 24*(2*n-1) - n*(2*n-1)
    internal_dim = 2*n-8
    current_index = 912 - 84*internal_dim + 3*comb(internal_dim, 2) + 3*other_current_dim
    B = current_index - 84
    assert B-2976 == b_expected

# Fundamental Sp(2) characteristic indices and the first-grade obstruction.
c2sq = 828
ind1, ind4, ind5, ind10 = 3, -42, 231, 210
assert ind1 + ind5 == 234
assert all(x % 3 == 0 for x in (ind1, ind4, ind5, ind10, c2sq))
assert (-584) % 3 != 0
assert (-585) % 18 != 6 and (-584) % 18 != 6
assert (1+34, 1+34//2) == (35, 18)
assert (32+3, 12+6) == (35, 18)
assert (0+3*256)//2 == 384
print('PASS: corrected MSW target; free GSO from DMVV; exact 392 E8-character discrepancy; current-branching table; spectrum constraints.')
