from pathlib import Path
import re
root=Path('/Users/zhi-zhenwang/Documents/ChatGPT/research sources')
s=(root/'tmp/sym2_restructure/prior_main.tex').read_text()
def take(a,b): return s[s.index(a):s.index(b)].strip()+'\n\n'
def demote(t):
    return t.replace('\\subsection{','\\subsubsection{').replace('\\section{','\\subsection{')
def read(name): return (root/'tmp/sym2_restructure'/name).read_text()
preamble=s[:s.index('\\title{')]
preamble=preamble.replace('DMVV and determinants','Construction and spectrum tests')
preamble=preamble.replace('Symmetric-square K3: DMVV and relative chiral boundaries','Constructing a (0,4) theory from symmetric-square K3')
front=r'''\title{\textbf{Towards a physical $(0,4)$ model\\from $\Sym^2(K3)$}\\[6pt]\large Established genera, chiral constructions, relative theories,\\and the remaining MSW matching problem}
\author{Research report prepared for Zhi-Zhen Wang}
\date{Reorganized 31 October 2026}
\begin{document}\maketitle
\begin{abstract}
The objective is to construct a two-dimensional $(0,4)$ theory built from the symmetric-square K3 sigma model and to compute its elliptic genus from physical data. We separate this existence question from the stronger identification with the $X_{10}$ MSW entropic sector proposed in the supplied notes. The compact $(4,4)$ DMVV genus is an exact starting point, but neither a local ALE rewriting nor a theta-character substitution specifies the new chiral theory. We organize the available methods into changes of fermion content, bundle/current-algebra constructions, and boundary constructions with three-dimensional inflow. An explicit parity orbifold has $(c_L,c_R)=(32,12)$ and a computable relative $(0,4)$ index, but differs from the corrected MSW target by $392E_4/\eta^8$. A tangent-coupled $D_{12}^{+}$ construction gives a separate formal geometric index, while fermion deletion exposes a nonzero target anomaly. We prove an obstruction to matching MSW with purely tangent-associated bundles on smooth $K3^{[2]}$. The report explains the status and physical information of each result, assesses both supplied notes as sources, and gives a concrete computation plan and reading guide for the missing microscopic and inflow data. A final microscopic realization of the specific MSW index is not established.
\end{abstract}
\clearpage\setcounter{tocdepth}{1}{\small\setlength{\parskip}{0pt}\tableofcontents}\clearpage
'''
intro=read('intro.tex')
inputs=r'''\section{Established inputs and the target to be matched}
\label{inputs}
The sources provide three different observables. The first is a calculable seed for our construction; the second is the proposed final matching target; the third is a related string construction that teaches useful geometric mechanisms. Keeping them distinct is necessary for interpreting theta factors and anomalies.

\subsection{The compact $(4,4)$ starting point}
Let $X=K3^{[2]}$ and $\mathcal T_X$ be the compact sigma model, or the symmetric orbifold including its twisted sectors. It has eight real coordinate bosons and eight real fermions of each chirality, hence $(c_L,c_R)=(12,12)$. With the RR trace and theta conventions of Appendix~\ref{appdmvv}, DMVV gives
\[
 Z_2(\tau,z)=\tfrac12 Z_1(\tau,z)^2+T_2Z_1(\tau,z)
 =\tfrac94\phi_{0,1}(\tau,z)^2+\tfrac34 E_4(\tau)\phi_{-2,1}(\tau,z)^2.
\]
Here $Z_1=2\phi_{0,1}$, $Z_2(\tau,0)=324$, and $z$ couples to $2J^3_{L,0}$. The Jacobi index is two. Appendix~\ref{appdmvv} derives this result from the four permutation traces and gives the exact theta/eta and character splittings. This fixes the reference spectrum and the tangent-bundle indices that will constrain every proposed modification; it does not fix a left-moving bundle for a new $(0,4)$ model.

'''
msw=take('\\section{The specific MSW target and its spectrum}','\\section{Testing the note\'s free-fermion GSO proposal}')
msw=msw.replace('\\section{The specific MSW target and its spectrum}','\\section{The MSW proposal: spectrum, observable, and corrected benchmark}')
msw=msw.replace('The recovered nine-page \\emph{Notes on the MSW CFT} supplies the missing target:', 'The nine-page \\emph{Notes on the MSW CFT} proposes a specific matching target:')
msw=msw.replace('The $D_{12}^{+}$ construction above is a useful smaller example; it is not the requested MSW sector, even before testing an index.', 'The identification of the entropic target with smooth $K3^{[2]}$ is a proposal to test, not a consequence of its dimension or right central charge. The $D_{12}^{+}$ construction studied later has a smaller left central charge and is a diagnostic example.')
inputs+=demote(msw)
hag=take('\\section{The Babak et al. result: source, correction, and comparison}','\\section{What a genuine')
hag=hag.replace('\\section{The Babak et al. result: source, correction, and comparison}','\\section{The Haghighat--Murthy--Vafa--Vandoren comparison}')
hag=hag.replace('The attachment instead writes','The first supplied note \\cite{symnote}, equation (5), instead writes')
inputs+=demote(hag)
inputs+=r'''\subsection{What we retain from the two supplied notes}
The first note \cite{symnote} motivates the local symmetric-product decomposition and the attempt to read a chiral theory from theta characters. Its duplication identities are useful; its compact normalization, the copied Haghighat numerator, and the interpretation of the local block need correction. The MSW note \cite{mswnote} supplies the fivebrane field counts, universal/entropic split, free-fermion proposal, and slab interpretation. Its historical $X_{10}$ formula has a published correction, and its bundle ranks, modular weights, and bulk normalizations require the qualifications given here. Appendix~\ref{sourceaudit} records these issues by source equation. We use the notes as research proposals and cite them explicitly; their assertions do not replace spectrum or anomaly checks.

'''
meaning=r'''\section{What theta/eta splitting and locality actually determine}
\label{meaning}
A useful splitting retains the spin structure, group holonomy, bundle representation, and trace insertion. These labels determine which fields contribute. An algebraic expansion into characters with all fugacities specialized can discard precisely that information.

'''
meaning+=take('\\section{What theta and eta factors actually count}','\\section{Exact theta/eta splitting with physical sector labels}').replace('\\section{What theta and eta factors actually count}','\\subsection{Oscillator and zero-mode interpretation}')
meaning+=r'''\subsection{From determinant factors to characters: what is lost}
Appendix~\ref{appcharacters} gives the exact expansion $Z_2=\sum_{a=O,V,S,C}A_a\chi_a^{D_4}$. It is an identity of indices, not a tensor factorization of the sigma model. For example $A_V$ has half-integral leading coefficient, and a theta identity allows coefficients to move between characters without changing $Z_2$. A replacement $D_4\to D_{12}$ acting only on characters therefore need not be well-defined on the original function.

There are four distinct groups to keep separate: the permutation/orbifold gauge group, tangent holonomy $Sp(2)$, an affine current or flavor algebra, and a dynamical three-dimensional gauge group. The same theta function can appear in several of their descriptions without identifying them. A physical gauge interpretation needs the group action, representations, level, global form, and which symmetry is actually gauged. The following local-to-global issue is a concrete instance of the same loss of data.

'''
# ALE fragment will be inserted once supplied.
meaning+=read('ale_explanation.tex') if (root/'tmp/sym2_restructure/ale_explanation.tex').exists() else '\n% ALE_FRAGMENT_PLACEHOLDER\n'
methods=r'''\section{Construction methods: changing the left sector}
\label{methods}
We have tried three types of operation. Adding a sector is controlled but changes the spectrum; removing fermions changes the anomaly; replacing their free-field description by a chiral extension changes locality and operator content. None of these operations is implied by a theta identity. The geometric and relative descriptions organize the additional data needed to make them physical.

'''
methods+=demote(take('\\section{The spectrum ledger and the','\\section{What the chiral classifications contribute}'))
methods=methods.replace('\\subsection{The spectrum ledger and the \\texorpdfstring{$(0,2)$}{(0,2)} intermediate description}', '\\subsection{Field content and the $(0,2)$ starting description}')
methods=methods.replace('Add sixteen real left fermions &24&8&20&12&$T^{1,0}X\\oplus\\mathcal O^8$\\\\','Add sixteen real left fermions &24&8&20&12&$T^{1,0}X\\oplus\\mathcal O^8$\\\\\nAdd forty real left fermions &48&8&32&12&$T^{1,0}X\\oplus\\mathcal O^{20}$\\\\')
methods+=r'''\subsection{Geometric coupling supplies data that a scalar genus omits}
For a left Fermi bundle $E$, the geometric oscillator expression replaces the exterior-power factors of $TX$ by those of $E$ while leaving the bosonic symmetric powers attached to $TX$; see \eqref{bundle}. Its Chern character must be inserted \emph{before} the target integral. Consequently one cannot generally divide an already integrated K3 genus by a free-fermion character and then multiply by another one.

With $r=\operatorname{rk}_{\mathbb C}E$ and $c_1(E)=c_1(TX)=0$, the anomaly is
\[
 I_4=\ch_2(E)-\ch_2(TX)-\frac{r-4}{24}p_1(T\Sigma).
\]
The first two terms involve the target connection pulled back to the worldsheet, whereas the last is gravitational. Without additional inflow or sources, the target term must cancel. A fibered current algebra generalizes $E$ to an entire graded chiral state bundle, with an embedding level and an anomaly condition \cite{distlersharpe}. Hyperholomorphic coupling is a geometric route toward right $(0,4)$ supersymmetry, but does not by itself prove an interacting conformal fixed point. This method lets us compute meaningful characteristic indices and compare embeddings before claiming a complete CFT.

'''
methods+=demote(take('\\section{What the chiral classifications contribute}','\\section{An explicit relative'))
methods=methods.replace('The new exact construction below makes this distinction operational','The exact GSO construction in section~\\ref{gsosection} makes this distinction operational')
methods+=r'''\subsection{Changing a boundary extension instead of giving fermions a mass}
A concrete mechanism comes from two spin boundary choices of the same $D_{8,1}\oplus D_{4,1}$ CS parent. One gives $E_8\otimes F^8$, the other $D_{12}^{+}$. Both chiral sectors have $c=12$, but the first has eight weight-$1/2$ free-fermion fields and the second has none. Their unrefined NS characters differ exactly by eight, while their Ramond supertraces are respectively zero and $24$ in the stated parity convention; see Appendix~\ref{eightmechanism} and \cite{knoy,bltz}.

This is a realization of the proposed removal of free-fermion generators with their anomaly and central charge retained in a different chiral theory. It supplies an operation on specified bulk/boundary data. To use it for tangent fermions on $X$, we must also couple the chosen extension to the actual tangent connection and check global sewing; it is not an established mass deformation of $\mathcal T_X$.

'''
results=r'''\section{Computed candidates and what each result establishes}
\label{results}
The calculations below answer different questions. The GSO orbifold is an actual CFT with the required MSW central charges but the wrong protected index. The $D_{12}^{+}$ fiber calculation tests a coupled chiral mechanism at smaller central charge. The deletion calculation diagnoses why a superficially simpler model is anomalous. Their values should not be added together as independent physical sectors.

'''
gso=take('\\section{Testing the note\'s free-fermion GSO proposal}','\\section{What the chiral classification can and cannot repair}')
gso=gso.replace('The total free-fermion even algebra is', 'The local chiral free-fermion fiber has even algebra')
gso=gso.replace('With the anomaly-free GSO phases just specified, this is an exact finite orbifold, and', 'For the standard diagonal left parity of the compact $(4,4)$ seed, with all forty spectator fermions included and the anomaly-free GSO phases just specified, this is an exact finite orbifold, and')
results+=demote(gso)
results+=r'''\subsection{A tangent-coupled $D_{12}^{+}$ candidate}
The second route fixes $V_8$ as the actual tangent representation and couples the $D_{4,1}$ part of a $D_{8,1}\oplus D_{4,1}$ parent to the $Sp(2)$ connection. A different spin extension reorganizes the original tangent fermions and an added $E_8$ into $D_{12}^{+}$. Both choices have $(c_L,c_R)=(20,12)$ and the same local target anomaly; the latter is canceled by the right tangent fermions. The target is retained while the left graded bundle changes.

The two geometric Ramond indices are
\[
 \mathcal J_A=324\frac{E_4}{\eta^8},\qquad
 \mathcal J_B=-36\frac{E_4}{\eta^8}.
\]
Appendix~\ref{fiberindex} derives these from bundle branching and half-period specializations of the DMVV genus. This is an exact characteristic-index calculation, not a proof of a complete interacting sigma-model fixed point. It demonstrates that equal local anomalies and central charges leave substantial index information undetermined. It also supplies a reproducible way to couple characters to geometry, rather than replacing characters after integration. This smaller model cannot be the $(32,12)$ MSW entropic theory.

\subsection{Deleting the eight left tangent fermions}
Deletion leaves eight coordinate bosons and eight right fermions, with field counts $(c_L,c_R)=(8,12)$. Its anomaly contains
\[
 I_4^{\rm del}=c_2(TX)+\tfrac16p_1(T\Sigma),\qquad
 \int_Xc_2(TX)^2=828\ne0.
\]
The formal oscillator index is
\[
 Z_{\rm del}^{\rm formal}=\frac{23E_2^2+E_4}{8\eta^8}
 =q^{-1/3}(3-84q+780q^2+\cdots).
\]
The $E_2$ dependence is a target-anomaly diagnostic: it is not cured by a gravitational phase alone. Appendix~\ref{deletion} derives the expression and the determinant-line inflow it would require. Replacing $E_2$ by its nonholomorphic completion is a mathematical operation, not a derivation of the missing physical boundary theory. Thus this route identifies required inflow data rather than delivering the final genus.

\subsection{How these results advance the construction}
The exact GSO result proves that the right supersymmetry, required central-charge budget, and a relative completion can coexist. Its first nontrivial coefficient rules out the proposed MSW identification. The fibered calculation shows how the tangent representation controls a character replacement and why matching anomalies is weaker than matching spectra. Deletion locates a target-dependent obstruction that any alternative bulk/interface mechanism must carry. Section~\ref{mswclassification} turns these tests into a restriction on an entire class of possible constructions.

'''
relative=read('relative_main.tex')
relative+=demote(take('\\section{The MSW charge lattice and the actual three-dimensional bulk}','\\section{The note\'s orbifold-anomaly argument'))
relative=relative.replace('The MSW charge lattice and the actual three-dimensional bulk','The MSW charge-lattice bulk and remaining inflow')
relative+=demote(take('\\section{The note\'s orbifold-anomaly argument','\\section{What is established after incorporating the note}'))
obstructions=take('\\section{What the chiral classification can and cannot repair}','\\section{The MSW charge lattice and the actual three-dimensional bulk}')
obstructions=obstructions.replace('\\section{What the chiral classification can and cannot repair}','\\section{Spectrum matching: obstructions to the proposed MSW realization}')
roadmap=read('roadmap.tex')
refs=read('reference_guide.tex') if (root/'tmp/sym2_restructure/reference_guide.tex').exists() else '\n% REFERENCE_GUIDE_PLACEHOLDER\n'
appendices=r'''\clearpage\appendix
\section{Compact DMVV derivation and physical theta/eta splitting}
\label{appdmvv}
This appendix supplies the derivations used in sections~\ref{inputs}--\ref{meaning}. All formulas here refer to the compact $(4,4)$ trace until a different construction is explicitly specified.

'''
appendices+=demote(take('\\section{Observable and conventions}','\\section{What theta and eta factors actually count}'))
appendices+=demote(take('\\section{Exact theta/eta splitting with physical sector labels}','\\section{The Babak et al. result: source, correction, and comparison}'))
appendices=appendices.replace('\\subsection{An explicit specialized', '\\label{appcharacters}\n\\subsection{An explicit specialized')
appendices+=r'''\section{Relative WZW boundary characters and modular data}
\label{apprelative}
The explicit spectator construction used in section~\ref{relativeconstruction} is presented here with all sector and trace conventions. It illustrates a relative theory without identifying it with the MSW model.

'''
appendices+=demote(take('\\section{An explicit relative','\\section{A direct mechanism: eight free fermions disappear'))
appendices+=take('\\section{A direct mechanism: eight free fermions disappear','\\section{Actual deletion: a target anomaly and a calculable formal index}')
appendices=appendices.replace('nor is it the meromorphic MSW expression \\eqref{babak}', 'nor is it the meromorphic D3-string expression \\eqref{babak}')
appendices+=take('\\section{Actual deletion: a target anomaly and a calculable formal index}','\\clearpage\n\\part*{Comparison with the recovered MSW note}')
appendices+=r'''\section{Source assessment and reproducibility}
\label{sourceaudit}
\subsection{First supplied note: \texttt{symk3eg.pdf}}
The two-page working note \cite{symnote} is assessed equation by equation below. Its local-genus proposal is addressed in detail in section~\ref{alequestion}.
'''
audit=take('\\section{Audit of the attachment and how to use the result}','\\clearpage\n\\part*{Extension: constructing a chiral boundary theory}')
audit=audit[audit.index('\\begin{enumerate}'):]
appendices+=audit
appendices+=r'''\subsection{Second supplied note: \emph{Notes on the MSW CFT}}
The nine-page note \cite{mswnote} supplies the correct structural motivation for the MSW field budget and relative factorization. Equation (2.8) uses the historical $X_{10}$ formula; the corrected polar data and its special-point origin are in section~\ref{mswtarget}. The symbol $r$ counts chiral bosonic central charge, or complex Fermi rank, and therefore corresponds to $2r$ real fermions. After (3.3), the weight of $\eta^{r+4N}\mathcal J$ is $r/2+2N$. Equal K3 indices in (3.13)--(3.19) do not identify the two underlying gauge theories. The proposed three-dimensional interpretation needs the integral lattice matrix, characteristic/spin refinement, and remaining gravitational inflow of section~\ref{mswbulk}. Finally, its section 4 checks diagonal torus inversion, whereas the symmetric-square Kummer model requires the larger group tested in section~\ref{recoveredanomaly}. These corrections delimit the proposal; they do not negate the existence of the MSW theory.

\subsection{Verification and source provenance}
'''
verification=take('\\section{Verification and source provenance}','\\begin{thebibliography}{99}')
verification=verification[verification.index('\n')+1:]
verification=verification.replace('\\section{Checks for the new constructions}','\\subsubsection{Character, geometric, and anomaly checks}').replace('\\section{Checks specific to the recovered note}','\\subsubsection{MSW and GSO checks}')
verification=verification.replace('The extension includes','The accompanying files include')
appendices+=verification
bib=s[s.index('\\begin{thebibliography}{99}'):]
bib=bib.replace('\\bibitem{mswnote}', '\\bibitem{symnote} User-supplied two-page working note, \\emph{Symmetric-product K3 elliptic genus and theta/eta splitting} (descriptive title), file \\texttt{symk3eg.pdf}; especially equations (3), (5)--(8), and (9)--(14). Authorship and date not supplied.\n\\bibitem{mswnote}')
for extra in ['new_bib.tex','new_bib_ale.tex']:
    if (root/'tmp/sym2_restructure'/extra).exists():bib=bib.replace('\\end{thebibliography}',read(extra)+'\n\\end{thebibliography}')
