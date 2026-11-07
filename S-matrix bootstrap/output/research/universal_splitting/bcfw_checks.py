"""Exact Laurent checks of complete cubic HOSF summands at z=infinity."""
from fractions import Fraction as Q
from pathlib import Path
from random import Random
import json
from checks import triangulations, channels

ORDER = 6
ZERO = (Q(0),) * (ORDER + 1)
ONE = (Q(1),) + ZERO[1:]


def add(a, b):
    return tuple(x+y for x,y in zip(a,b))


def mul(a, b):
    return tuple(sum(a[i]*b[k-i] for i in range(k+1)) for k in range(ORDER+1))


def invprop(x, slope):
    if not slope:
        return (1/x,) + ZERO[1:]
    return (Q(0),) + tuple((-x)**(k-1)/slope**k for k in range(1,ORDER+1))


def amplitude(vertices, values, slopes):
    out=ZERO
    for tri in triangulations(tuple(vertices)):
        term=ONE
        for edge in tri:
            term=mul(term,invprop(values[edge],slopes[edge]))
        out=add(out,term)
    return out


def branch(labels, values):
    if len(labels)<2:
        return Q(1)
    vertices=tuple(labels)+(labels[-1]+1,)
    amp=sum(Q(1)/prod(values[e] for e in t) for t in triangulations(vertices))
    return amp/values[vertices[0],vertices[-1]]


def prod(xs):
    value=Q(1)
    for x in xs: value*=x
    return value


def check_case(n,j,seed):
    h=j-1
    rng=Random(10000*n+100*j+seed)
    edges=channels(n)
    hard=[i for i in range(1,n) if i!=h]
    while True:
        omega={i:Q(rng.randint(-31,31)) for i in hard[:-1]}
        omega[hard[-1]]=-sum(omega.values())
        omega[h]=omega[n]=Q(0)
        slopes={e:sum(omega[i] for i in range(*e)) if e[0]<=h<e[1] else Q(0)
                for e in edges}
        if all(slopes[e] for e in edges if e[0]<=h<e[1]): break
    while True:
        values={e:Q(rng.randint(2,113)) for e in edges}
        if all(values[a,j]+values[h,k]-values.get((a,k),0)
               for a in range(1,j-1) for k in range(j+1,n+1)):
            break
    records=[]
    total=ZERO
    for a in range(1,j-1):
        for k in range(j+1,n+1):
            x,y=values[a,j],values[h,k]
            sx,sy=slopes[a,j],slopes[h,k]
            if (a,k)==(1,n):
                outside=ONE
                z=sz=Q(0)
            else:
                z,sz=values[a,k],slopes[a,k]
                outside=mul(amplitude(list(range(k,n+1))+list(range(1,a+1)),values,slopes),invprop(z,sz))
            assert sx+sy-sz==0
            jl=mul(amplitude(range(a,j+1),values,slopes),invprop(x,sx))
            jr=mul(amplitude(range(h,k+1),values,slopes),invprop(y,sy))
            base=mul(mul(jl,jr),outside)
            R=x+y-z
            term=tuple(R*t for t in base)
            d=int(a>1)+int(k<n)
            power=2+d
            assert all(term[m]==0 for m in range(power))
            blocks=[list(range(a,h)),list(range(j,k)),list(range(1,a)),list(range(k,n))]
            nonempty=[block for block in blocks if block]
            expected=(-1)**d*R*prod(branch(block,values) for block in nonempty)
            expected/=prod(sum(omega[i] for i in block) for block in nonempty)
            assert term[power]==expected
            # The leading terms after expanding R and cancelling attachments cancel locally.
            assert (sx+sy-sz)*base[power]==0
            if R:
                assert term[power] != 0
            total=add(total,term)
            records.append({'a':a,'k':k,'power':power,'leading':str(term[power]),
                            'generic_source':bool(R)})
    direct=amplitude(range(1,n+1),values,slopes)
    assert direct==total
    alpha=sum(omega[i] for i in range(1,h))
    corner_R=values[1,j]+values[h,n]
    expected_total=-corner_R*branch(list(range(1,h)),values)*branch(list(range(j,n)),values)/alpha**2
    assert total[2]==expected_total
    return {'n':n,'j':j,'seed':seed,'summands':records,'amplitude_series_match':True}


def main():
    cases=[check_case(n,j,seed) for n in range(4,9) for j in range(3,n) for seed in range(3)]
    counts={p:sum(t['power']==p for c in cases for t in c['summands']) for p in [2,3,4]}
    report={'scope':'Exact Laurent series to z^-6 at rational generic kinematic samples; all-n proof is in the note.',
            'cases':cases,'counts_by_power':counts,'summand_checks':sum(counts.values()),
            'full_amplitude_checks':len(cases)}
    Path(__file__).with_suffix('.json').write_text(json.dumps(report,indent=2))
    print(json.dumps({k:report[k] for k in ['summand_checks','full_amplitude_checks','counts_by_power']},indent=2))


if __name__=='__main__': main()
