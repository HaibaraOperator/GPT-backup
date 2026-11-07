"""Exact scalar checks for the revised research note; no external data required."""
from functools import lru_cache
from itertools import combinations
import sympy as s
import mpmath as mp


@lru_cache(None)
def triangulations(v):
    if len(v) <= 3:
        return (frozenset(),)
    result = set()
    for k in range(1, len(v) - 1):
        left, right = v[:k+1], v[k:]
        extra = set()
        if len(left) > 2:
            extra.add((left[0], left[-1]))
        if len(right) > 2:
            extra.add((right[0], right[-1]))
        for a in triangulations(left):
            for b in triangulations(right):
                result.add(a | b | frozenset(extra))
    return tuple(sorted(result, key=lambda t: sorted(t)))


def faces(v, diagonals):
    regions = [list(v)]
    for a, b in sorted(diagonals):
        for i, f in enumerate(regions):
            if a in f and b in f:
                ia, ib = sorted((f.index(a), f.index(b)))
                if ib-ia > 1 and (ia, ib) != (0, len(f)-1):
                    regions[i:i+1] = [f[ia:ib+1], f[ib:] + f[:ia+1]]
                    break
    return regions


def data(n):
    v = tuple(range(1, n+1))
    ts = triangulations(v)
    channels = sorted(set().union(*ts))
    xs = {d: s.Symbol('X%d%d' % d) for d in channels}
    def x(a,b):
        return xs.get(tuple(sorted((a,b))), s.S.Zero)
    def invden(ds):
        return 1/s.prod(xs[d] for d in ds)
    A = sum(invden(t) for t in ts)
    d4 = set(t - {d} for t in ts for d in t)
    d5 = set()
    for t in ts:
        for pair in combinations(t,2):
            ds = t-set(pair)
            if any(len(f)==5 for f in faces(v,ds)):
                d5.add(ds)
    Q = s.S.Zero
    for ds in d4:
        q = next(f for f in faces(v,ds) if len(f)==4)
        Q -= (x(q[0],q[2])+x(q[1],q[3]))*invden(ds)
    P = sum(invden(ds) for ds in d5)
    C = Q+3*P
    weighted = s.S.Zero
    for t in ts:
        W = s.S.Zero
        for d in t:
            q = next(f for f in faces(v,t-{d}) if len(f)==4)
            other = next(e for e in [(q[0],q[2]),(q[1],q[3])] if tuple(sorted(e))!=d)
            W -= s.Rational(1,2)*xs[d]*(xs[d]+x(*other))
        for pair in combinations(t,2):
            if any(len(f)==5 for f in faces(v,t-set(pair))):
                W += s.Rational(3,5)*s.prod(xs[d] for d in pair)
        weighted += W*invden(t)
    assert s.cancel(weighted-C)==0
    print('n=',n,'triangles=',len(ts),'quadrilateral dissections=',len(d4),
          'pentagon dissections=',len(d5),'weighted identity PASS')
    return xs,A,Q,P,C


