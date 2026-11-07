# Review of the project-centered restructuring

## Main editorial decision

The parent's proposed nine-section structure is suitable: (1) goal/current status; (2) source inputs and benchmark identification; (3) determinants and the local ALE/DMVV issue; (4) construction methods; (5) computed candidates; (6) relative/bulk constructions; (7) spectral obstructions; (8) missing ingredients/computation plan; (9) targeted reading guide. It should replace the chronological three-part arrangement completely. Move full theta-duplication algebra, specialized character identities, full D12 extension arithmetic, and long verification details to appendices. Keep key formulas and short proofs in the main narrative.

The first page should separate two questions:

1. Can one construct a relative CFT with right (0,4) supersymmetry from the K3^[2] (4,4) model? Yes: explicit products, boundary extensions, and the diagonal-left-parity free-GSO orbifold give controlled examples, with the stated qualifications about left enhancement.
2. Can one identify such a theory with the **specific X10 MSW entropic sector** and reproduce its corrected modified genus? Not yet. The existing free-GSO model fails a protected spectrum test, and the tangent-associated bundle ansatz has an obstruction.

The physical target of the second question is not determined simply by matching eight entropic coordinates, c_R=12, or the holomorphic Euler characteristic. Present K3^[2] as the proposed target geometry in the supplied note, rather than an established identification of the full MSW moduli space.

## Scientific wording changes

### Preserve the distinction between three observables

- Compact (4,4) RR genus Z_2(tau,z), c=(12,12), Jacobi index 2.
- A newly defined chiral candidate's ordinary protected trace, with its own left parity/spin convention and surviving fugacities.
- Full modified MSW genus, with a right zero-mode insertion and a universal charge-lattice factor; J_MSW is its extracted entropic coefficient.

Do not call all three 'the elliptic genus of Sym²(K3)' without qualifiers. A local action or exact orbifold definition is needed to bridge the first and second; a physical identification is needed to bridge the second and third.

### Free GSO

Keep the exact orbifold construction and the argument excluding generic left h=3/2 supercurrents, but make its assumptions adjacent to the claim: unitary compact K3^[2] seed, its standard left parity, 40 real free left spectators, diagonal total left parity, and the indicated anomaly-free GSO/spin choice. Label the result as an exact *candidate* for the MSW target, not a construction of that target.

The modulo-eight count certifies the relevant parity anomaly cancellation. Full spin-structure and background data are still part of the definition; the unrefined index alone is not that definition. The surviving c_-=20 gravitational anomaly is compatible with an invertible spin relative theory.

Change 'the total free-fermion even algebra is D24,1' to 'the local chiral free-fermion fiber has even algebra D24,1'. Tangent coupling over a curved target does not establish a global Spin(48) affine symmetry of the complete CFT. Its weight-one associated bundle is nevertheless a valid calculation of the geometric index.

### Bosons versus fermions

The 24 additional left chiral bosons of the MSW presentation have c=24. They are not generically the same theory as 48 free real fermions. Say: 'A free-fermion replacement with the same chiral central charge would use 48 real fermions. Equivalence requires the correct lattice, spin extension, and couplings.' This is why the free-GSO construction is a test, not a derivation from counting alone. Likewise E8 times a c=16 theory is a rational-fiber ansatz whose relevance must be established.

### Relative bulk

Rename 'the actual three-dimensional bulk' to 'the charge-lattice bulk and the remaining inflow'. U(1)_{±1} is the X10 **lattice factor**, not a determination of the full MSW anomaly theory. The c_-=20 entropic, -3 universal, and 17 full gravitational anomalies are separate data. Noninvertible D4 and D8⊕D4 parents demonstrate genuine relative constructions, but their appearance does not identify them with the MSW lattice factor.

For the general K matrix discussion, state torsion/primitivity and lattice-gluing assumptions if asserting a complete modular sector space; the X10 primitive rank-one case itself is straightforward. A character equality or common discriminant group does not determine the full boundary CFT.

### No-go scope

