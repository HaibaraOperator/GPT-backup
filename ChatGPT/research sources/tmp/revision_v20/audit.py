from pathlib import Path
import re,difflib,hashlib
p=Path('output/revision_v20'); old=(p/'baseline_v19_with_v18_appendices.tex').read_text(); new=(p/'Universal_Exact_Splitting_PRL_v20.tex').read_text()
main0=old[:old.index('\\clearpage')]; main1=new[:new.index('\\clearpage')]
(p/'main_text_changes.diff').write_text(''.join(difflib.unified_diff(main0.splitlines(True),main1.splitlines(True),fromfile='v19_main',tofile='v20_main')))
log=r'''V20 — SECTION-BY-SECTION CHANGE RECORD

Sources and preservation
- Main text: delivered v19_main; appendices: reattached v18. No external sources used.
- Both source files are copied verbatim into this directory as source_v18.tex and source_v19_main.tex. The originals and all v19 deliverables remain untouched.
- baseline_v19_with_v18_appendices.tex records the exact combined comparison baseline.
- The complete textual diff is v19_main_plus_v18_appendices_to_v20.diff. It records every changed line, including omissions and whitespace. main_text_changes.diff isolates main-text changes.

Global and structural changes
- Replaced every occurrence of inverse-KLT or Inverse-KLT in the retained manuscript with inverse KLT or Inverse KLT. No other hyphenation was globally altered.
- Restored the supplemental material after the references and placed the sole end-of-document command after Appendix H.
- Combined old A and B under Appendix A, titled “Classical splitting and selection of the scalar theory”. Old B is now A.3, with its own preserved appendix:restrictions label.
- Retained the original letters D, E, F, H to avoid changing the temporarily retained C/G references. There are intentionally gaps in the appendix lettering.
- Equations in merged A are numbered continuously; E/H equation numbers regenerate after compression. Retained equation labels and their references resolve.
- Updated the source revision comment to describe the v20 structure and temporary omissions. Removed the obsolete source-only comment preceding E that referred to a separate check file; no scientific content was removed with it.
- Font size, document class, margins, line spacing, and the bibliography are unchanged. No layout compression was used.

Main text (relative to v19)
- Abstract: two inverse-KLT -> inverse KLT replacements.
- I, Introduction: two such replacements, including disk--inverse KLT.
- II, Cubic scalars: no changes; the new v19 residue paragraph is retained.
- III, Inverse string KLT kernel: Appendix B -> Appendix A.3 in the selection statement; one inverse-KLT -> inverse KLT replacement in the one-loop lower-tree description. The A.2 definition pointer remains valid.
- IV, NLSM: one inverse-KLT -> inverse KLT replacement in the recursion paragraph. All G references remain unchanged.
- V, Scalar string disk splitting: unchanged, including every reference to C.
- VI, Classical origin: one inverse-KLT -> inverse KLT replacement. The pointer to A remains valid because A.1 retains the explicit interacting inverse.
- VII, Compatibility: unchanged, including the C.6 pointer and E.2 residue discussion.
- VIII, Outlook: two inverse-KLT -> inverse KLT replacements; the v19 expansion and all open questions are otherwise unchanged.
- References: unchanged verbatim.

Appendix A.1 (formerly A.1)
- Renamed to “Cubic source and response” and replaced the repeated four-step derivation with a reference to main-text Section VI.
- Retained the cubic current recursion, source equation, finite interacting-inverse series, and final three-current amplitude sum.
- Condensed the definition of the marked operator, one-sided seed, termination of the response series, root amputation, unit full-interval response, and rectangular zero into short connecting paragraphs.
- Removed repeated displays of the marked-wave expansion, marked-current equation, trial product, separate response equation, and outgoing amputation; their substance is already in Section VI or the retained prose.
- Removed the closing BCFW/dual-shuffle discussion, which repeats the connections stated in the main text.

Appendix A.2 (formerly A.2)
- Retitled to “Inverse KLT source and complete amplitudes”.
- Replaced the general closed/open KLT bilinear display and surrounding background with the matching-order inverse-kernel definition and the order of matrix inversion and entry selection.
- Retained the generating equation, compensating source, complete response sum, normalized exponential inverse propagator, sine-source coefficient, and Catalan contact expansion.
- Moved the ordered variation, current definition, addition law, phase form of D, propagator identity, and current change into prose instead of separate displays.
- Combined the current-change and quadratic-source relations in one display (label app:quadratic).
- Replaced the expanded tangent-operator equation and repeated identification discussion with the direct link to the propagator and vertex rules in the main text.
- Retained phase cancellation, full-interval amputation before imposing the zero channel, invariance of the source/incoming waves, and the restriction to tree generating equations.
- Added a local pointer to A.3 distinguishing the conditional generating-equation derivation from the broader necessity proof.
- Removed the concluding root-recursion and five-point-example reminders; D.1 and its main-text pointer remain.

Appendix A.3 (all of former B)
- Merged B.1–B.4 into one subsection with three prose signposts: assumptions/result, low-multiplicity necessity, and sufficiency/contact uniqueness.
- Preserved the action, analytic propagator conditions, cubic normalization, formal-channel setting, every-rectangle assumption, and absence of a splitting ansatz.
- Kept the selected propagator, kappa definition, potential equation, five-point addition constraint, Riccati equation for D, current equivalence, and contact-difference induction.
- Explicitly identified the resulting complete amplitudes as the inverse KLT functions and linked this result to main-text Section III.
- Condensed the four-point amplitude and reflection relation into prose; omitted the full eleven-term five-point diagram display while retaining the zero locus, cancellation of the unrestricted-channel coefficient, and resulting constraint.
- Omitted the intermediate addition equation for D. Stated the Riccati equation for G+g4/2 inline and retained the uniqueness reasoning.
- Reused A.2’s Catalan expansion with lambda^2=kappa instead of printing it again; omitted separate displays of the original current and its shift.
- Preserved the candidate’s all-multiplicity rectangular zeros and the induction fixing higher contacts; removed the illustrative g6 and g7 expansions.
- Condensed the fixed-kappa presentation freedom, polynomial-kinetic corollary, zero-cubic branch, and limits of the classification into the result and closing paragraph.
- Removed standalone B equation-number resets and B headings; updated all surviving references to the merged location.

Appendix C
- Temporarily omitted the entire appendix from v20, including its leading forced page break.
- Its main-text references are unchanged and intentionally point to material currently absent. No placeholder theorem or replacement derivation was invented.
- Full original content remains in source_v18.tex and the combined baseline.

Appendix D
- Scientific text and equations unchanged. Only the obsolete source comment after D was removed, as noted above.

Appendix E.1
- Retitled “Sketch of the radial-chain proof”.
- Condensed the channel conventions and inherited lower-tree channels while retaining independent radial copies, directed boundary channels, full-turn currents, and diagonal/tadpole conventions.
- Retained the boundary-current recursion, chain weights W/H, chain expansion of T, and surviving two-sector sum.
- Replaced the separate chain-contribution display with its coefficient written inline.
- Retained the explicit cancellation rule for deleting the first or last chain vertex and the converse exhaustion of exterior vertices; this supplies the information needed to reconstruct the telescoping proof.
- Condensed the triangulation interpretation and singleton/bubble discussion.
- Removed the separate mountain-zero and restricted-split displays, the term count, and the repeated two-point pointer; retained the peak-relaxation result inline.

Appendix E.2
- Retained the entire residue derivation, channel map, inverse KLT corollary, and four-loop-to-six-tree example.
- Only the two inverse-KLT/Inverse-KLT spellings changed. Equation numbers update automatically after E.1 compression.

Appendix F
- Scientific text and equations unchanged.

Appendix G
- Temporarily omitted in full, following the explicit removal instruction. All associated main-text references remain intact.
- Full original content remains in source_v18.tex and the combined baseline.

Appendix H
- Retitled “Sketch of the one-loop sine-splitting proof” and reduced seven subsections to three: diagram rules/normalization, complete currents/loop sum, and matching the splitting sum.
- Replaced the repeated full theorem display with the main-text identity and the channel conventions of E.1.
- Retained independent sectors, tadpoles/bubbles, the unit full-boundary factor, loop-contact weights, and the complete two-point expression fixing normalization.
- Removed the source paper’s section/equation-number locator and conversion to its unnormalized functions; the retained rules and two-point expression specify the normalization used here.
- Replaced repeated lattice and scope statements with the main-text pointers and a final short statement of limits.
- Retained the local sine-to-cotangent identity, since it turns the proof into a polynomial comparison.
- Condensed definitions of the boundary-current and numerator matrices, their seam-crossing counterparts, and the eta coefficient into prose. The adjacent and full-boundary special entries remain explicit.
- Moved the quadratic tree recursion inline; retained the Catalan B/Q definitions and C/F identities.
- Removed separate left/right inner-tree matrices and their intermediate root recursions. Kept the complete inner-tree resolvent formula and explained its branch/contact content.
- Condensed ordinary-cycle counting and loop-contact generating functions into prose; retained the full one-sector trace, including the half-log-Q contact term.
- Retained the splitting trace, its full-boundary interpretation, the noncommuting differentials, the reduced coefficient M, one explicit resolvent simplification, and the final equality to the two independently defined loop sums.
- Omitted the expanded intermediate Q M Q factorization and duplicate loop-target display. The final coefficient and its derivation instructions replace these intermediate algebraic steps.
- Removed the box around the final equality; retained its equation label. Other retained source equation boxes are unchanged.
- Removed the explicit cut-derivative and restricted-product displays from old H.7; kept the cubic limit and the pointer to E.2 for radial residues.
- Preserved the distinction between the full loop-contact contribution (with attached propagating trees) and a bare contact coefficient.

Verification
- Compiled the combined baseline: 27 pages, with supplemental material beginning on page 7 (21 appendix pages).
- Compiled v20: 14 pages, with supplemental material beginning on page 7 (8 appendix pages).
- Main text + references: 6 pages. Appendices: pages 7–14, within the requested 10-page target.
- No undefined LaTeX references and no overfull boxes. The deliberately retained C/G references are literal appendix references, not unresolved LaTeX labels; their destination material is intentionally absent.
- All original bibliography entries and main-text displayed equations are preserved.
- Every source-level textual change can be recovered from the full diff; the label inventory below makes omitted versus retained equation anchors explicit.
'''
log+='\nEQUATION/LABEL ANCHOR INVENTORY\n'
def sections(t):
 d={}; ms=list(re.finditer(r'\\section\*\{Appendix ([A-H]):',t))
 for k,m in enumerate(ms): d[m[1]]=t[m.start():ms[k+1].start() if k+1<len(ms) else len(t)]
 return d
