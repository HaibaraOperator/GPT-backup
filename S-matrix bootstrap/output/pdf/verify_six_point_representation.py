"""Cross-check the finite Lauricella representation against cube quadrature."""
import json
from pathlib import Path
import sympy as s
import numpy as np
from scipy.special import roots_jacobi

# All planar channels are positive. Three root exponents terminate the FD series.
x13,x14,x15,x24,x25,x26,x35,x36,x46=2,5,2,3,12,9,8,3,4
g24=x24+x35-x25
g15=x15+x26-x25
g25=x25+x36-x26-x35
assert (g24,g15,g25)==(-1,-1,-2)

def B(a,b):
    return s.factorial(a-1)*s.factorial(b-1)/s.factorial(a+b-1)

result=0
for m in range(2):
    for n in range(2):
        for ell in range(3):
            side=sum((-1)**q*s.binomial(ell,q)*B(x13+m,x24+q)
                     *B(x15+q,x46+n) for q in range(ell+1))
            result+=s.rf(g24,m)*s.rf(g15,n)*s.rf(g25,ell)/(
                s.factorial(m)*s.factorial(n)*s.factorial(ell))*(
                    B(x14+m+n+ell,x36))*side
result=s.factor(result)
print('Exact FD finite sum:',result,float(result))
checks=[]
for order in (80,160,320):
    # Shifted Jacobi weights implement v^4(1-v)^7 and w(1-w)^3.
    v,wv=roots_jacobi(order,7,4);v=(v+1)/2;wv=wv/2**12
    w,ww=roots_jacobi(order,3,1);w=(w+1)/2;ww=ww/2**5
    v=v[:,None];w=w[None,:]
    poly=float(B(2,3))-(v+2*v*w)*float(B(3,3))
    poly+=(2*v*v*w+v*v*w*w)*float(B(4,3))-v**3*w*w*float(B(5,3))
    value=np.sum(wv[:,None]*ww[None,:]*poly/(1-v*w)**9)
    error=abs(value/float(result)-1)
    checks.append({'order':order,'value':float(value),'relative_error':float(error)})
    print('Cube quadrature',order,value,'relative error',error)
assert checks[-1]['relative_error']<1e-7
Path(__file__).with_name('six_point_representation_checks.json').write_text(json.dumps(
    {'channels':[x13,x14,x15,x24,x25,x26,x35,x36,x46],
     'exact_finite_sum':str(result),'quadrature':checks},indent=2))
