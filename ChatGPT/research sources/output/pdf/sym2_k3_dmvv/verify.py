import cmath, math, json
pi=math.pi
E=lambda x:cmath.exp(2j*pi*x)
def eta(t):
 q=E(t); return E(t/24)*math.prod([]) * prod(1-q**n for n in range(1,150))
def prod(a):
 r=1
 for x in a:r*=x
 return r
def th(i,t,z=0):
 if i==1:return -1j*sum((-1)**n*E(t*(n+.5)**2/2+(n+.5)*z) for n in range(-30,31))
 a=.5 if i==2 else 0
 return sum(((-1)**n if i==4 else 1)*E(t*(n+a)**2/2+(n+a)*z) for n in range(-30,31))
def f(i,t,z):return th(i,t,z)/eta(t)
def Z(t,z):return 8*sum((th(i,t,z)/th(i,t))**2 for i in [2,3,4])
def e4(t):return (sum(th(i,t)**8 for i in [2,3,4]))/2
def closed(t,z):return 9/4*(Z(t,z)/2)**2+3/4*e4(t)*(th(1,t,z)**2/eta(t)**6)**2
def dmvv(t,z):return (Z(t,z)**2+Z(2*t,2*z)+Z(t/2,z)+Z((t+1)/2,z))/2
for t,z in [(.19+.83j,.17+.03j),(-.27+1.1j,.23-.04j),(.11+.63j,.12+.02j)]:
 print('DMVV',abs(closed(t,z)-dmvv(t,z)))
 a,b,c=[th(i,t)**2 for i in [2,3,4]]; U=1/a+a/b**2; V=1/c+c/b**2; D=12*e4(t)/(a*a*b**4*c*c)
 B=36*b*b*U*V/(a*c)-D*b*b
 A=36*U*U+D*c*c-B*a*a/(b*b); C=36*V*V+D*a*a-B*c*c/(b*b)
 print('SO8',abs(A*th(2,t,z)**4+B*th(3,t,z)**4+C*th(4,t,z)**4-closed(t,z)))
 for i in range(1,5):
  rhsA=[None,f(1,t,z)*f(2,t,z),f(1,t,z+.25)*f(2,t,z+.25),f(3,t,z+.25)*f(4,t,z+.25),f(3,t,z)*f(4,t,z)][i]
  rhsB=[None,f(1,t,z)*f(4,t,z),f(2,t,z)*f(3,t,z),E(t/16)*f(3,t,z+t/4)*f(3,t,z-t/4),E(t/16)*f(4,t,z+t/4)*f(4,t,z-t/4)][i]
  rhsC=[None,E(1/24)*f(1,t,z)*f(3,t,z),E(1/24)*f(2,t,z)*f(4,t,z),E(-1/48)*E(t/16)*f(4,t,z+(t+1)/4)*f(4,t,z-(t+1)/4),E(-1/48)*E(t/16)*f(3,t,z+(t+1)/4)*f(3,t,z-(t+1)/4)][i]
  print('identity',i, [complex(round((v/r).real,8),round((v/r).imag,8)) for v,r in zip([f(i,2*t,2*z),f(i,t/2,z),f(i,(t+1)/2,z)],[rhsA,rhsB,rhsC])])
# Additional assertions for the simplified coefficients, quartic relation and E8 rewrite.
for t,z in [(.19+.83j,.17+.03j),(-.27+1.1j,.23-.04j),(.11+.63j,.12+.02j)]:
 assert abs(dmvv(t,z)-closed(t,z)) < 1e-10
 u,v=th(2,t)**4,th(4,t)**4
 beta=[3/(4*eta(t)**8)*p for p in [-5*u*u+4*u*v+4*v*v,5*u*u+14*u*v+5*v*v,4*u*u+4*u*v-5*v*v]]
 assert abs(sum(beta[i-2]*f(i,t,z)**4 for i in (2,3,4))-closed(t,z)) < 1e-10
 assert abs(th(1,t,z)**4-th(2,t,z)**4+th(3,t,z)**4-th(4,t,z)**4) < 1e-10
 q=E(t)
 e6=1-504*sum(n**5*q**n/(1-q**n) for n in range(1,100))
 internal=-(31*e4(t)**4+113*e4(t)*e6**2)/(48*eta(t)**32)
 e8=e4(t)/eta(t)**8
 assert abs(internal-(-3*e8**4+4068*e8)) < 1e-7
 cm=eta(t)**2/th(1,t,z)**2
 full=-e4(t)*(31*e4(t)**3+113*e6**2)/(48*eta(t)**36*(th(1,t,z)**2/eta(t)**6))
 assert abs(full-internal*cm)/max(1,abs(full)) < 1e-12
print('Additional assertions passed.')
