from pathlib import Path
import difflib
root=Path('/Users/zhi-zhenwang/Documents/ChatGPT/research sources')
src=Path('/Users/zhi-zhenwang/Downloads/Universal_Exact_Splitting_PRL_v18.tex').read_text()
end=src.index(r'\end{thebibliography}')+len(r'\end{thebibliography}')
base=src[:end]+'\n\n\\end{document}\n'
s=base
old=r'Work with planar surface integrands before integration, keeping independent curve channels and retaining tadpoles and external bubbles~\cite{allsplits,BR}. The sum of the two radial sectors obeys'
new=r'At one loop, exact splitting expresses the planar surface integrand in terms of complete trees. We work before integration, keeping independent curve channels and retaining tadpoles and external bubbles~\cite{allsplits,BR}. The sum of the two radial sectors obeys'
assert s.count(old)==1
s=s.replace(old,new)
old=r'The numerators are the cumulative mountain-zero conditions~\cite{BR}; all remain unrestricted. Keeping only the peak condition nonzero recovers the restricted split. Appendix~D.3 gives the two-point example. Restricted splittings~\cite{allsplits,BR} and forward-tree recursions~\cite{causal,cut} precede this representation. A complementary boundary-zero identity, with lower loops and opened trees, is proved in Appendix~F. All statements precede physical channel identifications and loop integration.'
new=r'''The numerators are the cumulative mountain-zero conditions~\cite{BR}; all remain unrestricted. Keeping only the peak condition nonzero recovers the restricted split. Appendix~D.3 gives the two-point example.

\emph{Tree splitting from a loop residue.} Equation~\eqref{loop} also contains the full tree splitting at generic kinematics. Taking the residue at $Y_r^+=0$, with $1\leq r<n$, opens the loop into an $(n+2)$-point tree. The residue is independent of the auxiliary $Y_h^-$ channels, allowing the choice $Y_h^-=X_{rh}$ for $h\leq r$ after the cut. Endpoint terms then vanish, and the remaining terms reproduce the three-current identity~\eqref{tree}. Varying $r$ covers every tree splitting position. This auxiliary choice imposes no constraint on the opened tree kinematics: no mountain-zero condition is needed. Section~\ref{sec:compatibility} and Appendix~E.2 give the channel map.

Restricted splittings~\cite{allsplits,BR} and forward-tree recursions~\cite{causal,cut} precede this representation. A complementary boundary-zero identity, with lower loops and opened trees, is proved in Appendix~F. All statements precede physical channel identifications and loop integration.'''
assert s.count(old)==1
s=s.replace(old,new)
old=r'Zeros, classical sources, cuts, and theory limits thus constrain the same recursive structure. Extending the classical derivation directly to pions, polarized theories, and cosmological wavefunctions remains open. The known ordering-matrix pairing produces inverse KLT from disks at finite $\alpha\prime$, but its action on the lower-disk splitting is not established.'
start=s.index('Zeros, classical sources, cuts, and theory limits thus constrain')
stop=s.index('\n\n% CORE-END',start)
new=r'''Hidden zeros contain information about amplitudes far from the loci on which they vanish. Exact splitting makes this information constructive: the zero conditions weight products of complete lower processes and reconstruct the answer at generic kinematics. The classical derivation explains the three factors as two currents that create a source and a third that supplies its full interacting response. Within the stated nonderivative matrix-scalar class, the zeros also select the inverse-KLT family, constraining the dynamics themselves.

These identities remain connected across loop order and theory limits. Radial residues of the cubic and inverse-KLT mountain identities recover the full tree splittings, while the resummed low-energy disk expansion yields the cubic identity at every multiplicity. Together, these results show how cancellations at special kinematics can organize complete amplitudes and survive the operations relating them.

The same connections sharpen the open questions. Can the classical source construction be extended directly to pions, polarized theories, and cosmological wavefunctions? Such an extension would test how broadly this mechanism explains zeros. The known ordering-matrix pairing produces inverse KLT from disks at finite $\alpha'$, but its action on the lower-disk splitting has not been established: understanding it would connect the two finite-string-scale constructions directly. Finally, extending the scalar surface identities to complete loop string amplitudes requires additional input. The residue compatibility established here provides a concrete constraint for that still-open construction.'''
s=s[:start]+new+s[stop:]
(root/'tmp/revision_v19/original_main.tex').write_text(base)
(root/'output/revision_v19/Universal_Exact_Splitting_PRL_v19_main.tex').write_text(s)
(root/'output/revision_v19/v18_to_v19_main.diff').write_text(''.join(difflib.unified_diff(base.splitlines(True),s.splitlines(True),fromfile='v18_main.tex',tofile='v19_main.tex')))
print('Created main-text-only revision and exact textual diff. Bibliography preserved verbatim; supplemental material omitted.')
