"""Exhaust the user's four equation types at five points in a stated interval alphabet."""
from itertools import combinations
import json
from pathlib import Path
import sympy as s

channels=[(1,3),(2,4),(3,5),(1,4),(2,5)]
sets=[frozenset(range(i,j)) for i,j in channels]
all_labels=frozenset(range(1,6))
representatives=sets+[all_labels-A for A in sets]
symbols=s.symbols('a b c d e')
a,b,c,d,e=symbols
F=a*b*d+a*c*d+a*c*e+b*c*e+b*d*e

def channel_vector(S):
    if len(S)<=1 or len(S)>=4:
        return s.zeros(1,5)
    if S in sets:
        v=s.zeros(1,5);v[sets.index(S)]=1;return v
    if all_labels-S in sets:
        v=s.zeros(1,5);v[sets.index(all_labels-S)]=1;return v
    return None

alphabet={}
for i,j in combinations(range(len(representatives)),2):
    A,B=representatives[i],representatives[j]
    base=channel_vector(A)+channel_vector(B)
    union=channel_vector(A|B);inter=channel_vector(A&B)
    cases={'P':base}
    if inter is not None: cases['I']=base-inter
    if union is not None:
        cases['U']=base-union
        if inter is not None: cases['UI']=base-union-inter
    for typ,row in cases.items():
        if len([x for x in row if x])<=1: continue
        first=next(x for x in row if x)
        key=tuple(x/first for x in row)
        alphabet.setdefault(key,[]).append([typ,i,j])

rows=list(alphabet)
retained=[];seen=set()
for rank in range(1,5):
    for chosen in combinations(rows,rank):
        mat=s.Matrix(chosen);rr,piv=mat.rref()
        if len(piv)!=rank:continue
        key=tuple(rr)
        if key in seen:continue
        seen.add(key)
        free=[i for i in range(5) if i not in piv]
        rules={symbols[p]:-sum(rr[k,j]*symbols[j] for j in free) for k,p in enumerate(piv)}
        if any(v==0 for v in rules.values()):continue
        if s.expand(F.subs(rules,simultaneous=True))!=0:continue
        if any(s.Matrix(old['rref']+list(map(list,chosen))).rank()==rank for old in retained):continue
        retained.append({'rank':rank,'rref':[[int(x) if x.q==1 else str(x) for x in rr.row(i)] for i in range(rank)],
                         'rows':[[int(x) if x.q==1 else str(x) for x in row] for row in chosen]})
    print('rank',rank,'primitive so far',len(retained),flush=True)
out={'channels':channels,'alphabet':[{'row':list(map(int,row)),'origins':alphabet[row]} for row in rows],
     'primitive':retained}
Path(__file__).with_name('five_point_alphabet.json').write_text(json.dumps(out,indent=2))
print('ALPHABET',len(rows),'RESULT',retained)
