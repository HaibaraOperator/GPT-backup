"""Fresh chord-pair enumeration and sign check, using only original X channels."""
from itertools import combinations
from pathlib import Path
import json
import sympy as s

root=Path(__file__).resolve().parent
vertices=tuple(range(1,7))
edge=lambda i,j:tuple(sorted((i,j)))
boundary={edge(i,i%6+1) for i in vertices}
channels=[e for e in combinations(vertices,2) if e not in boundary]
X={e:s.Symbol('X%d%d'%e) for e in channels}
def crosses(first,second):
    a,b=first;c,d=second
    return a<c<b<d or c<a<d<b

quartic=[]
for cuts in combinations(channels,2):
    if crosses(*cuts):continue
    allowed=boundary|set(cuts)
    quadrilaterals=[f for f in combinations(vertices,4)
                    if all(edge(f[i],f[(i+1)%4]) in allowed for i in range(4))
                    and edge(f[0],f[2]) not in allowed
                    and edge(f[1],f[3]) not in allowed]
    assert len(quadrilaterals)==1
    f=quadrilaterals[0]
    value=-(X[edge(f[0],f[2])]+X[edge(f[1],f[3])])/s.prod(X[c] for c in cuts)
    quartic.append((cuts,f,value))
pentagon_edges=[e for e in channels if e[1]-e[0] in (2,4)]
assert len(quartic)==21 and len(pentagon_edges)==6
Q=sum(value for _,_,value in quartic)
P=3*sum(1/X[e] for e in pentagon_edges)
constraints=[X[3,6]+X[4,6],X[3,5]+X[3,6],X[1,5]+X[2,6],
             X[1,4]+X[2,4],X[1,3]+X[1,4],X[2,4]+X[2,6]-X[4,6]]
eliminate=[X[e] for e in [(1,3),(1,4),(1,5),(2,4),(3,5),(3,6)]]
sub=s.solve(constraints,eliminate,dict=True)[0]
restrict=lambda expression:s.factor(s.cancel(expression.subs(sub,simultaneous=True)))
qr,pr=restrict(Q),restrict(P)
expected=6*(X[2,6]-2*X[4,6])/(X[4,6]*(X[2,6]-X[4,6]))
assert s.cancel(qr-expected)==s.cancel(pr-expected)==0

# Independently use polynomial ideal membership, without rational parametrization.
ordered=eliminate+[X[2,5],X[2,6],X[4,6]]
ideal=s.groebner(constraints,*ordered)
den=s.prod(X.values())
assert ideal.reduce(s.cancel(den*(Q-P)))[1]==0
nonzero_remainder=s.factor(ideal.reduce(s.cancel(den*(Q+P)))[1])
assert nonzero_remainder!=0

# The beta-product slice fixes the five-point contact to +3, not -3.
Y13,Y24,Y35,Y14,Y25=s.symbols('X13 X24 X35 X14 X25')
Q5=-((Y35+Y14)/Y13+(Y14+Y25)/Y24+(Y13+Y25)/Y35
     +(Y13+Y24)/Y14+(Y24+Y35)/Y25)
beta_product_D2=-(Y13+Y25)*(1/Y14+1/Y35)-(Y14+Y35)*(1/Y13+1/Y25)
assert s.cancel((beta_product_D2-Q5).subs(Y24,Y14+Y25))==3

print('Fresh enumeration:',len(quartic),'quartic graphs;',len(pentagon_edges),'quintic graphs')
print('Q|L =',qr,'\nP|L =',pr)
print('Polynomial ideal remainder of cleared Q-P: 0')
print('Polynomial ideal remainder of cleared Q+P:',nonzero_remainder)
print('Five-point beta-product slice requires contact +3.')
for j,(cuts,f,expr) in enumerate(quartic,1):
    print(j,cuts,expr,' -> ',restrict(expr))
groups={}
for cuts,f,expr in quartic:
    numerator=s.expand(expr*s.prod(X[c] for c in cuts))
    groups.setdefault(str(numerator),[]).append(cuts)
print('Grouped original numerators:',groups)
witness={X[e]:s.Integer(z) for e,z in zip(channels,[-2,2,-3,-2,3,3,1,-1,1])}
assert all(c.subs(witness)==0 for c in constraints)
assert Q.subs(witness)==P.subs(witness)==3
print('Original-channel rational witness:',witness,'Q=P=3, D2=6')
(root/'exception_sign_X_checks.json').write_text(json.dumps({
    'constraints':list(map(str,constraints)),
    'quartic_graphs':[{'propagators':['X%d%d'%e for e in cuts],'numerator':str(s.expand(expr*s.prod(X[c] for c in cuts))),
                       'restricted':str(restrict(expr))} for cuts,f,expr in quartic],
    'Q':str(qr),'P':str(pr),'cleared_Q_minus_P_remainder':'0',
    'cleared_Q_plus_P_remainder':str(nonzero_remainder),
    'five_point_contact_from_beta_product':'3',
    'witness':{str(k):str(v) for k,v in witness.items()}},indent=2))
