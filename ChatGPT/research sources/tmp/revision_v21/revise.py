from pathlib import Path
import re,difflib
out=Path('output/revision_v21')
v20=Path('output/revision_v20/Universal_Exact_Splitting_PRL_v20.tex').read_text()
v18=Path('output/revision_v20/source_v18.tex').read_text()
assert not (out/'Universal_Exact_Splitting_PRL_v21.tex').exists(), 'Do not overwrite an existing v21'
def eq(label):
 p=v18.index('\\label{'+label+'}')
 m=list(re.finditer(r'\\begin\{equation\}',v18[:p]))[-1]
 e=v18.index('\\end{equation}',p)+len('\\end{equation}')
 return v18[m.start():e]
def appstart(t,letter):
 p=t.index('\\section*{Appendix '+letter+':')
 return t.rfind('\\setcounter{equation}',0,p)
g=v18[appstart(v18,'G'):appstart(v18,'H')]
g=g[:g.index('% Replacement Appendix H.')].rstrip().removesuffix('\\par').rstrip()
# Remove boundary-specific power counting while preserving attachment rule and mountain argument.
a=g.index('Every zero prefactor of the cubic boundary and mountain formulas is invariant.')
b=g.index('Let $h_{uv}$',a)
g=g[:a]+r'''The mountain numerator is invariant under the shifts used in G.5:
\begin{equation}
 \Delta_\delta(Y_i^++Y_j^--X_{ij})
 =\frac\delta2\bigl[(s_i-1)+(s_j+1)-(s_i+s_j)\bigr]=0.
\end{equation}
'''+g[b:]
a=g.index('A proper separating boundary term'); b=g.index('For a mountain term',a); g=g[:a]+g[b:]
g=g.replace('\\subsection*{G.5. Explicit projected identities}','\\subsection*{G.5. The projected mountain identity and a cut check}')
a=g.index('For the boundary identity,'); b=g.index('For the mountain use independent copies',a); g=g[:a]+g[b:]
a=g.index('For $n=6,r=3$,'); b=g.index('As a physical-cut check,',a); g=g[:a]+g[b:]
g=g.replace('As a physical-cut check, only the even-puncture sector has simultaneous unshifted poles at $Y_1,Y_3$ for a four-point parent. Projecting Eq.~\\eqref{app:boundary-doublecut} gives',r'''For a four-point parent, the direct cubic sum has the simultaneous radial residue
\begin{equation}
 \mathop{\rm Res}_{Y_1=0}\mathop{\rm Res}_{Y_3=0}\I_4^{(1)}
 =\left(\frac1{X_{13}}+\frac1{Y_2}\right)
  \left(\frac1{X_{31}}+\frac1{Y_4}\right).
\end{equation}
The radial subsets containing $1,3$ leave two independent four-point trees. Only the even-puncture sector keeps both cut channels unshifted. Applying the parity shift and the $\delta^4$ rescaling gives''')
g=g.replace('inverse-KLT','inverse KLT').replace('Inverse-KLT','Inverse KLT')
s=v20[:appstart(v20,'F')]+g+'\n\n'+v20[appstart(v20,'H'):]
old='A complementary boundary-zero identity, with lower loops and opened trees, is proved in Appendix~F.'
new='The one-loop zeros treated here are mountain zeros. Boundary zeros also lead to splittings involving subsurfaces and the original surface; we leave their detailed treatment to future work.'
assert s.count(old)==1; s=s.replace(old,new)
s=s.replace('A sine deformation of the wider boundary identity is not asserted here.', 'Extending the sine construction to boundary zeros remains open.')
s=s.replace('Apply the parity shift to the cubic surface identities and rescale by', 'Apply the parity shift to the cubic mountain identity and rescale by')
s=s.replace('It also gives the boundary projection and a two-particle-cut check.', 'It also gives a two-particle-cut check.')
s=s.replace('Proofs and explicit examples are in the Supplemental Material.', 'The Supplemental Material gives the classical and surface proofs and explicit examples.')
a=s.index('\\section{Scalar string disk splitting}'); b=s.index('\\section{Classical origin',a)
disk=r'''\section{Scalar string disk splitting}\label{sec:disk}
Scalar disks provide a worldsheet realization of the zero factors. We use the normalization
\begin{equation}
Z_3=1,\qquad Z_4(\alpha';s,t)=\alpha'\B(\alpha's,\alpha't),
\label{disk-seeds}
\end{equation}
where $\B$ is the Euler beta function. In fan coordinates the matching-order disk integral is~\cite{hidden,openstring,stringyforms}
'''+eq('app:disk-fan').replace('app:disk-fan','disk-fan')+r'''
The integral is first defined in a convergence region and then continued meromorphically. Choose $3\leq j\leq n-1$ and the rectangle $\mathcal R_j=\{(u,v):1\leq u\leq j-2,\ j\leq v\leq n-1\}$. Only its polynomials depend on $y_j$. Define $\mathcal P_{\boldsymbol\ell}$ by inserting $\prod_{(u,v)\in\mathcal R_j}V_{uv}^{\ell_{uv}}$ into the same integral, where
\begin{equation}
 V_{uv}=\frac{y_jF_{u,j-1}\prod_{w=j+1}^{v}y_w}{F_{uv}},
 \qquad F_{u,u+1}=1.
 \label{disk-insertion}
\end{equation}
A total derivative in $y_j$ gives the ordinary-zero identity
\begin{equation}
 Z_n=\frac1{X_{1j}}\sum_{(u,v)\in\mathcal R_j}
 c_{uv}\mathcal P_{\boldsymbol e_{uv}},
 \label{disk-ordinary}
\end{equation}
with $\boldsymbol e_{uv}$ the unit multi-index. Each insertion is a complete disk with integer shifts of its channel exponents. Equation~\eqref{disk-ordinary} exposes every ordinary rectangular-zero condition without imposing it.

For a prescribed integer zero $\alpha'c_{uv}=-N_{uv}$, $N_{uv}\geq0$, iterating the same parameter-shift relation extracts factors $\alpha'c_{uv}+N_{uv}$. Expanding the shifted integrals then organizes the result into a generally infinite sum of products of complete lower disks, of sizes $4,j,n-j+2$. The products carry shifted channels and kinematic weights. A zero follows when all extracted factors vanish and their continued coefficients are regular. Restricted rectangular products and integer zeros~\cite{hidden,allsplits,integerrectangles}, as well as generic lower-disk recursions~\cite{openstring}, provide the corresponding special cases. Keeping only $c_{1j}$ unrestricted in the ordinary rectangle recovers the single $Z_4Z_jZ_{n-j+2}$ product.

The fixed-channel $\alpha'\to0$ limit recovers Eq.~\eqref{tree} at every multiplicity after resummation and regrouping. Resummation is essential: already at five points, the infinite tail has a nonzero limit although each fixed positive level vanishes. Fixed nonzero-integer zero loci instead move to channels of order $1/\alpha'$.

These disk identities concern tree-level worldsheets. A full annulus amplitude must satisfy further constraints that are not fixed by the scalar surface identities established here. Constructing that amplitude remains a problem for future work.

'''
s=s[:a]+disk+s[b:]
s=s.replace('for every rectangle (Appendix~C.6).', 'for every rectangle.')
s=s.replace('Finally, extending the scalar surface identities to complete loop string amplitudes requires additional input. The residue compatibility established here provides a concrete constraint for that still-open construction.', 'Finally, the one-loop results concern mountain zeros of scalar surface functions. Boundary zeros also admit splittings involving subsurfaces and the original surface; their detailed treatment remains for future work. The disk construction and radial-residue compatibility give useful starting points for a full annulus amplitude, but many constraints on that amplitude remain unfixed by the present results. We leave this construction to future work.')
s=s.replace('% Revision v20: v19 main text; compressed v18 appendices. C and G are temporarily omitted; their main-text references are retained.', '% Revision v21: old C and F removed; old G restored with boundary-dependent passages adapted. Retained appendices A,D,E,G,H are numbered A,B,C,D,E.')
# Renumber only human-facing references/headings and equation display prefixes, leaving stable labels intact.
mp={'D':'B','E':'C','G':'D','H':'E'}
s=re.sub(r'(Appendix[~ ])([DEGH])(?=[.: }])',lambda m:m[1]+mp[m[2]],s)
s=re.sub(r'(\\subsection\*\{)([DEGH])(\.)',lambda m:m[1]+mp[m[2]]+m[3],s)
s=re.sub(r'(?<![A-Za-z:])([DEGH])\.([1-9])',lambda m:mp[m[1]]+'.'+m[2],s) if False else s
# Inline subsection references are confined to appended prose; headings already changed.
a=s.index('\\clearpage'); front=s[:a]; tail=s[a:]
# Explicit known references from the retained/recovered texts.
for oldref,newref in [('of E.1','of C.1'),('from E.1','from C.1'),('recovering E.1','recovering C.1'),('while E.2','while C.2'),('in G.5','in D.5')]: tail=tail.replace(oldref,newref)
# New E (old H) contains bare E.1 in two places handled above.
s=front+tail
s=re.sub(r'(\\renewcommand\{\\the(?:H)?equation\}\{)([DEGH])(\\arabic)',lambda m:m[1]+mp[m[2]]+m[3],s)
assert 'Appendix~F' not in s
assert not re.search(r'inverse-KLT',s,re.I)
refs=set(re.findall(r'\\(?:eqref|ref)\{([^}]+)\}',s)); labels=set(re.findall(r'\\label\{([^}]+)\}',s))
print('Missing labels:',sorted(refs-labels)); assert not refs-labels
(out/'Universal_Exact_Splitting_PRL_v21.tex').write_text(s)
(out/'v20_to_v21.diff').write_text(''.join(difflib.unified_diff(v20.splitlines(True),s.splitlines(True),fromfile='v20',tofile='v21')))
(out/'restored_G_from_v18_before_adaptation.tex').write_text(v18[appstart(v18,'G'):appstart(v18,'H')])
print('Created v21; retained appendix headings:')
print('\n'.join(re.findall(r'\\section\*\{Appendix[^\n]+',s)))
