from pathlib import Path
import difflib,re,json
src=Path('output/revision_v21/Universal_Exact_Splitting_PRL_v21.tex').read_text()
p=Path('output/revision_v22/Universal_Exact_Splitting_PRL_v22.tex')
assert not p.exists(), 'Preserve any existing version'
s=src; edits=[]
def replace(old,new,where):
 global s
 assert s.count(old)==1,(where,s.count(old))
 s=s.replace(old,new); edits.append({'section':where,'before':old,'after':new})
replace('Boundary zeros also lead to splittings involving subsurfaces and the original surface; we leave their detailed treatment to future work.', 'The corresponding boundary-zero splittings involve both subsurfaces and the original surface and lie outside the present analysis.', 'II.B: boundary-zero scope sentence')
old=r'''For a prescribed integer zero $\alpha'c_{uv}=-N_{uv}$, $N_{uv}\geq0$, iterating the same parameter-shift relation extracts factors $\alpha'c_{uv}+N_{uv}$. Expanding the shifted integrals then organizes the result into a generally infinite sum of products of complete lower disks, of sizes $4,j,n-j+2$. The products carry shifted channels and kinematic weights. A zero follows when all extracted factors vanish and their continued coefficients are regular. Restricted rectangular products and integer zeros~\cite{hidden,allsplits,integerrectangles}, as well as generic lower-disk recursions~\cite{openstring}, provide the corresponding special cases. Keeping only $c_{1j}$ unrestricted in the ordinary rectangle recovers the single $Z_4Z_jZ_{n-j+2}$ product.'''
new=r'''The generally infinite lower-disk series below is evaluated in a common convergence region and continued meromorphically. It gives a rectangular zero when all displayed zero factors vanish and their continued coefficients are regular.

For a prescribed integer zero $\alpha'c_{uv}=-N_{uv}$, $N_{uv}\geq0$, parameter shifts extract the factors $\alpha'c_{uv}+N_{uv}$. Expanding the shifted disks gives the lower-disk representation below. It includes the known restricted rectangular products and integer zeros~\cite{hidden,allsplits,integerrectangles} and is related to generic lower-disk recursions~\cite{openstring}. Keeping only $c_{1j}$ unrestricted in the ordinary rectangle recovers the single $Z_4Z_jZ_{n-j+2}$ product.
\begin{equation}
\begin{aligned}
Z_n={}&\sum_{(u,v)\in\mathcal R_j}
\underbrace{(\alpha'c_{uv}+N_{uv})}_{\text{zero factor}}\\
&\quad\times\sum_\nu w_{uv,\nu}\,
\underbrace{[Z_4\,Z_j\,Z_{n-j+2}]_{uv,\nu}}_{\text{complete lower disks}}.
\end{aligned}
\label{disk-schematic}
\end{equation}
Here $\nu$ collects integer expansion indices, $w_{uv,\nu}$ is the kinematic weight, and the bracket denotes a product evaluated at shifted channels. Equation~\eqref{disk-schematic} reorganizes the matching-order integral~\eqref{disk-fan} so that its rectangular zero is explicit. For $N_{uv}=0$, Eq.~\eqref{disk-ordinary} first extracts the factors $c_{uv}$ through shifted parent disks; Eq.~\eqref{disk-schematic} resolves their coefficients into complete lower-disk products. Iterating the parameter shifts extends this structure to the integer-zero factors shown above.'''
replace(old,new,'V: convergence, integer-zero paragraph, restored schematic formula and explanation')
replace('These disk identities concern tree-level worldsheets. A full annulus amplitude must satisfy further constraints that are not fixed by the scalar surface identities established here. Constructing that amplitude remains a problem for future work.', 'Extending these tree-level disk identities to a full annulus amplitude requires further input: many constraints remain undetermined by the scalar surface identities.', 'V: annulus closing paragraph')
replace('Finally, the one-loop results concern mountain zeros of scalar surface functions. Boundary zeros also admit splittings involving subsurfaces and the original surface; their detailed treatment remains for future work. The disk construction and radial-residue compatibility give useful starting points for a full annulus amplitude, but many constraints on that amplitude remain unfixed by the present results. We leave this construction to future work.', 'A detailed account of boundary-zero splittings would broaden the surface picture developed here for mountain zeros. At the string level, the disk construction and radial-residue compatibility offer starting points for a full annulus amplitude. Determining the remaining constraints needed for that construction is an open problem.', 'VIII: closing boundary-zero and annulus sentences')
p.write_text(s)
Path('output/revision_v22/v21_to_v22.diff').write_text(''.join(difflib.unified_diff(src.splitlines(True),s.splitlines(True),fromfile='v21',tofile='v22')))
Path('output/revision_v22/exact_edits.json').write_text(json.dumps(edits,indent=2))
# Reverse every allowed edit to prove byte-for-byte source preservation elsewhere.
check=s
for e in reversed(edits):
 assert check.count(e['after'])==1
 check=check.replace(e['after'],e['before'])
assert check==src
labels=re.findall(r'\\label\{([^}]+)\}',s); refs=re.findall(r'\\(?:eqref|ref)\{([^}]+)\}',s)
assert len(labels)==len(set(labels)) and set(refs)<=set(labels)
assert not re.search('inverse-KLT',s,re.I)
print('Exactly four scoped edit blocks; reversing them reproduces v21 byte for byte. References resolve. Appendices unchanged.')
