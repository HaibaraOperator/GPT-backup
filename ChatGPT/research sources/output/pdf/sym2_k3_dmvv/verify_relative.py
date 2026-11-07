"""Exact q-series (t=q^(1/24)) and modular checks for the relative-CFT extension.
Standard library only. No physical RG-flow or bundle-existence claim is tested.
"""
from fractions import Fraction as F
from math import comb, pi
from cmath import exp
N=144

def add(*ps):
 d={}
 for p in ps:
  for k,v in p.items():d[k]=d.get(k,F(0))+v
 return {k:v for k,v in d.items() if v}
def scale(p,a):return {k:a*v for k,v in p.items() if a*v}
def shift(p,a):return {k+a:v for k,v in p.items() if k+a<=N}
def mul(p,q):
 d={}
 for i,a in p.items():
  for j,b in q.items():
   if i+j<=N:d[i+j]=d.get(i+j,F(0))+a*b
 return d
def power(p,n):
 a={0:F(1)}
 for _ in range(n):a=mul(a,p)
 return a

theta={2:{},3:{},4:{}}
for n in range(-8,9):
 for i,k,v in [(2,3*(2*n+1)**2,1),(3,12*n*n,1),(4,12*n*n,(-1)**n)]:
  if k<=N:theta[i][k]=theta[i].get(k,F(0))+F(v)
def inveta(r):
 a={0:F(1)}
 for n in range(1,N//24+1):
  a=mul(a,{24*n*j:F(comb(r+j-1,j)) for j in range(N//(24*n)+1)})
 return shift(a,-r)
def chars(r):
 f={i:mul(power(theta[i],r),inveta(r)) for i in (2,3,4)}
 return [scale(add(f[3],f[4]),F(1,2)),scale(add(f[3],scale(f[4],-1)),F(1,2)),scale(f[2],F(1,2)),scale(f[2],F(1,2))]
def equal(a,b,upper=60):
 assert all(a.get(k,0)==b.get(k,0) for k in range(-48,upper+1)),[(k,a.get(k),b.get(k)) for k in range(-48,upper+1) if a.get(k,0)!=b.get(k,0)]
D4,D8,D12=chars(4),chars(8),chars(12)
A=mul(add(D8[0],D8[2]),add(D4[0],D4[2]))
B=add(*[mul(D8[i],D4[i]) for i in range(4)])
equal(B,add(D12[0],D12[2]))
equal(add(A,scale(B,-1)),{0:F(8)})
assert [A.get(k,0) for k in [-12,0,12,24,36]]==[1,8,276,2048,11202]
assert [B.get(k,0) for k in [-12,0,12,24,36]]==[1,0,276,2048,11202]
equal(add(D12[1],scale(D12[3],-1)),{0:F(24)})
assert D4[0][-4]==1 and D4[0][20]==28 and D4[1][8]==8

def sigma(n,k):return sum(d**k for d in range(1,n+1) if n%d==0)
E2={0:F(1)}|{24*n:F(-24*sigma(n,1)) for n in range(1,7)}
E4={0:F(1)}|{24*n:F(240*sigma(n,3)) for n in range(1,7)}
formal=mul(scale(add(scale(mul(E2,E2),23),E4),F(1,8)),inveta(8))
assert [formal.get(k,0) for k in [-8,16,40]]==[3,-84,780]
p1sq,p2=3312,1476
assert F(p1sq,1152)==F(23,8) and F(p1sq-2*p2,2880)==F(1,8)
S=[[x/2 for x in row] for row in [[1,1,1,1],[1,1,-1,-1],[1,-1,1,-1],[1,-1,-1,1]]]
def mm(a,b):return [[sum(a[i][k]*b[k][j] for k in range(4)) for j in range(4)] for i in range(4)]
def isid(a):assert max(abs(a[i][j]-(i==j)) for i in range(4) for j in range(4))<1e-12
isid(mm(S,S))
for r in (4,8,12):
 t=[exp(-2j*pi*r/24)*x for x in [1,-1,exp(2j*pi*r/8),exp(2j*pi*r/8)]]
 ST=[[S[i][j]*t[j] for j in range(4)] for i in range(4)]
 isid(mm(mm(ST,ST),ST))
# Tangent-coupled geometric index: independent characteristic-number and DMVV checks.
ahat=F(3)
ch4V=F(p1sq-2*p2,12)
def ind(rank,p1coeff,top):return rank*ahat-F(p1coeff*p1sq,24)+top
indV=ind(8,1,ch4V)
indL2=ind(28,6,F(p1sq,2))
indL3=ind(56,15,-9*ch4V+2*p1sq)
indVV=ind(64,16,16*ch4V+p1sq)
assert [indV,indL2,indL3,indVV]==[-84,912,4452,1776]
go1=indV+indL2
gv1=indL3+indV+indVV
signature=F(7*p2-p1sq,45)
assert [go1,gv1,signature]==[828,6144,156]
assert 16*ahat+indV==-36
assert 16*go1+576*ahat+gv1+120*indV-128*signature==-8928
fibseries=scale(mul(E4,inveta(8)),-36)
assert [fibseries.get(k,0) for k in [-8,16,40]]==[-36,-8928,-148464]

import contextlib,io
with contextlib.redirect_stdout(io.StringIO()):
 import verify as seed
for tau in (.19+.83j,-.27+1.1j,.11+.63j):
 a,b,c=[seed.th(i,tau)**4 for i in (2,3,4)]
 H=[seed.dmvv(tau,.5),seed.E(tau/2)*seed.dmvv(tau,(tau+1)/2),seed.E(tau/2)*seed.dmvv(tau,tau/2)]
 Hclosed=[48*(b*b+c*c)/(b*c)+60,48*(a*a+c*c)/(a*c)-60,48*(a*a+b*b)/(a*b)+60]
 assert max(abs(x-y) for x,y in zip(H,Hclosed))<1e-9
 bridge=(b*b*H[1]-c*c*H[2]-a*a*H[0])/(2*seed.eta(tau)**8)
 assert abs(bridge+36*seed.e4(tau)/seed.eta(tau)**8)<1e-9
print('PASS: characters; slab spectra; Ramond index; deletion series; modular relations; fibered index and DMVV half-period bridge.')
