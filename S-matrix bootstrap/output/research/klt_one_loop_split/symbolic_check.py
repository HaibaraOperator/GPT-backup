"""A symbolic certificate for the six-point inverse-KLT surface split."""
import time
import json
from pathlib import Path
import sympy as sp
from sympy.polys.rings import ring
from check_split import functions, split

start = time.time()
k = sp.Symbol('k')
x = {(i,j):sp.Symbol(f'x{i}{j}') for i in range(1,6) for j in range(1,6)
     if j != i%5+1}
y = {i:sp.Symbol(f'y{i}') for i in range(1,6)}
s,t = sp.symbols('s t')
X,Y = split(x,y,s,t,k)
# Expand before substitution, so the recursion does not duplicate rational trees.
generic_x = {(i,j):sp.Symbol(f'Q{i}{j}') for i in range(1,7) for j in range(1,7)
             if j != i%6+1}
generic_y = {i:sp.Symbol(f'R{i}') for i in range(1,7)}
_, upper = functions(generic_x,generic_y,k)
_, lower = functions(x,y,k)
parent = sp.Poly(sp.expand(upper(tuple(range(1,7)))))
print('parent monomials',len(parent.terms()),'elapsed',time.time()-start,flush=True)
replacement = {generic_x[key]:val for key,val in X.items()}
replacement.update({generic_y[key]:val for key,val in Y.items()})
expr = parent.as_expr().subs(replacement, simultaneous=True)-(s+t)*sp.expand(lower(tuple(range(1,6))))
print('substituted elapsed',time.time()-start,flush=True)
num,den = sp.fraction(sp.together(expr))
print('common denominator elapsed',time.time()-start,flush=True)
variables = sorted(num.free_symbols,key=str)
R,*generators = ring(variables,sp.QQ)
print('denominator',sp.factor(den),'elapsed',time.time()-start,flush=True)
answer = R.from_expr(num)
print('ZERO:',not answer,'elapsed',time.time()-start,flush=True)
assert not answer
Path(__file__).with_name('symbolic_certificate.json').write_text(json.dumps({
    'identity':'I6 restricted = (q(s)+q(t))*I5',
    'parent_monomials':len(parent.terms()),
    'variables':list(map(str,variables)),
    'denominator':str(sp.factor(den)),
    'cleared_numerator_identically_zero':not answer,
    'seconds':time.time()-start,
    'conventions':'k=lambda^2; xij, yi, s, t in this certificate denote cotangent propagators, not channels'
},indent=2)+'\n')
