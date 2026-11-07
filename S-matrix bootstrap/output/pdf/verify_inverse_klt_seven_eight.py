"""Exact seven/eight-point tests of every HOSF rectangle and its contact terms."""
from collections import Counter
from functools import lru_cache
from itertools import combinations
from pathlib import Path
import json
import sympy as s
import verify_inverse_klt_low_points as low

low.q.update({(i,j):s.Symbol('q%d%d' % (i,j)) for i in range(1,9) for j in range(i+1,9)})
kappa = low.kappa


@lru_cache(None)
def root_face(poly):
    """Independent construction: choose the odd face adjacent to the closing edge."""
    if len(poly) == 2:
        return s.S.One
    total = 0
    for size in range(3,len(poly)+1,2):
        weight = s.catalan((size-3)//2)*kappa**((size-3)//2)
        for inner in combinations(range(1,len(poly)-1),size-2):
            indices = (0,)+inner+(len(poly)-1,)
            term = weight
            for i,j in zip(indices,indices[1:]):
                if j-i > 1:
                    term *= low.q[low.edge(poly[i],poly[j])]*root_face(poly[i:j+1])
            total += term
    return s.expand(total)


if __name__ == '__main__':
    output = []
    for n in (7,8):
        poly = tuple(range(1,n+1))
        direct = low.direct(poly)
        assert s.expand(direct-root_face(poly)) == 0
        counts = Counter()
        for cuts,faces in low.dissections(poly):
            if all(len(f)%2 for f in faces):
                counts[tuple(sorted(len(f) for f in faces))] += 1
        print('n =',n,'odd dissection census:',dict(counts),flush=True)
        record = {'n':n,'dissections':{str(k):v for k,v in counts.items()},
                  'independent_root_face_agrees':True,'rectangles':[]}
        for j in range(3,n):
            candidate = low.hosf(n,j)
            difference = s.Poly(s.expand(candidate-direct),kappa,*sorted(direct.free_symbols-{kappa},key=str))
            assert difference.is_zero
            derivatives = [s.diff(candidate-direct,q) for q in direct.free_symbols-{kappa}]
            assert all(s.expand(d)==0 for d in derivatives)
            constant = candidate.subs({q:0 for q in direct.free_symbols-{kappa}})
            target_constant = 0 if n%2==0 else s.catalan((n-3)//2)*kappa**((n-3)//2)
            assert s.expand(constant-target_constant)==0
            print(' j =',j,': identity, all chord cuts, contact term PASS',flush=True)
            record['rectangles'].append({'j':j,'cells':(j-2)*(n-j),
                                         'polynomial_difference':'0','contact':str(constant)})
        output.append(record)
    # Independently verify the finite Catalan identity used in the proof.
    for L in range(12):
        for R in range(12):
            value = sum(s.catalan(a)*s.catalan(b)*s.catalan(L+R-a-b)
                        for a in range(L+1) for b in range(R+1))
            assert value == s.catalan(L+R+1)
    print('Catalan rectangular sum: 144 exact checks PASS',flush=True)
    Path(__file__).with_suffix('.json').write_text(json.dumps(output,indent=2)+'\n')
