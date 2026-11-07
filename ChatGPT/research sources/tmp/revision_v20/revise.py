from pathlib import Path
import re,difflib,json
out=Path('output/revision_v20')
s=(out/'source_v18.tex').read_text(); main=(out/'source_v19_main.tex').read_text().replace('\\end{document}','').rstrip()
start=s.index('\\clearpage',s.index('\\end{thebibliography}'))
base=main+'\n\n'+s[start:]
(out/'baseline_v19_with_v18_appendices.tex').write_text(base)
def eq(label):
 p=s.index('\\label{'+label+'}')
 matches=list(re.finditer(r'\\begin\{(equation|align)\}',s[:p]))
 m=matches[-1]; end=s.index('\\end{'+m[1]+'}',p)+len('\\end{'+m[1]+'}')
 return s[m.start():end]+'\n'
def head(letter,title,label):
 return '\n\\setcounter{equation}{0}\n\\renewcommand{\\theequation}{'+letter+'\\arabic{equation}}\n\\renewcommand{\\theHequation}{'+letter+'\\arabic{equation}}\n\\phantomsection\\label{'+label+'}\n\\section*{Appendix '+letter+': '+title+'}\n'
def block(letter,nextletter):
 p=s.index('\\section*{Appendix '+letter+':'); a=s.rfind('\\setcounter{equation}',0,p)
 q=s.index('\\section*{Appendix '+nextletter+':'); b=s.rfind('\\setcounter{equation}',0,q)
 return s[a:b].rstrip().removesuffix('\\par').rstrip()+'\n'
