"""Determine disk weight-four local seeds and audit six-point survivors."""
from pathlib import Path
import json
from itertools import combinations
from functools import lru_cache
import sympy as s
from audit_145_disks import basis, diagrams
from check_scalar_zero_mechanisms import triangulations, faces

R=Path(__file__).parent
l1,l2,l3,u,v=s.symbols('l1 l2 l3 u v')

def getx(n):
    return {d:s.Symbol('X%d%d'%d) for d in basis(n)}

def coeff(n,x,order,seed5=None,seed6=None):
    ans=0
    xx=lambda i,j:x.get(tuple(sorted((i,j))),s.S.Zero)
    for m,ds,f in diagrams(n):
        den=s.prod(x[d] for d in ds)
        if order==0:
            if m==0: ans+=s.S.One/den
            continue
        if m==4:
            a,b=xx(f[0],f[2]),xx(f[1],f[3])
            w=-(a+b) if order==2 else -(a+b)*(a*a+a*b/4+b*b)
        elif m==5:
            if order==2: w=3
            else:
                xs=[xx(f[i],f[(i+2)%5]) for i in range(5)]
                w=seed5(xs)
        elif m==6:
            if order==2: continue
            short=sum(xx(f[i],f[(i+2)%6]) for i in range(6))
            long=sum(xx(f[i],f[i+3]) for i in range(3))
            w=seed6(short,long)
        else: continue
        ans+=s.sympify(w)/den
    if order==4:
        verts=tuple(range(1,n+1))
        for ds in {t-set(rem) for t in triangulations(verts) for rem in combinations(t,2)}:
            fs=[f for f in faces(verts,ds) if len(f)>3]
            if sorted(map(len,fs))==[4,4]:
                ans+=s.Rational(5,2)*s.prod(xx(f[0],f[2])+xx(f[1],f[3]) for f in fs)/s.prod(x[d] for d in ds)
    return ans

def k4(a,b):
    return -(a+b)*(a*a+a*b/4+b*b)

def seed5(xs):
    return l1*sum(z*z for z in xs)+l2*sum(xs[i]*xs[(i+1)%5] for i in range(5))+l3*sum(xs[i]*xs[(i+2)%5] for i in range(5))

x=getx(5)
a,b,c,d,e=[x[z] for z in [(1,3),(2,4),(3,5),(1,4),(2,5)]]
f5=coeff(5,x,4,seed5)
target=k4(a,e)*(1/d+1/c)+(1/a+1/e)*k4(d,c)+s.Rational(5,2)*(a+e)*(d+c)
diff=s.cancel((f5-target).subs(b,d+e))
sol5=s.solve(s.Poly(diff,a,c,d,e).coeffs(),[l1,l2,l3])
assert sol5
print('FIVE SEED',sol5,flush=True)
seed=lambda xs:seed5(xs).subs(sol5)
x6=getx(6)
f6=coeff(6,x6,4,seed,lambda a,b:u*a+v*b)
sub={x6[2,5]:x6[2,4]+x6[1,5]-x6[1,4],x6[2,6]:x6[2,4]-x6[1,4]}
child={key:val for key,val in zip([(1,3),(2,4),(3,5),(1,4),(2,5)],
                                [x6[1,4],x6[3,5],x6[4,6],x6[1,5],x6[3,6]])}
a,b=x6[1,3],x6[2,6]
target=k4(a,b)*coeff(5,child,0)+(1/a+1/b)*coeff(5,child,4,seed)-s.Rational(5,2)*(a+b)*coeff(5,child,2)
diff=s.factor(s.cancel((f6-target).subs(sub,simultaneous=True)))
sol6=s.solve(s.Poly(s.fraction(diff)[0],*sorted(diff.free_symbols-{u,v},key=str)).coeffs(),[u,v])
assert sol6
print('SIX SEED',sol6,'SLICE CHECK',s.cancel(diff.subs(sol6)),flush=True)
f6=f6.subs(sol6)
out={'seed5':{str(k):str(w) for k,w in sol5.items()},'seed6':{str(k):str(w) for k,w in sol6.items()},'restrictions':{}}
for r in json.loads((R/'catalogue_145_audit.json').read_text()):
    if r['n']!=6 or r['first_obstruction'] is not None: continue
    sub={s.Symbol(k):s.sympify(w) for k,w in r['substitutions'].items()}
    value=s.factor(s.cancel(f6.subs(sub,simultaneous=True)))
    out['restrictions'][r['id']]=str(value)
    print(r['id'],'D4=',value,flush=True)
(R/'weight_four_audit.json').write_text(json.dumps(out,indent=2))
