"""Check auxiliary-variable elimination against standard tree HOSF cell by cell."""
import sys
from pathlib import Path
import json

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "exact_splitting_transport"))
from verify_mountain_residues import F, data, tree, inner, arc, opened, mountain_residue

checks = []


def check(name, a, b):
    assert a == b, (name, a, b)
    checks.append(name)


for n in range(2, 9):
    for seed in range(2):
        for r in range(1, n):
            a, b, X = data(n, seed=seed+4, cut=r)
            N, J = n+2, r+2
            canonical = arc(n, r, r, full=True)+["p"]
            shift = (n-r+1) % N
            order = list(range(shift, N))+list(range(shift))

            def Z(u, v):
                lo, hi = sorted((order[u-1], order[v-1]))
                if hi-lo == 1 or (lo == 0 and hi == N-1):
                    return F(0)
                x, y = canonical[lo], canonical[hi]
                return a[x] if y == "p" else X[x, y]

            physical = opened(n, r, a, X)
            generic = mountain_residue(n, r, a, b, X)
            for j in range(1, r+1):
                b[j] = X[r, j]
            specialized = mountain_residue(n, r, a, b, X)
            check(f"auxiliary elimination n={n} r={r} seed={seed}", generic, specialized)
            cells = {}
            for j in range(1, J-1):
                for k in range(J+1, N+1):
                    x,y,z=Z(j,J),Z(J-1,k),Z(j,k)
                    left=tree(list(range(j,J+1)),Z)
                    right=tree(list(range(J-1,k+1)),Z)
                    outside=list(range(k,N+1))+list(range(1,j+1))
                    outer=F(1) if len(outside)==2 else tree(outside,Z)/z
                    cells[j,k]=(x+y-z)*left*right*outer/(x*y)
            check(f"standard HOSF n={n} r={r} seed={seed}",sum(cells.values()),physical)
            for j in range(1,r+1):
                for i in range(r+1,n+1):
                    T=inner(["L"]+list(range(j,r+1))+["R"],a,b,X)
                    U=inner(list(range(r,i+1))+["R"],a,b,X)
                    if (i,j)==(n,1):
                        value=(1/a[n]+1/b[1])*T*U
                    else:
                        B=tree(arc(n,i,j),lambda u,v:X[u,v])
                        value=(a[i]+b[j]-X[i,j])*T*U*B/(a[i]*b[j]*X[i,j])
                    check(f"cell match n={n} r={r} i={i} j={j} seed={seed}",
                          value,cells[j,i+2])

report={"passed":len(checks),"checks":checks,
        "scope":"All standard tree splitting positions at N=4..10, two exact rational samples; auxiliary elimination and every cell matched independently."}
Path(__file__).with_name("tree_recovery_checks.json").write_text(json.dumps(report,indent=2)+"\n")
print(json.dumps({"tree_recovery_checks_passed":len(checks)}))
