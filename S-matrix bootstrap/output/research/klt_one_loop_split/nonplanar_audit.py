"""Planar split checks and explicitly limited nonplanar obstruction audits."""
from fractions import Fraction as F
from itertools import permutations, product
from pathlib import Path
import json
import mpmath as mp
from check_split import functions, sample, add


class Jet:
    """Exact series a+b*k modulo k**2, where k=lambda**2."""
    def __init__(self,a=0,b=0):
        self.a,self.b=F(a),F(b)
    def __add__(self,other):
        o=other if isinstance(other,Jet) else Jet(other)
        return Jet(self.a+o.a,self.b+o.b)
    __radd__=__add__
    def __neg__(self):
        return Jet(-self.a,-self.b)
    def __sub__(self,o):
        return self+-asjet(o)
    def __rsub__(self,o):
        return asjet(o)+-self
    def __mul__(self,other):
        o=asjet(other)
        return Jet(self.a*o.a,self.a*o.b+self.b*o.a)
    __rmul__=__mul__
    def __truediv__(self,other):
        o=asjet(other)
        return Jet(self.a/o.a,(self.b*o.a-self.a*o.b)/o.a**2)
    def __rtruediv__(self,o):
        return asjet(o)/self
    def __eq__(self,other):
        o=asjet(other)
        return self.a==o.a and self.b==o.b


def asjet(o):
    return o if isinstance(o,Jet) else Jet(o)


def general_split(x,y,qs,qt,kappa):
    d=len(y)
    n=d+1
    X=dict(x)
    X[d,1]=qs
    for i in range(1,d-1):
        X[i,n]=add(x[i,d],qt,kappa)
    X[d-1,n]=qt
    for j in range(2,d+1):
        X[n,j]=add(x[d,j],qt,kappa)
    X[n,n]=add(add(x[d,d],qt,kappa),qt,kappa)
    Y=dict(y)
    Y[n]=add(y[d],qt,kappa)
    return X,Y


def cyclic_equal(seq,target):
    return any(seq==target[k:]+target[:k] for k in range(len(target)))


mp.mp.dps=60
def green(z,t):
    nome=mp.exp(-mp.pi*t)
    return -2*mp.log(abs(mp.jtheta(1,mp.pi*z,nome)))+2*mp.pi*mp.im(z)**2/t


report={'scope':'No complete nonplanar BKNT or annulus amplitudes are computed.',
        'planar':[], 'ribbon_cut_support':[], 'green_obstruction':[]}
for n in (6,7,8):
    finite=0
    jets=0
    for seed in range(3):
        x,y=sample(n-1,seed)
        for k in (F(0),F(1),F(4,9)):
            qs,qt=F(7,3),F(11,5)
            X,Y=general_split(x,y,qs,qt,k)
            _,lo=functions(x,y,k)
            _,up=functions(X,Y,k)
            assert up(tuple(range(1,n+1)))==(qs+qt)*lo(tuple(range(1,n)))
            X,Y=general_split(x,y,-qt,qt,k)
            _,up=functions(X,Y,k)
            assert up(tuple(range(1,n+1)))==0
            finite+=2
        # x and y now denote actual channel values, not cotangent variables.
        q=lambda a:Jet(1/a,-a/3)
        qx,qy={e:q(a) for e,a in x.items()},{e:q(a) for e,a in y.items()}
        k=Jet(0,1)
        s,t=F(17+seed),F(31+seed)
        X,Y=general_split(qx,qy,q(s),q(t),k)
        _,lo=functions(qx,qy,k)
        _,up=functions(X,Y,k)
        lhs=up(tuple(range(1,n+1)))
        lower=lo(tuple(range(1,n)))
        assert lhs.a==(1/s+1/t)*lower.a
        assert lhs.b==(1/s+1/t)*lower.b-(s+t)*lower.a/3
        X,Y=general_split(qx,qy,q(-t),q(t),k)
        _,up=functions(X,Y,k)
        assert up(tuple(range(1,n+1)))==0
        jets+=4
    report['planar'].append({'n':n,'finite_and_zero_checks':finite,'coefficient_checks':jets})
    print('planar',n,finite,jets,flush=True)
    for r in range(1,n//2+1):
        A=tuple(range(1,n-r+1))
        B=tuple(range(n-r+1,n+1))[::-1]
        necklaces=[]
        for tail in permutations(range(2,n+1)):
            w=(1,)+tail
            if tuple(i for i in w if i in A)!=A:
                continue
            if cyclic_equal(tuple(i for i in w if i in B),B):
                necklaces.append(w)
        report['ribbon_cut_support'].append({'n':n,'population':[n-r,r],
                    'distinct_oriented_n_gon_cuts':len(necklaces),
                    'necklaces':necklaces,
                    'maximal_cubic_scalar_residue':1})
        print('cuts',n,r,len(necklaces),flush=True)
    values=[]
    for tail in product((0,1),repeat=n-1):
        boundary=(0,)+tail
        if not any(boundary):
            continue
        a=0
        b=next(i for i in range(n) if boundary[i])
        rest=[i for i in range(n) if i not in (a,b)]
        c,d=rest[0],rest[-1]
        t=mp.mpf('1.3')
        z=[mp.mpf(boundary[i])/2+1j*t*(mp.mpf(i+1)/(n+1))**2 for i in range(n)]
        h=green(z[a]-z[c],t)-green(z[a]-z[d],t)-green(z[b]-z[c],t)+green(z[b]-z[d],t)
        assert abs(h)>mp.mpf('1e-40'),(n,boundary)
        values.append({'boundaries':boundary,'active_labels':[a+1,b+1,c+1,d+1],
                       'H':mp.nstr(h,35),'H2_over_2':mp.nstr(h*h/2,35)})
    report['green_obstruction'].append({'n':n,'assignments_tested':len(values),
            'nonzero_H':len(values),'min_abs_H':mp.nstr(min(abs(mp.mpf(v['H'])) for v in values),16),
            'cases':values,
            'scope':'Fixed-position KN obstruction for a balanced Mandelstam contrast; not the earlier planar locus and not a full amplitude test.'})
    print('green',n,len(values),flush=True)

Path(__file__).with_name('nonplanar_audit.json').write_text(json.dumps(report,indent=2)+'\n')
