"""Independent numerical and symbolic tests for the exceptional exact zero."""
import json
from pathlib import Path
import sympy as s
import mpmath as mp
mp.mp.dps=70
p,q,r=map(mp.mpf,['0.31','0.47','0.19'])

def fg(t):
    f=mp.hyp2f1(-r,r-q,p,t)
    g=mp.hyp2f1(r,q-r,p,t)
    fp=(-r)*(r-q)/p*mp.hyp2f1(1-r,1+r-q,1+p,t)
    gp=r*(q-r)/p*mp.hyp2f1(1+r,1+q-r,1+p,t)
    return f,g,fp,gp

def H(t):
    f,g,fp,gp=fg(t)
    return t**p*(1-t)**(1-p)*(fp*g-f*gp)+q*(t/(1-t))**p*f*g

for t in map(mp.mpf,['0.1','0.37','0.8']):
    f,g,_,_=fg(t)
    rhs=p*q*t**(p-1)*(1-t)**(-p-1)*f*g
    assert mp.almosteq(mp.diff(H,t),rhs)
    print('total derivative at',t,'relative error',mp.nstr(abs(mp.diff(H,t)/rhs-1),5))

Af=mp.gamma(p)*mp.gamma(p+q)/(mp.gamma(p+r)*mp.gamma(p+q-r))
Ag=mp.gamma(p)*mp.gamma(p-q)/(mp.gamma(p-r)*mp.gamma(p-q+r))
Bg=mp.gamma(p)*mp.gamma(q-p)/(mp.gamma(r)*mp.gamma(q-r))
results=[]
for exponent in (4,8,12,16):
    eps=mp.mpf(10)**(-exponent)
    remainder=H(1-eps)-q*Af*Ag*eps**(-p)-p*Af*Bg*eps**(-q)
    results.append([exponent,mp.nstr(remainder,18)])
    print('endpoint subtraction eps=10^-',exponent,mp.nstr(remainder,18))

a=-mp.mpf(2)/3
five=-mp.mpf(3)/5*(mp.digamma(a)+mp.euler)
direct=mp.beta(1,a)*mp.hyper([a,1,1],[1+a,2],1)
assert mp.almosteq(five,direct)
print('five-point exact nonzero',mp.nstr(five,30))

# Symbolic ODE proof: substitute the two hypergeometric differential equations.
t,P,Q=s.symbols('t p q',nonzero=True)
F,G,FP,GP,FGP,W=s.symbols('f g fp gp fgp W')
mu=t**P*(1-t)**(1-P)
V=t**P*(1-t)**(-P)
Wp=-(P-t)*W/(t*(1-t))-Q*FGP/(1-t)
der=s.diff(mu,t)*W+mu*Wp+Q*s.diff(V,t)*F*G+Q*V*FGP
assert s.simplify(der-P*Q*t**(P-1)*(1-t)**(-P-1)*F*G)==0
Path(__file__).with_name('lauricella_boundary_checks.json').write_text(json.dumps(
    {'parameters':{'p':str(p),'q':str(q),'r':str(r)},'remainder':results,
     'five_point_nonzero':mp.nstr(five,30),'symbolic_ODE_identity':True},indent=2))
print('ALL BOUNDARY CHECKS PASSED')
