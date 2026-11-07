"""Independent odd-dissection checks of HOSF (5.4) at five and six points."""
from functools import lru_cache
from itertools import combinations
import random
import sympy as s
import mpmath as mp

kappa = s.Symbol('kappa')
edge = lambda a, b: tuple(sorted((a,b)))
q = {(i,j): s.Symbol('q%d%d' % (i,j)) for i in range(1,7) for j in range(i+1,7)}


def crossing(e, f, polygon):
    a,b = sorted(polygon.index(v) for v in e)
    c,d = sorted(polygon.index(v) for v in f)
    return a<c<b<d or c<a<d<b


def dissections(polygon):
    boundary = {edge(polygon[i],polygon[(i+1)%len(polygon)]) for i in range(len(polygon))}
    chords = [e for e in combinations(sorted(polygon),2) if e not in boundary]
    for count in range(len(polygon)-2):
        for cuts in combinations(chords,count):
            if any(crossing(e,f,polygon) for e,f in combinations(cuts,2)):
                continue
            faces = [polygon]
            for a,b in cuts:
                for index, face in enumerate(faces):
                    if a in face and b in face:
                        i,j = sorted([face.index(a),face.index(b)])
                        if j-i not in (1,len(face)-1):
                            faces[index:index+1] = [face[i:j+1],face[j:]+face[:i+1]]
                            break
                else:
                    raise AssertionError('cut did not split any face')
            yield cuts, faces


@lru_cache(None)
def direct(polygon):
    answer = 0
    for cuts, faces in dissections(polygon):
        if any(len(f)%2 == 0 for f in faces):
            continue
        weight = s.prod(s.catalan((len(f)-3)//2)*kappa**((len(f)-3)//2) for f in faces)
        answer += weight*s.prod(q[e] for e in cuts)
    return s.expand(answer)


def hosf(n,j):
    answer = 0
    for a in range(1,j-1):
        for k in range(j+1,n+1):
            left = tuple(range(a,j+1))
            right = tuple(range(j-1,k+1))
            outside = tuple(range(k,n+1))+tuple(range(1,a+1))
            x,y = q[edge(a,j)],q[edge(j-1,k)]
            if (a,k) == (1,n):
                answer += (x+y)*direct(left)*direct(right)
            else:
                z = q[edge(a,k)]
                answer += (y*z+x*z-x*y+kappa)*direct(left)*direct(right)*direct(outside)
    return s.expand(answer)


def sine_hosf(n,j,channels,lam):
    sine = lambda x: mp.sin(lam*x)/lam
    sub = {q[e]:lam/mp.tan(lam*x) for e,x in channels.items()}
    sub[kappa] = lam**2
    lower = lambda p: mp.mpf(str(direct(p).evalf(70,subs=sub)))
    answer = mp.mpf('0')
    for a in range(1,j-1):
        for k in range(j+1,n+1):
            left,right = tuple(range(a,j+1)),tuple(range(j-1,k+1))
            x,y = channels[edge(a,j)],channels[edge(j-1,k)]
            if (a,k) == (1,n):
                answer += sine(x+y)*lower(left)*lower(right)/(sine(x)*sine(y))
            else:
                outside = tuple(range(k,n+1))+tuple(range(1,a+1))
                z = channels[edge(a,k)]
                answer += sine(x+y-z)*lower(left)*lower(right)*lower(outside)/(sine(x)*sine(y)*sine(z))
    return answer,lower(tuple(range(1,n+1)))


if __name__ == '__main__':
    x,y,z = s.symbols('x y z',real=True)
    trig_numerator = (s.sin(x+y-z)-s.sin(x)*s.cos(y)*s.cos(z)
                      -s.cos(x)*s.sin(y)*s.cos(z)+s.cos(x)*s.cos(y)*s.sin(z)
                      -s.sin(x)*s.sin(y)*s.sin(z))
    assert s.expand_trig(trig_numerator).expand() == 0
    for n in (5,6):
        f = direct(tuple(range(1,n+1)))
        terms = s.Poly(f,kappa)
        print('n =',n,'cubic monomials =',len(s.Add.make_args(terms.coeff_monomial(1))),
              'pentagonal monomials =',len(s.Add.make_args(terms.coeff_monomial(kappa))))
        for j in range(3,n):
            assert s.expand(hosf(n,j)-f) == 0
            print('  exact independent-q polynomial identity, j =',j,': PASS')
        rational = f.subs(kappa,0).subs({qe:1/s.Symbol(str(qe).replace('q','X')) for qe in q.values()})
        print('  field theory expression =',rational)
    q13,q14,q15,q24,q25,q26,q35,q36,q46 = [q[e] for e in [(1,3),(1,4),(1,5),(2,4),(2,5),(2,6),(3,5),(3,6),(4,6)]]
    compact6 = (q14*(q13+q24)*(q15+q46)+q25*(q24+q35)*(q15+q26)
                +q36*(q13+q26)*(q35+q46)+q13*q35*q15+q24*q46*q26
                +kappa*(q13+q24+q35+q46+q15+q26))
    assert s.expand(compact6-direct(tuple(range(1,7)))) == 0
    print('Compact six-point expression: PASS')
    mp.mp.dps = 70
    rng = random.Random(20261019)
    worst = mp.mpf('0')
    for n in (5,6):
        for trial in range(6):
            channels = {e:mp.mpf(rng.randrange(1,100))/37 for e in q}
            lam = mp.mpf(trial+1)/13
            for j in range(3,n):
                lhs,rhs = sine_hosf(n,j,channels,lam)
                error = abs(lhs-rhs)/max(1,abs(rhs))
                worst = max(worst,error)
                assert error < mp.mpf('1e-60')
    print('Direct sine numerical tests: 30 PASS; maximum relative error =',mp.nstr(worst,5))
