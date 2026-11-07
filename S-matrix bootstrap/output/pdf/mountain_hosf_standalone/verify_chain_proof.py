"""Audit each lemma of the constructive induction against independent graph sums."""
import sys
from pathlib import Path
import json
import sympy as sp

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "exact_splitting_transport"))
from verify_mountain_residues import F, data, arc, tree, inner, loop, mountain

checks = []


def check(name, a, b):
    assert a == b, (name, a, b)
    checks.append(name)


for n in range(2, 9):
    a, b, X = data(n, seed=3)
    C = sp.zeros(n)
    W = sp.zeros(n)
    for i in range(1, n+1):
        for j in range(1, n+1):
            poly = arc(n, i, j, full=(i == j))
            v = F(1) if len(poly) == 2 else tree(poly, lambda u, v: X[u, v])/X[i, j]
            (C if i < j else W)[i-1, j-1] = sp.Rational(v.numerator, v.denominator)
    Da = sp.diag(*(sp.Rational(a[i].numerator, a[i].denominator) for i in range(1,n+1)))
    Db = sp.diag(*(sp.Rational(b[i].numerator, b[i].denominator) for i in range(1,n+1)))
    U = (sp.eye(n)-C*Db.inv()).inv()
    V = (sp.eye(n)-Da.inv()*C).inv()
    T = U*V
    B = C*W+W*C
    for i in range(1, n+1):
        for j in range(1, i+1):
            check(f"T n={n} i={i} j={j}", T[j-1,i-1],
                  inner(["L"]+list(range(j,i+1))+["R"], a,b,X))
            if (i,j) != (n,1):
                check(f"B n={n} i={i} j={j}", B[i-1,j-1],
                      tree(arc(n,i,j,full=(i==j)),lambda u,v:X[u,v]))
    check(f"full-cell B n={n}",B[n-1,0],0)
    check(f"plus loop n={n}", sp.trace(W*V*Da.inv()),loop(n,a,X))
    check(f"minus loop n={n}",sp.trace(W*Db.inv()*U),loop(n,b,X))
    H = sp.trace(W*(T*Da.inv()+Db.inv()*T)-B*Db.inv()*T*Da.inv())
    check(f"trace HOSF n={n}",H,mountain(n,a,b,X))
    check(f"trace cancellation n={n}",H,loop(n,a,X)+loop(n,b,X))

# Symbolic base case and the exact finite-dimensional cancellation identity.
a1,a2,b1,b2,h1,h2=sp.symbols("a1 a2 b1 b2 h1 h2", nonzero=True)
rhs=(a1+b1-h1)/(a1*b1*h1)+(a2+b2-h2)/(a2*b2*h2)+(1/a2+1/b1)*(1/a1+1/b2)
lhs=1/(a1*a2)+1/(b1*b2)+(1/a1+1/b1)/h1+(1/a2+1/b2)/h2
check("symbolic n=2",sp.factor(rhs-lhs),0)

report={"passed":len(checks),"checks":checks,
        "scope":"All chain and trace lemmas for n=2..8 at one rational point, plus symbolic base case. Not used as substitute for the induction proof."}
Path(__file__).with_name("chain_proof_checks.json").write_text(json.dumps(report,indent=2)+"\n")
print(json.dumps({"chain_lemma_checks":len(checks)}))