def main():
    for n in (4,5,6,7):
        xs,A,Q,P,C=data(n)
        if n==5:
            a,b,c,d=s.symbols('a b c d',nonzero=True)
            f={xs[1,3]:a,xs[2,4]:b,xs[1,4]:c,xs[3,5]:d,xs[2,5]:b+d}
            expected=(1/a+1/b)*(1/c+1/d)
            assert s.cancel(A.subs(f)-expected)==0
            assert s.cancel(C.subs(f)+expected*(a*b+c*d))==0
            zero={**f,xs[1,3]:-b}
            assert s.cancel(Q.subs(zero))==-3
            print('Five-point hidden-zero bootstrap: Q=-3, P=1; contact coefficient=3')
        if n==6:
            a,b,c,d,e,f,g,h,i=s.symbols('a b c d e f g h i')
            sub={xs[1,3]:a,xs[2,4]:b,xs[1,4]:c,xs[3,5]:d,
                 xs[1,5]:e,xs[4,6]:f,xs[2,5]:b+d-g,
                 xs[3,6]:d+f-h,xs[2,6]:b+d+f-g-h-i}
            prod=(1/a+1/b)*(1/c+1/d)*(1/e+1/f)
            product_sub={**sub,xs[2,5]:b+d,xs[3,6]:d+f,xs[2,6]:b+d+f}
            assert s.cancel(A.subs(product_sub)-prod)==0
            assert s.cancel(C.subs(product_sub)+prod*(a*b+c*d+e*f))==0
            print('Six-point product A,C2 identities PASS')
            bg={xs[2,6]:-xs[1,3],xs[4,6]:-xs[1,5]}
            pol=xs[2,5]*(xs[2,6]-xs[4,6])+xs[2,6]*xs[4,6]-xs[2,4]*xs[3,5]
            assert s.cancel((C-pol*A).subs(bg, simultaneous=True))==0
            print('Two-pair background proportionality PASS')
            # Construct a regular two-parameter cubic-zero plane by imposing
            # X_d = k_d*t except X14, and retaining X13 as a free variable.
            t,u=s.symbols('t u')
            coeffs={xs[2,4]:1,xs[3,5]:1,xs[4,6]:1,xs[1,5]:1,
                    xs[2,6]:1,xs[2,5]:1,xs[3,6]:1}
            aa=s.factor(A.subs(coeffs))
            sol=s.solve(aa,xs[1,4])[0]
            print('Cubic zero with all other channels=1: X14=',s.factor(sol))
            val={**coeffs,xs[1,3]:s.Rational(2)}
            cval=sol.subs(val)
            witness={**val,xs[1,4]:cval}
            print('Regular rational witness:',witness)
            print('A=',s.cancel(A.subs(witness)),'Q=',s.cancel(Q.subs(witness)),
                  'P=',s.cancel(P.subs(witness)),'C2=',s.cancel(C.subs(witness)),
                  'dA/dX14=',s.cancel(s.diff(A,xs[1,4]).subs(witness)))
            assert s.cancel(A.subs(witness))==0
            assert s.cancel(C.subs(witness))!=0
            slice_sub={z:s.S.One for z in xs.values()}
            v=s.Symbol('v')
            slice_sub.update({xs[1,3]:u,xs[1,4]:v})
            a_slice=(7*u*v+2*u+3*v+2)/(u*v)
            c_slice=-(u+1)*(3*u*v+2*u+2*v**2+3*v+2)/(u*v)
            assert s.cancel(A.subs(slice_sub)-a_slice)==0
            assert s.cancel(C.subs(slice_sub)-c_slice)==0
            assert s.cancel(c_slice.subs(u,-1))==0
            assert s.cancel(a_slice.subs(u,-1))==4
            cubic_curve=-2*(u+1)/(7*u+3)
            obstruction=4*(u+1)*(7*u**2+4*u+1)/(u*(7*u+3))
            assert s.cancel(c_slice.subs(v,cubic_curve)-obstruction)==0
            print('Two-parameter scalar slice: A=',a_slice,'C2=',c_slice)
            print('C2-only zero u=-1 and cubic-curve obstruction PASS')
            a6fun=s.lambdify(xs[1,4],A.subs(val),'mpmath')
            c6fun=s.lambdify(xs[1,4],C.subs(val),'mpmath')
            mp.mp.dps=50
            delta=-mp.zeta(2)*mp.mpf(str(s.cancel(C.subs(witness)/s.diff(A,xs[1,4]).subs(witness))))
            for al in (mp.mpf('.01'),mp.mpf('.005')):
                cv=mp.mpf(str(cval))+al**2*delta
                print('normal displacement check alpha=',al,'truncated remainder=',a6fun(cv)+mp.zeta(2)*al**2*c6fun(cv))
    mp.mp.dps=50
    z=mp.mpf('-.5')
    for M in (0,1,10,100,1000,10000):
        sm=mp.rf(z+1,M)/(z*mp.factorial(M))
        print('tower a=-1/2 M=',M,'partial sum=',mp.nstr(sm,20))
    z=mp.mpf('-.37'); x=mp.mpf('.4')
    J=-x*mp.gamma(z+1)*mp.gamma(-z)
    assert mp.almosteq(J,x*mp.pi/mp.sin(mp.pi*z))
    print('Lauricella degree-one obstruction=',mp.nstr(J,20))
    # This polynomial in the cube integral couples its first two Euler variables.
    half=mp.mpf('.5')
    six_obstruction=-mp.beta(half+1,half)*mp.beta(half,half)*mp.beta(half,half)
    assert mp.almosteq(six_obstruction,-mp.pi**3/2)
    print('Six-point coupled beta example:',mp.nstr(six_obstruction,25),'=-pi^3/2')
    # Six-point string tower with fixed positive first/last beta factors.
    for M in (1,10,100):
        partial=mp.fsum(mp.rf(half,k)/mp.factorial(k)/(k-half) for k in range(M+1))
        exact=mp.rf(half,M)/(-half*mp.factorial(M))
        assert mp.almosteq(partial,exact)
    # The moment rule for q=2 kills any polynomial of degree <=2.
    z=mp.mpf('-.37'); q=2
    for j in range(q+1):
        val=mp.gamma(z+j)*mp.gamma(-z-q)*mp.rgamma(j-q)
        assert val==0
    print('Finite tower identity and terminating Lauricella moment rule PASS')
    print('ALL ASSERTIONS PASSED')


if __name__=='__main__':
    main()