ss0=sections(old); ss1=sections(new)
for k,targets in [('A',['A']),('B',['A']),('C',[]),('D',['D']),('E',['E']),('F',['F']),('G',[]),('H',['H'])]:
 ls=[x for x in re.findall(r'\\label\{([^}]+)\}',ss0[k]) if not x.startswith('appendix:')]; current=''.join(ss1[x] for x in targets)
 retained=[x for x in ls if '\\label{'+x+'}' in current]; omitted=[x for x in ls if x not in retained]
 log+='\nOld Appendix '+k+'\nRetained labels: '+(', '.join(retained) or '(none)')+'\nOmitted display/section labels: '+(', '.join(omitted) or '(none)')+'\n'
(p/'CHANGES_v20.txt').write_text(log)
assert (p/'source_v18.tex').read_bytes()==Path('/Users/zhi-zhenwang/Downloads/Universal_Exact_Splitting_PRL_v18.tex').read_bytes()
assert (p/'source_v19_main.tex').read_bytes()==Path('output/revision_v19/Universal_Exact_Splitting_PRL_v19_main.tex').read_bytes()
assert not re.search(r'inverse-KLT',new,re.I)
assert new.rstrip().endswith('\\end{document}') and new.count('\\end{document}')==1
for letter in ['C','G']:
 pattern=rf'[^\n]*Appendix~{letter}[^\n]*'
 assert re.findall(pattern,main0)==re.findall(pattern,main1)
bib=lambda t:t[t.index('\\begin{thebibliography}'):t.index('\\end{thebibliography}')]
assert bib(old)==bib(new)
for sec in ['D','F']:
 norm=lambda t:re.sub(r'\s+',' ',t.split('% Self-contained proof')[0].split('\\setcounter{equation}')[0]).strip().removesuffix('\\par').strip()
 assert norm(ss0[sec])==norm(ss1[sec]),sec
print('Audit passed: originals intact; C/G main references intact; D/F scientific content and bibliography unchanged; spelling and document ending verified.')
