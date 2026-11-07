"""Exact quartic/quintic sector restrictions on all 28 six-point loci."""
from pathlib import Path
import json
import sympy as s
from audit_145_disks import basis, diagrams

ROOT = Path(__file__).resolve().parent
records = [r for r in json.loads((ROOT/'catalogue_145_audit.json').read_text()) if r['n']==6]
assert len(records)==28
out=[]
for record in records:
    x={tuple(map(int,k[1:])):s.sympify(v) for k,v in record['substitutions'].items()}
    xx=lambda i,j:x.get(tuple(sorted((i,j))),s.S.Zero)
    quartic=[]
    quintic=[]
    for m,ds,f in diagrams(6):
        if m not in (4,5):
            continue
        numerator=-(xx(f[0],f[2])+xx(f[1],f[3])) if m==4 else s.Integer(3)
        value=s.factor(numerator/s.prod(x[d] for d in ds))
        (quartic if m==4 else quintic).append(value)
    assert len(quartic)==21 and len(quintic)==6
    q=s.factor(s.cancel(sum(quartic)))
    p=s.factor(s.cancel(sum(quintic)))
    d=s.factor(q+p)
    assert s.cancel(d-s.sympify(record['D2_restriction']))==0
    # Independent expression for the five-point insertion sum.
    assert s.cancel(p-3*sum(1/x[edge] for edge in [(1,3),(2,4),(3,5),(4,6),(1,5),(2,6)]))==0
    result={'id':record['id'],'Q':str(q),'P':str(p),'D2':str(d),
            'Q_zero':q==0,'P_zero':p==0,
            'nonzero_quartic_graphs':sum(z!=0 for z in quartic),
            'nonzero_quintic_graphs':sum(z!=0 for z in quintic)}
    out.append(result)
    print(record['id'],'Q =',q,'P =',p,
          'nonzero graphs =',result['nonzero_quartic_graphs'],result['nonzero_quintic_graphs'],flush=True)
both=[r['id'] for r in out if not r['Q_zero'] and not r['P_zero']]
neither=[r['id'] for r in out if r['Q_zero'] and r['P_zero']]
one=[r['id'] for r in out if r['Q_zero'] != r['P_zero']]
print('BOTH SECTOR SUMS NONZERO:',len(both),both)
print('BOTH SECTOR SUMS ZERO:',len(neither),neither)
print('ONLY ONE SECTOR SUM NONZERO:',len(one),one)
assert all(r['nonzero_quartic_graphs']>0 and r['nonzero_quintic_graphs']==6 for r in out)
(ROOT/'six_contact_sector_audit.json').write_text(json.dumps(out,indent=2))
