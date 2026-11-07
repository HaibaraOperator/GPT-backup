"""Separate the exceptional six-point obstruction and test its D2-zero slice."""
from itertools import combinations, product
from functools import lru_cache
import sympy as s
from audit_145_disks import basis, diagrams
from check_scalar_zero_mechanisms import triangulations, faces

u, v, w = s.symbols('u v w', nonzero=True)
x = dict(zip(basis(6), [w-v, v-w, -v, w-v, u, v, w, -w, w]))

def xx(i, j):
    return x.get(tuple(sorted((i, j))), s.S.Zero)

parts = {key: s.S.Zero for key in ['A', 'D2_quad', 'D2_pent', 'D3',
                                  'D4_quad', 'D4_pent', 'D4_hex', 'D4_double']}
for m, ds, f in diagrams(6):
    den = s.prod(x[d] for d in ds)
    if m == 0:
        parts['A'] += 1/den
    elif m == 4:
        a, b = xx(f[0], f[2]), xx(f[1], f[3])
        parts['D2_quad'] -= (a+b)/den
        parts['D3'] += (a+b)**2/den
        parts['D4_quad'] -= (a+b)*(a*a+a*b/4+b*b)/den
    elif m == 5:
        z = [xx(f[i], f[(i+2)%5]) for i in range(5)]
        parts['D2_pent'] += 3/den
        parts['D3'] -= 2*sum(z)/den
        seed = (s.Rational(5,4)*sum(a*a for a in z)
                + s.Rational(5,4)*sum(z[i]*z[(i+1)%5] for i in range(5))
                + s.Rational(5,2)*sum(z[i]*z[(i+2)%5] for i in range(5)))
        parts['D4_pent'] += seed/den
    elif m == 6:
        parts['D3'] += 6/den
        parts['D4_hex'] += (-s.Rational(35,4)*sum(xx(f[i], f[(i+2)%6]) for i in range(6))
                           -s.Rational(5,2)*sum(xx(f[i], f[i+3]) for i in range(3)))/den

verts = tuple(range(1, 7))
for ds in {t-frozenset(rem) for t in triangulations(verts) for rem in combinations(t,2)}:
    fs = [f for f in faces(verts,ds) if len(f)>3]
    if sorted(map(len,fs)) == [4,4]:
        parts['D4_double'] += (s.Rational(5,2)*s.prod(xx(f[0],f[2])+xx(f[1],f[3]) for f in fs)
                               /s.prod(x[d] for d in ds))
parts = {key:s.factor(s.cancel(value)) for key,value in parts.items()}
for key,value in parts.items():
    print(key, '=', value)
d2 = s.factor(parts['D2_quad']+parts['D2_pent'])
d4 = s.factor(sum(value for key,value in parts.items() if key.startswith('D4_')))
assert parts['A'] == 0 and parts['D3'] == 0
assert s.cancel(d2-12*(v-2*w)/(w*(v-w))) == 0
print('D2 =', d2)
print('D4 =', d4)
print('D4 at v=2w =', s.factor(d4.subs(v,2*w)))

# Independently assemble rooted polygon faces instead of deleting triangulation edges.
@lru_cache(None)
def rooted(poly):
    if len(poly)<3:
        return {0:s.S.One, 2:s.S.Zero, 4:s.S.Zero}
    result = {0:s.S.Zero, 2:s.S.Zero, 4:s.S.Zero}
    for size in range(3, min(6,len(poly))+1):
        for middle in combinations(range(1,len(poly)-1),size-2):
            idx = (0,)+middle+(len(poly)-1,)
            f = tuple(poly[i] for i in idx)
            children = [poly[a:b+1] for a,b in zip(idx,idx[1:])]
            den = s.prod(xx(p[0],p[-1]) for p in children if len(p)>2)
            if size == 3:
                weights = {0:s.S.One}
            elif size == 4:
                a,b = xx(f[0],f[2]),xx(f[1],f[3])
                weights = {2:-(a+b),4:-(a+b)*(a*a+a*b/4+b*b)}
            elif size == 5:
                z = [xx(f[i],f[(i+2)%5]) for i in range(5)]
                weights = {2:s.Integer(3),4:s.Rational(5,4)*(sum(a*a for a in z)
                    +sum(z[i]*z[(i+1)%5] for i in range(5))
                    +2*sum(z[i]*z[(i+2)%5] for i in range(5)))}
            else:
                weights = {4:-s.Rational(35,4)*sum(xx(f[i],f[(i+2)%6]) for i in range(6))
                            -s.Rational(5,2)*sum(xx(f[i],f[i+3]) for i in range(3))}
            factors = [weights]+[rooted(child) for child in children]
            for orders in product(*(tuple(factor) for factor in factors)):
                degree = sum(orders)
                if degree not in result:
                    continue
                coefficient = s.prod(factor[k] for factor,k in zip(factors,orders))
                if orders.count(2)==2:
                    coefficient *= s.Rational(5,2)
                result[degree] += coefficient/den
    return {k:s.factor(s.cancel(value)) for k,value in result.items()}

independent = rooted(tuple(range(1,7)))
assert independent[0] == 0
assert s.cancel(independent[2]-d2) == 0
assert s.cancel(independent[4]-d4) == 0
assert s.factor(d4.subs(v,2*w)) == -s.Rational(15,2)*u
print('Independent root-face recursion agrees through weight four.')

# Exact finite-string-scale check: alphaprime*w=1/4, u=4w, v=2w.
z = s.symbols('z', positive=True)
f = 1-z/2
h = 1+z
primitive_part = z**s.Rational(1,4)*(1-z)**s.Rational(-1,4)*(4+z/2)
measure = z**s.Rational(-3,4)*(1-z)**s.Rational(-5,4)
assert s.simplify(s.diff(primitive_part,z)/measure-f*h-z/8)==0
# The primitive_part has zero endpoint constant terms; the remainder is -B(5/4,-1/4)/8.
beta = lambda a,b:s.gamma(a)*s.gamma(b)/s.gamma(a+b)
q = s.Rational(1,4)
exact = -beta(-q,-q)*beta(-2*q,q)*beta(1+q,-q)/8
assert abs(complex(s.N(exact+s.pi**2,40))) < 1e-35
print('Exact I6 at dimensionless (u,v,w)=(1,1/2,1/4): -pi^2; numeric =',s.N(exact,20))

# Test known exact-zero certificates under every dihedral relabeling.
slice_x = {d:value.subs(v,2*w) for d,value in x.items()}
for reverse in [False, True]:
    seq = verts[::-1] if reverse else verts
    for shift in range(6):
        order = seq[shift:]+seq[:shift]
        def y(i,j):
            return slice_x.get(tuple(sorted((order[i],order[j]))), s.S.Zero)
        conditions = [y(1,5)+y(2,4), y(1,4)+y(2,5), y(1,3)+y(3,5),
                      y(0,3)+y(1,5), y(0,3)-y(0,4)-y(3,5), y(0,2)-y(0,3)+y(1,3)]
        if all(s.expand(z)==0 for z in conditions):
            print('Known total-derivative certificate, order =', order)
        for root in range(2,5):
            gammas = [y(i,j)+y(i+1,j+1)-y(i,j+1)-y(i+1,j)
                      for i in range(root-1) for j in range(root,5)]
            if all(s.expand(z)==0 for z in gammas):
                print('Rectangular zero, order/root =', order, root+1)
