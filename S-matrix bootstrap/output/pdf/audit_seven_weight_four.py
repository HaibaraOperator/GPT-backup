"""Derive the weight-four heptagon contact and test the eight seven-point survivors."""
import json
from functools import lru_cache
from itertools import combinations
from pathlib import Path
import sympy as s
from sympy.polys.rings import ring
from sympy.polys.domains import QQ
from check_scalar_zero_mechanisms import triangulations,faces
from audit_145_disks import basis

ROOT=Path(__file__).parent

@lru_cache(None)
def dissections(n):
    vs=tuple(range(1,n+1))
    ds={frozenset(c) for t in triangulations(vs) for count in range(n-2)
        for c in combinations(t,count)}
    out=[]
    for d in ds:
        fs=[tuple(f) for f in faces(vs,d) if len(f)>3]
        sizes=sorted(map(len,fs))
        if sizes in ([4],[5],[6],[7],[4,4],[4,5]):
            out.append((d,fs))
    return out

def seed2(f,x):
    return -(x(f[0],f[2])+x(f[1],f[3])) if len(f)==4 else 3

def seed4(f,x,h):
    m=len(f)
    if m==4:
        a,b=x(f[0],f[2]),x(f[1],f[3])
        return -(a+b)*(a*a+a*b/s.Integer(4)+b*b)
    if m==5:
        z=[x(f[i],f[(i+2)%5]) for i in range(5)]
        return s.Rational(5,4)*(sum(v*v for v in z)+sum(z[i]*z[(i+1)%5] for i in range(5))
                               +2*sum(z[i]*z[(i+2)%5] for i in range(5)))
    if m==6:
        return -s.Rational(35,4)*sum(x(f[i],f[(i+2)%6]) for i in range(6))\
               -s.Rational(5,2)*sum(x(f[i],f[i+3]) for i in range(3))
    return h

def value(ch,h=0):
    x=lambda i,j:ch.get(tuple(sorted((i,j))),s.S.Zero)
    total=s.S.Zero
    for ds,fs in dissections(7):
        weight=seed4(fs[0],x,h) if len(fs)==1 else s.Rational(5,2)*s.prod(seed2(f,x) for f in fs)
        total+=s.sympify(weight)/s.prod(ch[d] for d in ds)
    return s.factor(total)

def product_slice(aa,bb):
    ch={}
    for i in range(4):ch[1,i+3]=s.Integer(aa[i])
    for i,j in basis(7):
        if i>1:ch[i,j]=sum(map(s.Integer,bb[i-2:j-3]))
    A=[1/s.Integer(a)+1/s.Integer(b) for a,b in zip(aa,bb)]
    K2=[-s.Integer(a+b) for a,b in zip(aa,bb)]
    K4=[-(s.Integer(a)+b)*(a*a+s.Rational(a*b,4)+b*b) for a,b in zip(aa,bb)]
    target=sum(K4[i]*s.prod(A[j] for j in range(4) if j!=i) for i in range(4))
    target+=s.Rational(5,2)*sum(K2[i]*K2[j]*s.prod(A[k] for k in range(4) if k not in (i,j))
                              for i,j in combinations(range(4),2))
    return s.factor(target-value(ch))

seeds=[product_slice(a,b) for a,b in [([1,2,3,4],[2,3,4,5]),([3,1,4,2],[7,2,5,3]),([2,2,2,2],[3,3,3,3])]]
print('Heptagon contact checks:',seeds,flush=True)
assert len(set(seeds))==1
h=seeds[0]
out={'heptagon_seed':str(h),'restrictions':{}}
records=json.loads((ROOT/'catalogue_145_audit.json').read_text())
for rec in records:
    if rec['n']!=7 or rec['first_obstruction'] is not None:continue
    names=rec['free'];R,*gens=ring(','.join(names),QQ)
    ch={tuple(map(int,k[1:])):R.from_expr(s.sympify(v)) for k,v in rec['substitutions'].items()}
    x=lambda i,j:ch.get(tuple(sorted((i,j))),R.zero)
    # The seed formulas use rational coefficients converted to the sparse ring.
    def w2(f):return -(x(f[0],f[2])+x(f[1],f[3])) if len(f)==4 else R(3)
    def w4(f):
        m=len(f)
        if m==4:
            a,b=x(f[0],f[2]),x(f[1],f[3]);return -(a+b)*(a*a+QQ(1,4)*a*b+b*b)
        if m==5:
            z=[x(f[i],f[(i+2)%5]) for i in range(5)]
            return QQ(5,4)*(sum((v*v for v in z),R.zero)+sum((z[i]*z[(i+1)%5] for i in range(5)),R.zero)
                            +2*sum((z[i]*z[(i+2)%5] for i in range(5)),R.zero))
        if m==6:return -QQ(35,4)*sum((x(f[i],f[(i+2)%6]) for i in range(6)),R.zero)-QQ(5,2)*sum((x(f[i],f[i+3]) for i in range(3)),R.zero)
        return R.from_expr(h)
    num=R.zero;den=R.one
    for z in ch.values():den*=z
    for ds,fs in dissections(7):
        comp=R.one
        for edge,z in ch.items():
            if edge not in ds:comp*=z
        weight=w4(fs[0]) if len(fs)==1 else QQ(5,2)*w2(fs[0])*w2(fs[1])
        num+=weight*comp
    print(rec['id'],'D4 zero?',not num,flush=True)
    out['restrictions'][rec['id']]={'zero':not num}
    if num:
        out['restrictions'][rec['id']]['expression']=str(s.factor(num.as_expr()/den.as_expr()))
(ROOT/'seven_weight_four_audit.json').write_text(json.dumps(out,indent=2))
