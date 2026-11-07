"""Independent exact/rational checks for the splitting transport note."""
from functools import lru_cache
from pathlib import Path
import json
import sympy as s
import mpmath as mp

results = []
def check(name, ok, detail=None):
    assert ok, (name, detail)
    results.append(dict(name=name, passed=bool(ok), detail=detail))

# Fixed generic off-shell interval invariants, independent of parity.
def inv(i, j):
    return s.Integer(0 if j-i == 1 else 2+(7*i+11*j+i*j) % 23)

e = s.symbols('e')
@lru_cache(None)
def shifted(i, j):
    if j-i == 1:
        return s.Integer(1)
    sigma = ((-1)**i+(-1)**j)//2
    return s.cancel(sum(shifted(i,k)*shifted(k,j) for k in range(i+1,j)) /
                    (inv(i,j)+sigma/e))

@lru_cache(None)
def pion(i, j):
    if j-i == 1:
        return s.Integer(1)
    if (j-i) % 2 == 0:
        return sum(pion(i,k)*pion(k,j) for k in range(i+1,j))
    return sum((-1)**(k-i)*(inv(k,j)-inv(i,k))*pion(i,k)*pion(k,j)
               for k in range(i+1,j))/inv(i,j)

# Exact leading Laurent coefficient: numerator/denominator valuations.
def leading(expr):
    num, den = map(lambda x:s.Poly(x,e), s.fraction(s.cancel(expr)))
    vn, vd = min(m[0] for m in num.monoms()), min(m[0] for m in den.monoms())
    return vn-vd, num.nth(vn)/den.nth(vd)

for i in [1,2]:
    for length in range(2,9):
        power, coeff = leading(shifted(i,i+length))
        expected = pion(i,i+length) * ((-1)**i if length%2 == 0 else 1)
        check(f'current start={i}, word_length={length}',
              power == length-1 and s.simplify(coeff-expected)==0,
              dict(power=power, coefficient=str(coeff)))

# Independent all-channel cubic amplitude and projected-current HOSF checks.
def amplitude(poly, X, field):
    @lru_cache(None)
    def current(i,j):
        if j-i==1:
            return s.Integer(1)
        val=X[tuple(sorted((poly[i],poly[j])))]
        if field=='cubic':
            return sum(current(i,k)*current(k,j) for k in range(i+1,j))/val
        if (j-i)%2==0:
            return sum(current(i,k)*current(k,j) for k in range(i+1,j))
        def mass(a,b):
            return s.Integer(0) if b-a==1 else X[tuple(sorted((poly[a],poly[b])))]
        return sum((-1)**(k-i)*(mass(k,j)-mass(i,k))*current(i,k)*current(k,j)
                   for k in range(i+1,j))/val
    last=len(poly)-1
    if field=='cubic':
        return sum(current(0,k)*current(k,last) for k in range(1,last))
    def mass(a,b):
        return s.Integer(0) if b-a==1 else X[tuple(sorted((poly[a],poly[b])))]
    return sum((-1)**k*(mass(k,last)-mass(0,k))*current(0,k)*current(k,last)
               for k in range(1,last))

def subcurrent(poly,X):
    # These subpolygons have alternating consecutive word labels; closure may skip labels.
    if len(poly)==2:
        return s.Integer(1)
    @lru_cache(None)
    def f(i,j):
        if j-i==1:
            return s.Integer(1)
        def mass(a,b):
            return s.Integer(0) if b-a==1 else X[tuple(sorted((poly[a],poly[b])))]
        if (j-i)%2==0:
            return sum(f(i,k)*f(k,j) for k in range(i+1,j))
        return sum((-1)**(k-i)*(mass(k,j)-mass(i,k))*f(i,k)*f(k,j)
                   for k in range(i+1,j))/mass(i,j)
    return f(0,len(poly)-1) * ((-1)**poly[0] if len(poly)%2 else 1)

for n in [4,6,8,10]:
    X={(i,j):s.Integer(0 if j==i+1 or (i,j)==(1,n)
                      else 3+(7*i+13*j+3*i*j)%29)
       for i in range(1,n) for j in range(i+1,n+1)}
    target=amplitude(list(range(1,n+1)),X,'pion')
    for j in range(3,n):
        total=0
        for a in range(1,j-1):
            for k in range(j+1,n+1):
                R=X[(a,j)]+X[(j-1,k)]-X[(a,k)]
                L=list(range(a,j+1)); Rpoly=list(range(j-1,k+1))
                O=list(range(k,n+1))+list(range(1,a+1))
                total+=R*subcurrent(L,X)*subcurrent(Rpoly,X)*subcurrent(O,X)
        check(f'NLSM HOSF n={n}, j={j}',s.simplify(total-target)==0)

