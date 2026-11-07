from functools import lru_cache
from fractions import Fraction as Q
from collections import defaultdict
import json
from pathlib import Path
import sympy as s


@lru_cache(None)
def triangulations(vertices):
    if len(vertices) <= 3:
        return (frozenset(),)
    out = []
    for k in range(1, len(vertices)-1):
        left, right = vertices[:k+1], vertices[k:]
        edges = set()
        if len(left) > 2:
            edges.add(tuple(sorted((left[0], left[-1]))))
        if len(right) > 2:
            edges.add(tuple(sorted((right[0], right[-1]))))
        for a in triangulations(left):
            for b in triangulations(right):
                out.append(frozenset(edges | a | b))
    return tuple(out)


def channels(n):
    return [(i,j) for i in range(1,n) for j in range(i+2,n+1) if (i,j)!=(1,n)]


def var(n, syms, i,j):
    i, j = (i-1)%n+1, (j-1)%n+1
    e = tuple(sorted((i,j)))
    return syms.get(e, s.S.Zero)


def rectangle(n,j):
    syms = {e:s.Symbol('X%d%d'%e) for e in channels(n)}
    X = lambda a,b: var(n,syms,a,b)
    cs = [X(u,v)+X(u+1,v+1)-X(u,v+1)-X(u+1,v)
          for u in range(1,j-1) for v in range(j,n)]
    mat,_ = s.linear_eq_to_matrix(cs,list(syms.values()))
    rref,piv = mat.rref()
    xs = list(syms.values())
    subs = {xs[p]:-sum(rref[r,c]*xs[c] for c in range(len(xs)) if c not in piv)
            for r,p in enumerate(piv)}
    return syms,subs


def groups(n,j):
    ds=defaultdict(list)
    for t in triangulations(tuple(range(1,n+1))):
        fixed=frozenset(e for e in t if not (e[0]<=j-1<e[1]))
        ds[fixed].append(t)
    return ds


def amp(vertices,values):
    return sum((s.prod(Q(1,1)/values[e] for e in t) for t in triangulations(tuple(vertices))),Q(0))


def hosf(n,j,values):
    total=Q(0)
    for a in range(1,j-1):
        for k in range(j+1,n+1):
            x,y=values[a,j],values[j-1,k]
            z=values.get((a,k),Q(0))
            jl=amp(range(a,j+1),values)/x
            jr=amp(range(j-1,k+1),values)/y
            jo=Q(1) if (a,k)==(1,n) else amp(list(range(k,n+1))+list(range(1,a+1)),values)/z
            total+=(x+y-z)*jl*jr*jo
    return total


def main():
    report={'scope':'Exact rational samples; symbolic six-point subset checks; not a substitute for the all-n proof.'}
    rows=[]
    for n in range(4,9):
        for j in range(3,n):
            syms,subs=rectangle(n,j)
            ds=groups(n,j)
            valid=0
            seed=1
            while valid<3:
                free={x:s.Integer((i+3)*(seed+2)+i*i+7) for i,x in enumerate(syms.values()) if x not in subs}
                values={e:Q(v.subs(subs).subs(free)) for e,v in syms.items()}
                seed+=1
                if any(v==0 for v in values.values()):
                    continue
                for group in ds.values():
                    assert sum(Q(1)/s.prod(values[e] for e in t) for t in group)==0
                assert hosf(n,j,values)==0
                valid+=1
            for seed in range(1,4):
                values={e:Q((i+2)*(seed+4)+i*i) for i,e in enumerate(syms)}
                assert hosf(n,j,values)==amp(range(1,n+1),values)
            row={'n':n,'j':j,'diagrams':len(triangulations(tuple(range(1,n+1)))),
                 'D_subsets':len(ds),'subset_sizes':sorted(map(len,ds.values())),
                 'zero_samples':3,'generic_HOSF_samples':3}
            if n==6:
                row['symbolic']=[]
                for fixed,ts in ds.items():
                    expr=sum(s.prod(1/syms[e] for e in t) for t in ts)
                    assert s.cancel(expr.subs(subs))==0
                    row['symbolic'].append({'fixed':sorted(fixed),'terms':[sorted(t) for t in ts]})
            rows.append(row)
    report['rows']=rows
    a,b,c,d=s.symbols('a b c d',nonzero=True)
    x,y=s.symbols('x y',nonzero=True)
    direct=1/(a*c)+1/(x*a)+1/(y*c)+1/(b*d)+1/(x*b)+1/(y*d)
    split=(a+b-x)/(a*b*x)+(c+d-y)/(c*d*y)+(1/c+1/b)*(1/a+1/d)
    assert s.cancel(direct-split)==0
    assert s.cancel(direct.subs({x:a+b,y:c+d}).subs(c,-b))==0
    report['two_point_disk']='symbolic identity and mountain zero passed'
    lattice_checks=0
    for r in range(1,6):
        for t in range(1,6):
            aa={i:Q(2*i+3) for i in range(1,r+1)}
            bb={j:Q(3*j+7) for j in range(1,t+1)}
            cc={(i,j):Q(i*i+2*j*j+11) for i in range(1,r+1) for j in range(1,t+1)}
            cc[r,t]=Q(0)
            ff={0:Q(1)}; gg={0:Q(1)}
            for i in aa: ff[i]=ff[i-1]/aa[i]
            for j in bb: gg[j]=gg[j-1]/bb[j]
            currents={(i,0):f for i,f in ff.items()}
            currents.update({(0,j):g for j,g in gg.items()})
            for i in range(1,r+1):
                for j in range(1,t+1):
                    value=currents[i-1,j]+currents[i,j-1]
                    currents[i,j]=value if (i,j)==(r,t) else value/cc[i,j]
            response={(r,t):Q(1)}
            for i in range(r,0,-1):
                for j in range(t,0,-1):
                    if (i,j)!=(r,t):
                        response[i,j]=(response.get((i+1,j),0)+response.get((i,j+1),0))/cc[i,j]
            rhs=sum((aa[i]+bb[j]-cc[i,j])*ff[i]*gg[j]*response[i,j]
                    for i in range(1,r+1) for j in range(1,t+1))
            assert rhs==currents[r,t]
            lattice_checks+=1
    report['lattice_source_checks']=lattice_checks
    eps,A3,B3,A6,B6,S,T,U,V=s.symbols('eps A3 B3 A6 B6 S T U V',nonzero=True)
    x13=eps**2*U; x24=eps*B3; x35=S; x46=T
    x14=eps*(A3+B3)+eps**2*U; x36=eps*(A6+B6)+eps**2*U
    x15=S; x25=S+eps*V; x26=eps*A6
    c13=x13+x24-x14; c14=x14+x25-x15-x24; c15=x15+x26-x25
    mixed=1-(x24+x35)/x25-(x35+x46)/x36
    pion=-(c13+c14+c15)*mixed-c13/x14*(-x46-x15)+(c13+c14)/x25*(-x24-x35)
    expected=(A3/(A3+B3)-A6/(A6+B6))*(-S-T)
    assert s.cancel(s.limit(pion,eps,0)-expected)==0
    report['double_soft']='symbolic leading limit passed'
    Path(__file__).with_suffix('.json').write_text(json.dumps(report,indent=2))
    print(json.dumps({'rows':len(rows),'D_checks':sum(3*r['D_subsets'] for r in rows),
                      'generic_checks':3*len(rows),'symbolic_n6':sum(len(r.get('symbolic',[])) for r in rows),
                      'lattice_checks':lattice_checks,'double_soft':'passed'},indent=2))


if __name__=='__main__':
    main()
