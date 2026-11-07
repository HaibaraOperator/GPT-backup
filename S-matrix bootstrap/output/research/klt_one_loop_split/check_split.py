"""Homology-resolved BKNT recursion and finite-lambda surface split tests."""

from fractions import Fraction as F
from functools import lru_cache
import random
import json
from pathlib import Path


def functions(qx, qy, kappa=F(1)):
    @lru_cache(None)
    def tree(poly):
        n = len(poly)
        if n == 3:
            return F(1)
        if n < 3:
            raise ValueError(poly)

        def q(i, j):
            return qy[i] if j == 'p' else qx[i, j]

        out = q(poly[0], poly[-2]) * tree(poly[:-1])
        out += q(poly[1], poly[-1]) * tree(poly[1:])
        for j in range(2, n-2):
            out += (q(poly[0], poly[j])*q(poly[j], poly[-1])+kappa) * tree(poly[:j+1])*tree(poly[j:])
        return out

    @lru_cache(None)
    def loop(poly):
        n = len(poly)
        a, b = poly[0], poly[-1]
        if n == 1:
            return qy[a]
        if n == 2:
            return qx[a, a]*qy[a] + qx[b, b]*qy[b] + qy[a]*qy[b] + kappa
        # Reversed arcs enclose the puncture; the tree arcs do not.
        out = (qx[a,a]*qx[a,b]+kappa)*qy[a]*tree(poly)
        out += (qx[a,b]*qx[b,b]+kappa)*tree(poly)*qy[b]
        out += qx[b,poly[1]]*loop(poly[1:])
        out += qx[poly[-2],a]*loop(poly[:-1])
        if n >= 4:
            out += (qx[poly[1],a]*qx[poly[1],b]+kappa)*loop(poly[:2])*tree(poly[1:])
            out += (qx[a,poly[-2]]*qx[b,poly[-2]]+kappa)*tree(poly[:-1])*loop(poly[-2:])
        for j in range(2,n-2):
            h = poly[j]
            out += (qx[a,h]*qx[b,h]+kappa)*tree(poly[:j+1])*loop(poly[j:])
            out += (qx[h,a]*qx[h,b]+kappa)*loop(poly[:j+1])*tree(poly[j:])
        out += (qy[a]*qy[b]+kappa)*tree(poly+('p',))
        return out
    return tree, loop


def add(a,b,kappa):
    return (a*b-kappa)/(a+b)


def sample(n,seed):
    rng = random.Random(seed)
    x = {(i,j):F(rng.randrange(2,31),rng.randrange(2,19))
         for i in range(1,n+1) for j in range(1,n+1)}
    # No boundary-edge propagators belong to the surface integrand.
    for i in range(1,n+1):
        del x[i,i%n+1]
    y = {i:F(rng.randrange(2,31),rng.randrange(2,19)) for i in range(1,n+1)}
    return x,y


def split(x,y,qs,qt,kappa):
    X = dict(x)
    X[5,1] = qs
    for i in range(1,4):
        X[i,6] = add(x[i,5],qt,kappa)
    X[4,6] = qt
    for j in range(2,6):
        X[6,j] = add(x[5,j],qt,kappa)
    X[6,6] = add(add(x[5,5],qt,kappa),qt,kappa)
    Y = dict(y)
    Y[6] = add(y[5],qt,kappa)
    return X,Y


if __name__ == '__main__':
    checks = []
    for n in range(2,8):
        for seed in range(3):
            x,y = sample(n,seed)
            tree,loop = functions(x,y)
            poly = tuple(range(1,n+1))
            for r in range(n):
                rotated = poly[r:]+poly[:r]
                assert loop(poly) == loop(rotated)
                checks.append(f'cyclicity n={n} r={r} seed={seed}')
                h = poly[r]
                y0,y1 = dict(y),dict(y)
                y0[h],y1[h] = F(0),F(1)
                _,loop0 = functions(x,y0)
                _,loop1 = functions(x,y1)
                assert loop1(poly)-loop0(poly) == tree(rotated+(h,'p'))
                checks.append(f'radial residue n={n} r={r} seed={seed}')
    contacts = {}
    for n in range(2,9):
        x,y = sample(n,0)
        _,loop = functions({key:F(0) for key in x},{key:F(0) for key in y})
        contacts[n] = int(loop(tuple(range(1,n+1))))
    assert contacts == {2:1,3:0,4:3,5:0,6:10,7:0,8:35}
    for kappa in (F(0),F(1),F(4,9)):
        for seed in range(3):
            x,y = sample(5,seed)
            qs,qt=F(7,3),F(11,5)
            X,Y = split(x,y,qs,qt,kappa)
            _, lower = functions(x,y,kappa)
            _, parent = functions(X,Y,kappa)
            lhs = parent(tuple(range(1,7)))
            rhs = (qs+qt)*lower(tuple(range(1,6)))
            assert lhs == rhs
            checks.append(f'split kappa={kappa} seed={seed}')
            X,Y = split(x,y,-qt,qt,kappa)
            _, parent = functions(X,Y,kappa)
            assert parent(tuple(range(1,7))) == 0
            checks.append(f'boundary zero kappa={kappa} seed={seed}')
    report = {'exact_rational_checks':len(checks),'checks':checks,
              'pure_contact_coefficients_at_kappa_1':contacts}
    Path(__file__).with_name('checks.json').write_text(json.dumps(report,indent=2)+'\n')
    print('PASS',len(checks),'exact checks and seven contact coefficients')