text=preamble+front+intro+inputs+meaning+methods+results+relative+obstructions+roadmap+refs+appendices+bib
# Remove obsolete chronology and fix source attributions.
text=text.replace('The supplied two-page \\texttt{symk3eg.pdf}', 'The supplied two-page note \\cite{symnote}')
text=text.replace('the supplied note\'s equations (9)--(14)', 'equations (9)--(14) of the supplied note \\cite{symnote}')
text=text.replace('The recovered nine-page \\emph{Notes on the MSW CFT}', 'The nine-page \\emph{Notes on the MSW CFT} \\cite{mswnote}')
text=text.replace('The attachment uses the opposite sign', 'The first note \\cite{symnote} uses the opposite sign')
text=text.replace('The note\'s $r=24$ counts the extra chiral bosonic central charge. In a complex-Fermi description it means 24 complex, or 48 real, left fermions.', 'The note\'s $r=24$ counts the extra chiral bosonic central charge. A free-fermion replacement with the same central charge uses 24 complex, or 48 real, left fermions. Equivalence to the bosonic presentation requires the correct lattice, spin extension, and couplings; it does not follow from counting.')
text=text.replace('The full theory has eight real bosons', 'The compact $(4,4)$ theory has eight real bosons')
text=text.replace('\\cite{firstnote}', '\\cite{symnote}')
text=text.replace('\\label{localargument}', '\\label{alequestion}\\label{localargument}')
text=text.replace('\\label{appcharacters}\n\\subsection{An explicit specialized \\texorpdfstring{$SO(8)_1$}{SO(8) level-one} character expansion}', '\\subsection{An explicit specialized \\texorpdfstring{$SO(8)_1$}{SO(8) level-one} character expansion}\n\\label{appcharacters}')
text=text.replace('Finite-index gluing of $\\Lambda$ and its orthogonal complement organizes the theta decomposition;', 'For the free charge lattice, with the primitive embedding and any torsion or finite-index corrections specified, gluing of $\\Lambda$ and its orthogonal complement organizes the theta decomposition;')

