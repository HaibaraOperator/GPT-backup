"""Independent root-face recursion for A_n and D_{2,n}; no PDF changes."""
from functools import lru_cache
from itertools import combinations,product
from pathlib import Path
import json
import sympy as s
from sympy.polys.rings import ring
from sympy.polys.domains import QQ

ROOT=Path(__file__).parent

@lru_cache(None)
def recursive_terms(vertices):
    if len(vertices)<3:
        return (frozenset(),),()
    aa=[];dd=[]
    for size in range(3,min(5,len(vertices))+1):
        for inner in combinations(range(1,len(vertices)-1),size-2):
            idx=(0,)+inner+(len(vertices)-1,)
            face=tuple(vertices[i] for i in idx)
            parts=[vertices[a:b+1] for a,b in zip(idx,idx[1:])]
            children=[recursive_terms(p) for p in parts]
            props=frozenset((p[0],p[-1]) for p in parts if len(p)>2)
            for choices in product(*(c[0] for c in children)):
                edges=props.union(*choices)
                if size==3:aa.append(edges)
                else:dd.append((edges,face))
            if size==3:
                for chosen_child,c in enumerate(children):
                    for e0,f0 in c[1]:
                        others=[a[0] for j,a in enumerate(children) if j!=chosen_child]
                        for choices in product(*others):
                            dd.append((props.union(e0,*choices),f0))
    assert len(set(aa))==len(aa)
    assert len(set(dd))==len(dd)
    return tuple(aa),tuple(dd)

records=json.loads((ROOT/'catalogue_145_audit.json').read_text())
A,D=recursive_terms(tuple(range(1,8)))
print('Root recursion:',len(A),'cubic diagrams;',len(D),'weight-two diagrams',flush=True)
out=[]
for record in records:
    if record['n']!=7:continue
    R,*gens=ring(','.join(record['free']),QQ)
    x={tuple(map(int,k[1:])):R.from_expr(s.sympify(v))
       for k,v in record['substitutions'].items()}
    assert all(x.values())
    def complement(edges):
        ans=R.one
        for e,z in x.items():
            if e not in edges:ans*=z
        return ans
    numA=sum((complement(e) for e in A),R.zero)
    numD=R.zero
    for edges,face in D:
        if len(face)==4:
            weight=-(x[face[0],face[2]]+x[face[1],face[3]])
        else:weight=R(3)
        numD+=weight*complement(edges)
    assert not numA and not numD,record['id']
    out.append({'id':record['id'],'A7_zero':True,'D2_7_zero':True})
    if len(out)%20==0:print('Exact recursive checks:',len(out),flush=True)
assert len(out)==99
(ROOT/'seven_alpha2_recursive_recheck.json').write_text(json.dumps(out,indent=2))
print('PASS: all 99 seven-point loci have A7=D2,7=0 by independent root recursion.',flush=True)
