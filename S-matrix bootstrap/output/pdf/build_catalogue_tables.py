"""Generate report tables from the exact audit, retaining stable source IDs."""
import json
import re
from pathlib import Path
import sympy as s

ROOT=Path(__file__).parent
records=json.loads((ROOT/'catalogue_145_audit.json').read_text())
weight4=json.loads((ROOT/'seven_weight_four_audit.json').read_text())['restrictions']
for rec in records:
    if rec['id'] in weight4:
        rec['zero_D4']=weight4[rec['id']]['zero']
SYMS={f'X{i}{j}':s.Symbol(f'X{i}{j}') for i in range(1,9) for j in range(i+1,9)}

def tex(expr):
    out=s.latex(s.sympify(expr,locals=SYMS))
    return re.sub(r'X_\{(\d)(\d)\}',r'X_{\1\2}',out)

def eq(row):
    terms=[]
    for k,v in row.items():
        if not v:continue
        terms.append(('+' if v>0 else '-')+('' if abs(v)==1 else str(abs(v)))+f'X_{{{k}}}')
    return ''.join(terms).lstrip('+')+'=0'

def status(r):
    if r['first_obstruction']:
        return f"Fail $\\ap^{r['first_obstruction']}$"
    if r['all_order_certificate'] or r['id']=='Z6.6.13':return 'Exact zero'
    return 'Open after $\\ap^4$' if r.get('zero_D4') else 'Open after $\\ap^3$'

for rec in records:
    rec['native_verdict'] = ('fails_at_weight_' + str(rec['first_obstruction'])
        if rec['first_obstruction'] else 'exact_zero'
        if rec['all_order_certificate'] or rec['id']=='Z6.6.13' else 'unresolved_after_weight_4'
        if rec.get('zero_D4') else 'unresolved_after_weight_3')
    if rec['id']=='Z6.6.13':
        rec['additional_certificate'] = 'Regularized total derivative; see report Section 4.2 and check_lauricella_boundary.py'
    vals={k:s.sympify(v,locals=SYMS) for k,v in rec['substitutions'].items()}
    a,b,c,d,e=[vals[k] for k in ('X13','X24','X35','X14','X25')]
    cyclic=[a,b,c,d,e]
    hs=[]
    for i in range(5):
        z=cyclic[i:]+cyclic[:i]
        if s.expand(z[0]+z[4])==0 and s.expand(z[1]-z[3]-z[4])==0:
            hs.append(i+1)
    rec['five_planes']=hs
    assert bool(hs)==rec['five_zero'][0]
    if rec['n']==6:
        X=lambda i,j:vals.get(f'X{min(i,j)}{max(i,j)}',s.S.Zero)
        gs=[s.expand(X(i,j)+X(i+1,j+1)-X(i,j+1)-X(i+1,j)) for i,j in [(1,4),(2,4),(1,5),(2,5)]]
        C=s.expand(X(1,4)+X(3,6))
        if C!=0: idx=(0,0,0)
        else:
            idx=next(tuple(int(i==j) for i in range(3)) for j,g in enumerate(gs[1:]) if g!=0)
        rec['gamma_root']=[str(g) for g in gs]
        rec['root_nonzero_index']=idx

six=[r for r in records if r['n']==6]
table=['\\begin{longtable}{llll}',r'\toprule Locus & $D_{2,6}$ & $D_{3,6}$ & Full $Z_6$ \\ \midrule\endhead']
for r in six:
    d2='0' if r['zero_D2'] else r'\ne0'
    d3='0' if r['zero_D3'] else r'\ne0'
    table.append(f"{r['id']} & ${d2}$ & ${d3}$ & {status(r)} " + r"\\")
table+=['\\bottomrule','\\end{longtable}']
(ROOT/'six_point_summary.tex').write_text('\n'.join(table))

