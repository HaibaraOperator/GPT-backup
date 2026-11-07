"""Distinguish bare five-slot zero planes from their eight-point catalogue intersections."""
import json
import random
from pathlib import Path
import sympy as s
from audit_145_disks import basis
from recheck_seven_alpha2_recursion import recursive_terms

ROOT=Path(__file__).parent
bs=basis(8)
slots=[(1,3),(2,4),(3,5),(1,4),(2,5)]
symbols=s.symbols(' '.join('X%d%d'%edge for edge in bs))
A,D=recursive_terms(tuple(range(1,9)))

def values(x):
    aa=sum((1/s.prod(x[e] for e in edges) for edges in A),s.S.Zero)
    dd=sum(((-(x[f[0],f[2]]+x[f[1],f[3]]) if len(f)==4 else s.Integer(3))
            /s.prod(x[e] for e in edges) for edges,f in D),s.S.Zero)
    a,b,c,d,e=[x[z] for z in slots]
    five=(a*b*d+a*c*d+a*c*e+b*c*e+b*d*e)/(a*b*c*d*e)
    return list(map(s.factor,[five,aa,dd]))

planes=[]
for i in range(5):
    cycle=slots[i:]+slots[:i]
    first={cycle[0]:1,cycle[4]:1}
    second={cycle[1]:1,cycle[3]:-1,cycle[4]:-1}
    planes.append([first,second])

bare=[]
base=[-1,2,1,1,1]
for i in range(5):
    v=base[-i:]+base[:-i] if i else base
    x={edge:s.S.One for edge in bs};x.update(zip(slots,map(s.Integer,v)))
    vals=values(x)
    assert vals[0]==0 and vals[2]!=0
    bare.append({'plane':i+1,'five_slots':v,'A8':str(vals[1]),'D2_8':str(vals[2])})
print('BARE PLANES:',bare,flush=True)

records=[r for r in json.loads((ROOT/'catalogue_145_audit.json').read_text()) if r['n']==8]
intersections=[]
for rec in records:
    assert rec['zero_A'] and rec['zero_D2']
    parent=[[row.get('%d%d'%e,0) for e in bs] for row in rec['rows']]
    for i,plane in enumerate(planes):
        mat=s.Matrix(parent+[[row.get(e,0) for e in bs] for row in plane])
        rr,piv=mat.rref();free=[j for j in range(len(bs)) if j not in piv]
        rules={symbols[p]:-sum(rr[k,j]*symbols[j] for j in free) for k,p in enumerate(piv)}
        forced=[str(z) for z,v in rules.items() if v==0]
        item={'id':rec['id'],'plane':i+1,'rank':len(piv),'forced_zero_channels':forced}
        if not forced:
            rng=random.Random(rec['id']+str(i))
            for attempt in range(1000):
                sub={symbols[j]:s.Integer(rng.randrange(1,12)) for j in free}
                ch={edge:rules.get(sym,sym).subs(sub) for edge,sym in zip(bs,symbols)}
                if all(ch.values()):break
            else:raise RuntimeError('No regular witness')
            vec=s.Matrix([ch[e] for e in bs]);assert mat*vec==s.zeros(mat.rows,1)
            vals=values(ch);assert vals==[0,0,0],(rec['id'],i,vals)
            item['witness']={'X%d%d'%e:str(ch[e]) for e in bs}
            item['values']=['0','0','0']
        intersections.append(item)
    print(rec['id'],['pole' if q['forced_zero_channels'] else 'regular zero' for q in intersections[-5:]],flush=True)
out={'bare_planes':bare,'intersections':intersections,
     'regular_count':sum(not x['forced_zero_channels'] for x in intersections)}
(ROOT/'five_planes_eight_point_checks.json').write_text(json.dumps(out,indent=2))
print('REGULAR INTERSECTIONS',out['regular_count'],'of 90',flush=True)
