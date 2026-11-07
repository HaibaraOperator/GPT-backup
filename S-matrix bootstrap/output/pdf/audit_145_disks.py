"""Exact rational restriction of all 145 supplied loci through disk weight three.

Uses denominator-cleared sparse polynomials, not numerical zero tests.
Nonzero conclusions include rational witnesses as reproducible certificates.
"""
import json
from functools import lru_cache
from itertools import combinations
from pathlib import Path
from collections import Counter
import sympy as s
from sympy.polys.rings import ring
from sympy.polys.domains import QQ
from check_scalar_zero_mechanisms import triangulations, faces

ROOT = Path(__file__).parent

@lru_cache(None)
def diagrams(n):
    verts = tuple(range(1,n+1))
    ts = triangulations(verts)
    terms = [(0,t,None) for t in ts]
    for m in (4,5,6):
        ds = {t-frozenset(rem) for t in ts for rem in combinations(t,m-3)}
        for d in sorted(ds,key=lambda a:sorted(a)):
            fs = faces(verts,d)
            marked = [f for f in fs if len(f)>3]
            if len(marked)==1 and len(marked[0])==m:
                terms.append((m,d,marked[0]))
    return terms

def basis(n):
    return [(i,j) for i in range(1,n) for j in range(i+2,n+1)
            if (i,j)!=(1,n)]