# The five-point disk representations from two different coordinate gauges.
mp.mp.dps=40
a=mp.mpf('1')
x13,x14,x24,x25,x35=map(mp.mpf,['2','6','3','6','2'])
c13=x13+x24-x14
c24=x24+x35-x25
gauge_new=a*a*mp.beta(a*x13,a*x25)*mp.beta(a*x24,a*x35)*mp.hyper(
    [a*c13,a*x25,a*x35],[a*(x13+x25),a*(x24+x35)],1)
gauge_standard=a*a*mp.beta(a*x13,a*x24)*mp.beta(a*x14,a*x35)*mp.hyper(
    [a*c24,a*x13,a*x14],[a*(x13+x24),a*(x14+x35)],1)
check('five-point disk two gauges',abs(gauge_new-gauge_standard)<mp.mpf('1e-35'),
      dict(new=str(gauge_new),standard=str(gauge_standard)))

# Six-point test: a=1, (x,y,L1,L2,R1,R2)=(2,2,2,3,2,3),
# c14=c24=c25=-1, c15=7. Multinomial series terminates.
w,u,v=s.symbols('w u v')
integrand=w*(1-w)*u*(1-u)**2*v*(1-v)**2 * (1-(1-w)*(1-v)) * (
    1-w*(1-u)-(1-w)*(1-v)) * (1-w*(1-u))
direct=s.integrate(s.expand(integrand),(w,0,1),(u,0,1),(v,0,1))
def beta_int(a,b):
    return s.factorial(a-1)*s.factorial(b-1)/s.factorial(a+b-1)
total=0
for n14 in range(2):
    for m24,n24 in [(0,0),(1,0),(0,1)]:
        for m25 in range(2):
            M=m24+m25; N=n14+n24
            total+=(-1)**(n14+m24+n24+m25)*beta_int(2+M,2+N)*beta_int(2,3+M)*beta_int(2,3+N)
check('six-point disk finite multinomial integral',direct==total,
      dict(direct=str(direct),expansion=str(total)))

# Formal two-point one-loop surface integrands, with both radial sectors.
a1,a2,b1,b2,h1,h2,lam=s.symbols('a1 a2 b1 b2 h1 h2 lam')
Q11=a1+b1-h1; Q22=a2+b2-h2; Q21=a2+b1
loop=1/(a1*a2)+1/(b1*b2)+(1/a1+1/b1)/h1+(1/a2+1/b2)/h2
cells=Q11/(h1*a1*b1)+Q22/(h2*a2*b2)+Q21*(1/a1+1/b2)/(a2*b1)
check('one-loop two-point cubic HOSF',s.cancel(loop-cells)==0)
qa1,qa2,qb1,qb2,qh1,qh2=s.symbols('qa1 qa2 qb1 qb2 qh1 qh2')
loopq=qa1*qa2+qb1*qb2+qh1*(qa1+qb1)+qh2*(qa2+qb2)+2*lam**2
K1=qh1*(qa1+qb1)-qa1*qb1+lam**2
K2=qh2*(qa2+qb2)-qa2*qb2+lam**2
check('one-loop two-point inverse KLT HOSF',s.expand(loopq-K1-K2-(qa1+qb2)*(qa2+qb1))==0)
mountain={qh1:(qa1*qb1-lam**2)/(qa1+qb1),
          qh2:(qa2*qb2-lam**2)/(qa2+qb2)}
check('one-loop inverse KLT mountain zero',
      s.cancel(loopq.subs(mountain).subs(qa2,-qb1))==0)
check('one-loop missing contact remainder',
      s.cancel((loopq-2*lam**2).subs(mountain).subs(qa2,-qb1))==-2*lam**2)
looppi=2-(a1+h2)/a2-(b2+h1)/b1
cellpi=Q11/b1+Q22/a2-Q21*(a1+b2)/(a2*b1)
check('one-loop two-point pion HOSF',s.cancel(looppi-cellpi)==0)
shifted_loop=loop.subs({a1:a1-1/e,b2:b2+1/e,h1:h1-1/e,h2:h2+1/e})
check('one-loop two-point pion projection',s.simplify(s.limit(shifted_loop/e**2,e,0)-looppi)==0)

Path(__file__).with_name('checks.json').write_text(json.dumps(results,indent=2))
print(json.dumps(dict(passed=len(results),results=results),indent=2))