A=head('A','Classical splitting and selection of the scalar theory','appendix:klt')+r'''
The classical construction gives both the splitting identity and, within the nonderivative scalar class specified below, a selection principle for inverse KLT.

\subsection*{A.1. Cubic source and response}
\phantomsection\label{appendix:cubic-eom}
Section~\ref{sec:classical} derives the marked-current equation and its source. Here we specify the interacting inverse needed to complete that argument. With $J_{a,a+1}=1$, the ordinary currents satisfy
'''+eq('cubic-eom')+r'''
Let $H=\mathscr D-\mathscr V$, where $(\mathscr D W)_{ak}=X_{ak}W_{ak}$ and $\mathscr V$ is the sum of the two branch-attachment operators in Eq.~\eqref{classical-marked-main}. The product $W^{(0)}_{ak}=J_{aj}J_{j-1,k}$ counts the marked incoming wave once. Its mismatch is
'''+eq('source')+r'''
The source vanishes on one-sided intervals. With no extra incoming wave, $W=W^{(0)}+H^{-1}\sigma$, where
'''+eq('app:response-series')+r'''
Each factor of $\mathscr V$ attaches a complete branch and enlarges the interval, so the series terminates at fixed multiplicity. The trial product has no total outgoing pole. After root amputation, a proper source interval contributes its complete outside current; the full interval has unit outside response. Thus
'''+eq('source-three')+r'''
This proves Eq.~\eqref{tree}, including the full-interval term without division by $X_{1n}=0$. On a regular rectangle every source vanishes, and so does the amputated amplitude.

\subsection*{A.2. Inverse KLT source and complete amplitudes}
The function $\F_{\lambda,n}$ is the matching-order entry of the inverse string KLT kernel, with $\lambda=\pi\alpha'$ and $\F_{\lambda,3}=1$. Matrix inversion acts on independent ordering bases before this entry is selected~\cite{Mizera,intersection}.
Start from the scalar generating equation
'''+eq('app:eom')+r'''
Here $D_\tau(0)=0$, $D_\tau'(0)=1$, and the ordered $m$-point contact is $\tau^{m-3}$. Write $U=\Phi/(1-\tau\Phi)$. The variation $\delta\mathcal V[\chi]=U\chi+\chi U+\tau U\chi U$ attaches complete branches on either or both sides of the marked line. Define $\J_\tau[P]=\A_\tau[P]/D_\tau(X_{p_1p_m})$, with unit full-interval outside response. The source is
'''+eq('app:source')+eq('app:amplitude')+r'''
Requiring this source to vanish when $X_{ak}=X_{aj}+X_{j-1,k}$ gives $D_\tau(x+y)=D_\tau(x)+D_\tau(y)+\tau D_\tau(x)D_\tau(y)$. Differentiation at $y=0$ fixes
'''+eq('app:exponential')+r'''
This step assumes the stated generating equation; subsection A.3 gives the broader necessity argument. At $\tau=2i\lambda$, $D_\tau(X)=e^{i\lambda X}\sin(\lambda X)/\lambda$, and the source bracket becomes
'''+eq('app:sin-source')+r'''
Its phase cancels those of the three attachments. The full-interval attachment is amputated before setting $X_{1n}=0$.

To identify the complete lower amplitudes, use $D_\tau(X)^{-1}=\lambda\cot(\lambda X)-\tau/2$ and set $\Psi=\Phi+\tau\mathcal V/2$. Then
\begin{equation}
\begin{aligned}
\Psi&=\Phi_0+\lambda\cot\!\bigl(\lambda(-\Box)\bigr)\mathcal V,\\
\Psi^2&=\mathcal V-\lambda^2\mathcal V^2,
\end{aligned}
\label{app:quadratic}
\end{equation}
where $\Phi_0$ contains the incoming free waves. The vacuum-analytic branch is
'''+eq('app:catalan')+r'''
These are the cotangent propagator and Catalan-weighted odd contacts of Eq.~\eqref{kltvertices}~\cite{Mizera,surfaceKLT}. The source and incoming waves are unchanged by the current transformation, so root amputation gives $\A_{2i\lambda,n}=\F_{\lambda,n}$. Together with the phase cancellation this proves Eq.~\eqref{finite}, retaining every lower contact and exchange. The argument concerns tree generating equations, not quantum functional measures.

\subsection*{A.3. Nonderivative scalar theories selected by zeros}
\phantomsection\label{appendix:restrictions}
\emph{Assumptions and result.} Consider one matrix scalar with momentum-independent ordered couplings,
'''+eq('app:class-action')+r'''
with analytic $D$, $D(0)=0$, $D'(0)=1$, and $g_3=1$. Work in formal complex planar channels without fixed-dimensional Gram identities. Assume every complete ordered tree amplitude vanishes on every ordinary rectangle at generic regular points. No splitting ansatz is assumed. Then
'''+eq('app:class-propagator')+eq('app:class-potential')+r'''
The potential uses the vacuum-analytic branch. The complete amplitudes are precisely $\F_{\sqrt\kappa,n}$: this is the inverse KLT selection stated in Sec.~\ref{sec:klt}. The rational limit and hyperbolic continuation are included; at fixed $\kappa$, $g_4$ changes only the propagator/contact presentation.

\emph{Necessity at low multiplicity.} Write $G=1/D$. The four-point zero gives $G(-x)=-G(x)-g_4$. At five points, impose $X_{14}=X_{13}+X_{24}$ and $X_{25}=-X_{13}$. The coefficient of the unrestricted $X_{35}$ propagator cancels by the four-point relation. The remaining zero condition is
'''+eq('app:class-addition-G')+r'''
In terms of $D$, differentiation at $X_{24}=0$ yields
'''+eq('app:class-riccati-D')+r'''
Equivalently, $G+g_4/2$ obeys $(G+g_4/2)'=-(G+g_4/2)^2-\kappa$. Its residue-one Laurent solution is Eq.~\eqref{app:class-propagator}; uniqueness also follows from the analytic initial-value problem for $D$.

\emph{Sufficiency and uniqueness of the contacts.} For the candidate potential~\eqref{app:class-potential}, put $\mathcal V=V'(\Phi)$ and $\Psi=\Phi+g_4\mathcal V/2$. Then
'''+eq('app:class-current-equivalence')+r'''
The analytic solution has the Catalan expansion~\eqref{app:catalan} with $\lambda^2=\kappa$. Root amputation therefore gives the complete inverse KLT trees, whose rectangular zeros follow from A.2. For any other theory satisfying the assumptions, the propagator is already fixed. If its first different coupling is $g_m$, $m\geq6$, all exchange diagrams agree, leaving
'''+eq('app:class-induction')+r'''
Both sides vanish on a regular rectangle, forcing that contact difference to vanish. Induction fixes the full potential.

If $D$ is further required to be a finite polynomial, comparison of highest powers in Eq.~\eqref{app:class-riccati-D} gives $g_4=g_5-g_4^2=0$, leaving the cubic theory. The zero-cubic branch is free: a first nonzero constant higher contact cannot vanish on a regular rectangle. The selection applies to the stated scalar tree class, not derivative theories, positivity, or the full ordering-matrix bootstrap~\cite{KLTbootstrap}.
'''
E=head('E','One-loop splitting and its tree residues','appendix:loop-proof')+r'''
\subsection*{E.1. Sketch of the radial-chain proof}
The radial channels $Y_i^\pm$ are independent sector by sector. Directed $X_{ij}$ and $X_{ji}$ are distinct; forward boundary channels vanish and $X_{ii}$ is retained. In $T_{ji}$, chords $Lh$ carry $Y_h^-$ for $j<h\leq i$, and $hR$ carry $Y_h^+$ for $j\leq h<i$; all other chords inherit parent channels. For $i=j$, the outside endpoints are distinct and attach through $X_{ii}$.

Let $C_{ab}$ be the complete tree on the forward arc $a\to b$, divided by $X_{ab}$, with $C_{a,a+1}=1$. An arc with $a=b$ makes one full turn. Thus $B_{ij}=C_{ij}$, including $C_{n1}=1$, and
'''+eq('app:loop-boundary-recursion')+r'''
For an increasing chain $S=(j=s_0<\cdots<s_r=i)$, including the singleton, define
'''+eq('app:loop-chain-weights')+eq('app:loop-chain-tree')+r'''
Empty products are one. The triangle adjacent to $RL$ selects $s_t$; its two sides give the minus and plus propagators, while the intervening boundary regions give $W(S)$. This assigns every triangulation once.

Insert this expansion into Eq.~\eqref{loop} and write its coefficient as $1/Y_i^++1/Y_j^--X_{ij}/(Y_i^+Y_j^-)$. Use Eq.~\eqref{app:loop-boundary-recursion} on the negative term. A positive $H(S)/Y_i^+$ term with $t>0$ cancels the negative term for the chain with $j$ removed, choosing exterior vertex $h=j$; a positive $H(S)/Y_j^-$ term with $t<r$ cancels the one with $i$ removed, choosing $h=i$. Every exterior vertex belongs to exactly one of these cases. The full-boundary term has $X_{n1}=0$ and no exterior vertex.

Only the all-plus and all-minus products survive:
'''+eq('app:loop-sector-sum')+r'''
Here $s_{r+1}=s_0$ closes the arc. Each nonempty radial-endpoint set, together with independent boundary triangulations, specifies one punctured-disk triangulation. The two sums are therefore $\I_n^+$ and $\I_n^-$. Singletons retain tadpoles and two-endpoint sets retain bubbles. This proves the generic identity. Setting all mountain numerators to zero except the peak leaves $(1/Y_n^++1/Y_1^-)T_{1n}$, the restricted split~\cite{BR}.

'''
e2=s[s.index('\\subsection*{E.2.'):s.index('\\section*{Appendix F:')]
e2=e2[:e2.rfind('\\setcounter{equation}')].rstrip().removesuffix('\\par').rstrip()
E+=e2+'\n'
H=head('H','Sketch of the one-loop sine-splitting proof','appendix:sine-loop')
h0=s.index('\\providecommand{\\tr}',s.index('\\section*{Appendix H:')); h1=s.index('\\subsection*{H.1.',h0)
H+=s[h0:h1]+r'''
\subsection*{H.1. Diagram rules and normalization}
We prove Eq.~\eqref{loop-sine} for $n\geq2$ with the inherited channels of E.1 and independent radial sectors. The full-boundary outside factor is one. Tadpoles, external bubbles, and complete trees with one loop-order contact are retained. The tree propagator is $\lambda\cot(\lambda X)$, the odd tree vertices are $C_h\lambda^{2h}$ with $C_h=(h+1)^{-1}\binom{2h}{h}$, and the even loop contacts in each sector are
'''+eq('sineloop:loopweights')+r'''
These are the independently defined surface-function rules~\cite{surfaceKLT}. The two-point sector fixes the normalization:
'''+eq('sineloop:two')+r'''
In particular, its final $\lambda^2$ term cannot be omitted. For a proper splitting term the sine coefficient equals
'''+eq('sineloop:local')+r'''
The full-boundary coefficient is $\lambda\cot(\lambda Y_n^+)+\lambda\cot(\lambda Y_1^-)$. It suffices to compare polynomials in independent propagators and $\lambda^2$.

\subsection*{H.2. Complete currents and the loop sum}
Fix the seam between $n$ and $1$. Let $\bC$ be the strictly upper-triangular matrix of attached trees $\lambda\cot(\lambda X_{ab})\F_\lambda[a,\ldots,b]$ on arcs $a<b$, with $\bC_{a,a+1}=1$. Its lower-triangular counterpart $\dot{\bC}$ contains arcs crossing the seam once, including full turns on the diagonal and $\dot{\bC}_{n1}=1$. Let $\bF_{ab}=\F_\lambda[a,\ldots,b]$ for $b\geq a+2$, and zero otherwise. Root recursion gives $\bF=\bC^2+\lambda^2\bF^2$. Define
'''+eq('sineloop:BQ')+eq('sineloop:CFB')+r'''
These series terminate because $\bC$ is nilpotent. Set $\bC(\eta)=\bC+\eta\dot{\bC}$ and obtain $\dot{\bB}$ and $\dot{\bF}$ by taking the coefficient of $\eta$ in the same functions. The parameter counts one seam crossing. For $a\geq b$, $\dot{\bF}_{ab}$ is the complete outside tree without its attachment, except $\dot{\bF}_{n1}=0$.

Use diagonal matrices $\bU_{ii}=\lambda\cot(\lambda Y_i^+)$ and $\bV_{ii}=\lambda\cot(\lambda Y_i^-)$. Root recursion for the complete inner trees $\bT_{ji}=\F_\lambda(L,j,\ldots,i,R)$ gives
\begin{equation}
\bT=(\one-\bB\bV)^{-1}\bQ(\one-\bU\bB)^{-1}.
\label{sineloop:T}
\end{equation}
The diagonal is one. The two resolvents sum complete branches on each side; $\bQ$ retains their contact contribution.

A cycle vertex with its outward trees is counted by $\bB(\eta)$. Closing $r$ such vertices gives $\tr[(\bU\bB(\eta))^r]/r$, where $1/r$ removes the choice of starting edge. The loop-contact trees contribute $\sum_{h\geq1}w_{2h}\bC(\eta)^{2h}/(2h)=\tfrac12\log\bQ(\eta)$. Thus the independent diagram sum is
'''+eq('sineloop:looptrace')+r'''
Replace $\bU$ by $\bV$ for the other sector. The coefficient of one seam crossing includes every propagating diagram and every tree with a loop-contact insertion. At fixed multiplicity the coefficient is finite.

\subsection*{H.3. Matching the splitting sum}
The trigonometric identity~\eqref{sineloop:local} writes the right side of Eq.~\eqref{loop-sine} as
'''+eq('sineloop:candidatetrace')+r'''
The entry $(n,1)$ gives the full-boundary term since $\dot{\bC}_{n1}=1$ and $\dot{\bF}_{n1}=0$. To evaluate the trace, differentiate Eq.~\eqref{sineloop:CFB}:
'''+eq('sineloop:differentials')+r'''
Insert these expressions and Eq.~\eqref{sineloop:T}, then use cyclicity to move $\dot{\bB}$ to the right. With $\bA=(\one-\bB\bV)^{-1}$ and $\bD=(\one-\bU\bB)^{-1}$, the coefficient reduces to
\begin{equation}
\begin{aligned}
\mathbf M={}&\bD(\bU+\lambda^2\bB)\bQ^{-1}
+\bQ^{-1}(\bV+\lambda^2\bB)\bA\\
={}&\bD\bU+\bV\bA+2\lambda^2\bB\bQ^{-1}.
\end{aligned}
\end{equation}
For example, the first simplification uses $\bU+\lambda^2\bB=\bU\bQ+\lambda^2(\one-\bU\bB)\bB$; the other follows analogously. No radial matrix is commuted through $\bB$. Consequently
'''+eq('sineloop:proved').replace('\\boxed{','{')+r'''
The same coefficient follows directly by differentiating the two loop traces~\eqref{sineloop:looptrace}. The last term in $\mathbf M$ is their complete loop-contact contribution, including attached propagating trees. This proves the identity at every multiplicity. At $\lambda=0$, $\bB=\bC$ and $\bQ=\one$, recovering E.1. The lattice zeros and peak-relaxation limit follow from the sine numerators, while E.2 supplies the radial-residue map to tree splitting.
'''
D=block('D','E'); F=block('F','G')
# Drop obsolete implementation-only comment between D and E.
D=D.split('% Self-contained proof')[0].rstrip()+'\n'
main=main.replace('Appendix~B proves necessity and sufficiency','Appendix~A.3 proves necessity and sufficiency')
# Update stale revision note without adding substantive content.
main=main.replace('% Revision v18: readable schematic disk splitting and three assembly steps; complete expansion retained in Appendix C.3.', '% Revision v20: v19 main text; compressed v18 appendices. C and G are temporarily omitted; their main-text references are retained.')
new=main+'\n\n\\clearpage\n\\begin{center}\\textbf{SUPPLEMENTAL MATERIAL}\\end{center}\n'+A+D+E+F+H+'\n\\end{document}\n'
new=new.replace('inverse-KLT','inverse KLT').replace('Inverse-KLT','Inverse KLT')
(out/'Universal_Exact_Splitting_PRL_v20.tex').write_text(new)
(out/'v19_main_plus_v18_appendices_to_v20.diff').write_text(''.join(difflib.unified_diff(base.splitlines(True),new.splitlines(True),fromfile='v19_main_plus_v18_appendices',tofile='v20')))
labels=set(re.findall(r'\\label\{([^}]+)\}',new)); refs=set(re.findall(r'\\(?:eqref|ref)\{([^}]+)\}',new))
print('Unresolved source labels:', sorted(refs-labels))
print('End document count:',new.count('\\end{document}'))