def restrict(record):
    n = record['n']
    bs = basis(n)
    rows = s.Matrix([[row.get(f'{i}{j}',0) for i,j in bs] for row in record['rows']])
    rr,pivots = rows.rref()
    assert len(pivots)==record['rank']
    free = [i for i in range(len(bs)) if i not in pivots]
    names = [f'X{bs[i][0]}{bs[i][1]}' for i in free]
    R,*gens = ring(','.join(names),QQ)
    forms = {bs[i]:gens[k] for k,i in enumerate(free)}
    for row,pivot in enumerate(pivots):
        forms[bs[pivot]] = -sum((QQ.from_sympy(rr[row,i])*forms[bs[i]] for i in free),R.zero)
    assert all(forms.values()), (record['id'],'forced pole')
    den = R.one
    for d in bs:
        den *= forms[d]
    nums = [R.zero,R.zero,R.zero]
    def x(i,j):
        return forms.get(tuple(sorted((i,j))),R.zero)
    for m,ds,f in diagrams(n):
        complement = R.one
        for d in bs:
            if d not in ds:
                complement *= forms[d]
        if m==0:
            nums[0] += complement
        elif m==4:
            z = x(f[0],f[2])+x(f[1],f[3])
            nums[1] -= z*complement
            nums[2] += z*z*complement
        elif m==5:
            nums[1] += 3*complement
            nums[2] -= 2*sum((x(f[k],f[(k+2)%5]) for k in range(5)),R.zero)*complement
        elif m==6:
            nums[2] += 6*complement
    zero = [not p for p in nums]
    assert zero[0], (record['id'],'not a cubic zero')
    def exact_zero(v):
        m=len(v)
        def local(i,j):
            if j-i==1 or (i,j)==(0,m-1):
                return R.zero
            return x(v[i],v[j])
        if m==4:
            return {'polygon':v,'beta_zero':[list((v[0],v[2])),list((v[1],v[3]))]} if not local(0,2)+local(1,3) else None
        orderings=[seq[rotate:]+seq[:rotate] for seq in (v,v[::-1]) for rotate in range(m)]
        for w in orderings:
            def y(i,j):
                if j-i==1 or (i,j)==(0,m-1):
                    return R.zero
                return x(w[i],w[j])
            if m==6:
                exceptional=[y(1,5)+y(2,4),y(1,4)+y(2,5),y(1,3)+y(3,5),
                             y(0,3)+y(1,5),y(0,3)-y(0,4)-y(3,5),
                             y(0,2)-y(0,3)+y(1,3)]
                if all(not e for e in exceptional):
                    return {'polygon':w,'regularized_total_derivative':'Z6.6.13'}
            for root in range(2,m-1):
                gammas=[y(i,j)+y(i+1,j+1)-y(i,j+1)-y(i+1,j)
                        for i in range(root-1) for j in range(root,m-1)]
                if all(not g for g in gammas):
                    return {'polygon':w,'rectangular_root':root+1}
                near=[y(i,j)+y(i+1,j+1)-y(i,j+1)-y(i+1,j)
                      for i in range(root-1) for j in range(root,m-1) if (i,j)!=(0,root)]
                if all(not g for g in near):
                    for side in (w[:root+1],w[:1]+w[root:]):
                        child=exact_zero(side) if len(side)>=4 else None
                        if child:
                            return {'polygon':w,'split_root':root+1,'child':child}
        return None
    certificate=exact_zero(tuple(range(1,n+1))) if zero[1] and zero[2] else None
    # Find one rational point where all nonzero tested coefficients are nonzero.
    import random
    rng = random.Random(record['id'])
    def evaluate(p,vals):
        return sum((coeff*s.prod(s.Rational(v)**k for v,k in zip(vals,mon))
                    for mon,coeff in p.items()),s.S.Zero)
    for attempt in range(500):
        vals = [s.Integer(rng.randrange(1,12)) for _ in free]
        chvals = {d:evaluate(f,vals) for d,f in forms.items()}
        if not all(chvals.values()):
            continue
        nv = [evaluate(p,vals) for p in nums]
        if all(z or v!=0 for z,v in zip(zero,nv)):
            break
    else:
        raise RuntimeError('No witness '+record['id'])
    dv = s.prod(chvals.values())
    result = dict(record,free=names,
        substitutions={f'X{i}{j}':str(f.as_expr()) for (i,j),f in sorted(forms.items())},
        zero_A=zero[0],zero_D2=zero[1],zero_D3=zero[2],
        witness={f'X{i}{j}':str(v) for (i,j),v in sorted(chvals.items())},
        values=[str(s.cancel(v/dv)) for v in nv],
        first_obstruction=2 if not zero[1] else 3 if not zero[2] else None,
        all_order_certificate=certificate)
    if n==6:
        result['D2_restriction']=str(s.factor(nums[1].as_expr()/den.as_expr()))
        result['D3_restriction']=str(s.factor(nums[2].as_expr()/den.as_expr()))
    # Literal five-slot test: retain the parent constraints, not an on-shell reduction.
    five={d:forms[d] for d in basis(5)}
    den5=R.one
    for f in five.values():
        den5*=f
    ns5=[R.zero,R.zero,R.zero]
    for m,ds,f in diagrams(5):
        comp=R.one
        for d in five:
            if d not in ds:
                comp*=five[d]
        if not m:
            ns5[0]+=comp
        elif m==4:
            v=x(f[0],f[2])+x(f[1],f[3])
            ns5[1]-=v*comp
            ns5[2]+=v*v*comp
        elif m==5:
            ns5[1]+=3*comp
            ns5[2]-=2*sum(five.values(),R.zero)*comp
    fivezero=[not p for p in ns5]
    result['five_zero']=fivezero
    result['five_certificate']=exact_zero((1,2,3,4,5)) if all(fivezero) else None
    result['five_values']=[str(s.cancel(evaluate(p,vals)/evaluate(den5,vals))) for p in ns5]
    if fivezero[0]:
        result['five_restrictions']=[str(s.factor(p.as_expr()/den5.as_expr())) for p in ns5]
    return result

def main():
    records=json.loads((ROOT/'catalogue_145.json').read_text())['records']
    out=[]
    for i,r in enumerate(records):
        result=restrict(r)
        out.append(result)
        print(i+1,result['id'],'D2zero',result['zero_D2'],'D3zero',result['zero_D3'],flush=True)
        (ROOT/'catalogue_145_audit.json').write_text(json.dumps(out,indent=2))
    print('CENSUS',Counter((r['n'],r['first_obstruction']) for r in out))
    print('SIX POINT SURVIVORS',[r['id'] for r in out if r['n']==6 and r['first_obstruction'] is None])
    print('EXCEPTION',next(r for r in out if r['id']=='Z6.6.11'))

if __name__=='__main__':
    main()