Retain all hypotheses next to the divisibility theorem: smooth K3^[2]; ordinary right Dirac index; integral graded virtual bundles associated solely to the tangent Sp(2) principal bundle; trivial additional internal bundles. Then every Fourier coefficient is divisible by 3, whereas -584 is not. The tensor-product identity is short and informative enough to stay in the main text.

The theorem rules out that ansatz, not an arbitrary (0,4) model, not the MSW CFT, not all theories with K3^[2] coordinates, and not all orbifolds. Independent bundles, localized/fixed-locus sectors, singular fibers, defects, or a different trace are possible departures, not already-working solutions. The mod-18 refinement requires the separate holomorphic c=24 VOA/Sp(2)_1 hypotheses and must not be combined silently with the more general mod-3 statement.

### Notes as evidence

Cite both user notes as bibliography items with title or descriptive title, filename, page count, and 'user-supplied working note; author/date unspecified'. Do not infer their authorship. Attribute proposals respectfully and tie corrections to consequences for the project. For example the -576 to -575 correction changes the extracted entropic coefficient to -584 and invalidates a proposed universal factor of 3. A compact audit appendix is useful, but every correction necessary for the main argument must also appear where used.

## Suggested concise result/status table

| Construction | Proven/computed output | What it contributes | What it does not establish |
|---|---|---|---|
| Compact DMVV | Z2 = 9/4 phi01² + 3/4 E4 phi-21²; χ=324 | Reliable geometric/sector benchmark and half-period blocks | A new chiral theory |
| Pure deletion | Nonzero target anomaly; formal (23E2²+E4)/(8 eta8) | Quantifies the data lost by removing tangent fermions | An anomaly-free conformal theory |
| Spectator WZW relative product | Sector vector Z2 χ_a with Spin(2r)_1 parent | Explicit noninvertible relative boundary example | MSW identification; exactly (0,4) unless enhancements excluded |
| E8×F8 versus D12+ extension | Same c=12; 8 versus 0 weight-1/2 fields; different R traces | A precise mechanism changing free-fermion fields without lowering c | A tangent-coupled interacting fixed point |
| Tangent D12+ fiber | Formal index -36 E4/eta8; c=(20,12) budget | Uses actual associated bundles and checks local anomalies | Correct MSW central charges or complete CFT construction |
| 40-spectator diagonal GSO | Exact relative candidate c=(32,12), J_free=(3E4⁴-3168E4Δ)/eta32 | Correct entropic budget, explicit chirality and index | Corrected MSW index; discrepancy 392E4/eta8 |
| Tangent-associated index obstruction | Every coefficient in 3Z | Eliminates a broad class of otherwise tempting c24 fiber searches | A no-go for all MSW realizations |

## The next computation should be organized as gates

1. **Identify the physical sector.** Specify whether the proposed theory is the extracted MSW entropic sector, the full modified MSW trace, or another (0,4) model. Fix spin structure, zero-mode insertion, chemical potentials, universal factor, and vacuum energy.
2. **Provide new microscopic/geometric data.** The corrected coefficient requires something beyond an entirely tangent-associated smooth fiber. Give an explicit independent bundle or local singular-fiber/defect sector, not just a new gauge algebra name. For an orbifold, give its action and twisted/twined sectors.
3. **Prove consistency and supersymmetry.** Check target, gravitational and discrete anomalies; global/spin lifts; hyperholomorphic connection or equivalent (0,4) couplings; conformal or protected-index justification. Inflow identifies the anomaly theory but does not automatically prove an interacting fixed point.
4. **Compute a discriminating coefficient first.** Reproduce the coefficient -584 of J_MSW (or -575 of the full holomorphic h, with the universal eta factor stated). Under the smooth normalized fiber convention this requires Ind(V1)=-500. Failure here prevents an all-order identification.
5. **Then reconstruct/verify the full genus.** Use localization, geometric indices or sector sums to obtain enough polar/refined data, combine with anomaly-determined modularity, and compare to the corrected modular expression. Only after sectors and inflow are fixed should a particular 3d slab be identified.

The benchmark's special-point contribution is a concrete reason to investigate localized geometry. It is not yet a derivation of the entire 392-character difference for the free-GSO model. The report should say this explicitly to avoid turning a suggestive geometric observation into a proposed solution.