text=text.replace('At a generic smooth K3 sigma-model point, the tangent fermions', 'At a generic smooth $K3^{[2]}$ sigma-model point, the tangent fermions')
text=text.replace('The symbol $r$ counts chiral bosonic central charge, or complex Fermi rank, and therefore corresponds to $2r$ real fermions.', 'The symbol $r$ counts chiral bosonic central charge; a free-fermion replacement with the same central charge has $r$ complex or $2r$ real fermions. This count does not establish equivalence without a lattice, spin extension, and coupling.')
text=text.replace('With the spin-structure convention of the note and the $H_i$ of \\eqref{halfperiodindices}, the resulting geometric index is', 'Use the spin-structure convention of the note and the half-period blocks\n\\[\n H_2=Z_2(\\tau,\\tfrac12),\\qquad\n H_3=q^{1/2}Z_2(\\tau,\\tfrac{\\tau+1}{2}),\\qquad\n H_4=q^{1/2}Z_2(\\tau,\\tfrac\\tau2).\n\\]\nTheir geometric derivation is in Appendix~\\ref{fiberindex}. The resulting protected index is')
text=text.replace('The spectral-flow factors $q^{N/4}=q^{1/2}$ in the note are correct and must be kept. With $a,b,c$ as in \\eqref{Hexplicit}, the numerator in \\eqref{freegsohalf} is $a^5H_2+c^5H_4+b^5H_3$. Using $b=a+c$ and $16\\eta^{12}=abc$ gives', 'The spectral-flow factors $q^{N/4}=q^{1/2}$ in the note are correct and must be kept. Substituting the compact DMVV genus into these blocks and using the theta identities in Appendix~\\ref{fiberindex} gives')

(root/'output/pdf/sym2_k3_dmvv/main.tex').write_text(text)
print('Wrote',len(text.splitlines()),'lines,',len(text.split()),'words')