append=[r'\section{All 145 Catalogue Representatives}',
r"The equations below are transcribed from the recovered catalogue and checked independently by exact rational restriction. Stable IDs are preserved; their gaps are not missing entries. The $X$ equations are also the $S$ list under $X_{ij}=S_{\{i,\ldots,j-1\}}$. Five denotes the literal five-slot test, not a multiplicity reduction. $H_i$ refers to Table~\ref{tab:fiveplanes}.",
r'For each failed native test, the displayed rational witness lists all channels in lexicographic $(i,j)$ order. Its value is the first nonzero normalized coefficient $D_{r,n}$, with the factor $\zeta(r)\ap^r$ removed. The equations, zero checks, and witness arithmetic are exact. For six points, the root data are $(\gamma_{14},\gamma_{24},\gamma_{15},\gamma_{25})/\ap$; $\bm m$ exhibits a generically nonzero root certificate, not a nonzero complete summand.']
prev=None
for r in records:
    if r['n']!=prev:
        n=r['n'];prev=n
        bs=[f'X_{{{i}{j}}}' for i in range(1,n) for j in range(i+2,n+1) if (i,j)!=(1,n)]
        append += [f'\\subsection{{{n} Points}}',r'Witness channel order:',r'\[('+','.join(bs)+r').\]']
    st=status(r);five=','.join(f'$H_{i}$' for i in r['five_planes']) if r['five_planes'] else r'$A_5\not\equiv0$'
    append += [r'\Needspace{10\baselineskip}',f"\\paragraph{{{r['id']}.}} Rank {r['rank']}; native: {st}; five: {five}."]
    es=[eq(row) for row in r['rows']]
    lines=[' & '.join(es[i:i+2]) for i in range(0,len(es),2)]
    append += [r'\[\begin{array}{ll}',r'\\'.join(lines),r'\end{array}\]']
    if r['n']==6:
        gs=[tex(g) for g in r['gamma_root']]
        append += [r'{\small Root data: $('+r',\allowbreak '.join(gs)+r')$; $\bm m='+str(tuple(r['root_nonzero_index']))+r'$.\par}']
    if r['first_obstruction']:
        idx=1 if r['first_obstruction']==2 else 2
        vals=','.join(r['witness'].values())
        append += [r'{\small Witness: $('+vals+r')$; $D_{'+str(r['first_obstruction'])+','+str(r['n'])+'}='+tex(r['values'][idx])+r'$.}']
    elif r['id']=='Z6.6.13':append += [r'Exact certificate: the regularized total derivative in Section~\ref{sec:extra}.']
    elif r['all_order_certificate']:append += [r'Exact certificate: recursively apply the zero-adapted beta split to the indicated vanishing lower disk; see the machine-readable proof path.']
    else:append += [r'No all-order verdict is assigned: vanishing through weight four is not an exact-zero proof.']
append += [r'\section{Machine-Readable Reproduction}',r'The accompanying JSON contains the original rows, exact RREF parametrizations, all rational witnesses, $D_2,D_3$ restrictions at six points, five-slot tests, and recursive beta-split proof paths. Run the extractor with the bundled PDF Python runtime, then the audit and checker scripts with a Python installation containing SymPy and mpmath. The 145-class census is a census of the supplied finite list, not an exhaustive classification of all cubic or string zero varieties.']
(ROOT/'catalogue_145_appendix.tex').write_text('\n'.join(append))
(ROOT/'catalogue_145_audit.json').write_text(json.dumps(records,indent=2))
print('Generated tables for',len(records),'entries; exact native certificates',sum(bool(r['all_order_certificate']) or r['id']=='Z6.6.13' for r in records))
template=ROOT/'lauricella_145_zero_audit.template.tex'
if template.exists():
    document=template.read_text().replace('% SIX_POINT_TABLE', '\n'.join(table))
    document=document.replace('% CATALOGUE_APPENDIX', '\n'.join(append))
    (ROOT/'lauricella_145_zero_audit.tex').write_text(document)
