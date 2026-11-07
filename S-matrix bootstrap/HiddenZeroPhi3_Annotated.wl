(* ::Package:: *)
(* Hidden zero bootstrap for ordered Tr(phi^3) amplitudes.

   This file is meant to be run from a Mathematica notebook with:

      Get["/Users/zhi-zhenwang/Documents/S-matrix bootstrap/HiddenZeroPhi3_Annotated.wl"]

   It reorganizes the attached 5,6 point zero-check notebook around the
   notation of arXiv:2406.04234 and extends the local ansatz to 7 points.
*)

ClearAll["Global`*"];

(* ---------------------------------------------------------------------- *)
(* 1. Kinematics and hidden zero constraints                              *)
(* ---------------------------------------------------------------------- *)

(* Paper notation:
     X[i,j] = (p_i + p_{i+1} + ... + p_{j-1})^2
     c[i,j] = X[i,j] + X[i+1,j+1] - X[i+1,j] - X[i,j+1]

   With massless momenta, c[i,j] = -s_ij = -2 p_i.p_j in the paper's
   convention.  Your notebook imposes p_i.p_j == 0, which is the same zero
   locus up to this harmless sign/factor convention.
*)

mod1[i_, n_] := Mod[i - 1, n] + 1;

adjacentQ[n_, i_, j_] := Module[{a = mod1[i, n], b = mod1[j, n]},
  a == b || Abs[a - b] == 1 || Sort[{a, b}] == {1, n}
];

(* Xcanon returns 0 on boundary edges X[i,i+1], and uses X[i,j] == X[j,i]. *)
Xcanon[n_, i_, j_] := Module[{a = mod1[i, n], b = mod1[j, n]},
  If[adjacentQ[n, a, b], 0, Apply[X, Sort[{a, b}]]]
];

cExpr[n_, i_, j_] := Xcanon[n, i, j] + Xcanon[n, i + 1, j + 1] -
  Xcanon[n, i + 1, j] - Xcanon[n, i, j + 1];

planarChannels[n_] := Flatten[
  Table[
    If[adjacentQ[n, i, j], Nothing, {i, j}],
    {i, 1, n}, {j, i + 1, n}
  ],
  1
];

planarXs[n_] := Xcanon[n, Sequence @@ #] & /@ planarChannels[n];

nonAdjacentLegs[n_, anchor_] := Select[Range[n], ! adjacentQ[n, anchor, #] &];

hiddenZeroEquations[n_, anchor_] := cExpr[n, anchor, #] & /@ nonAdjacentLegs[n, anchor];

hiddenZeroRules[n_, anchor_] := Module[{eqs, vars},
  eqs = hiddenZeroEquations[n, anchor];
  vars = DeleteDuplicates @ Cases[eqs, _X, Infinity];
  First @ Solve[Thread[eqs == 0], vars]
];

(* ---------------------------------------------------------------------- *)
(* 2. Planar cubic graphs as triangulations                               *)
(* ---------------------------------------------------------------------- *)

(* A color-ordered cubic tree is dual to a triangulation of an n-gon.
   Each internal diagonal {i,j} contributes one propagator X[i,j].
   The number of triangulations is Catalan[n-2]: 5, 14, 42 for n=5,6,7.
*)

ClearAll[triangulationsForVertices];
triangulationsForVertices[verts_List] := triangulationsForVertices[verts] =
  Module[{m = Length[verts], pieces},
    If[m < 3, Return[{{}}]];
    If[m == 3, Return[{{}}]];
    pieces = Table[
      Module[{left = verts[[1 ;; k]], right = verts[[k ;; m]], add = {}},
        If[Length[left] > 2, add = Append[add, Sort[{First[verts], verts[[k]]}]]];
        If[Length[right] > 2, add = Append[add, Sort[{verts[[k]], Last[verts]}]]];
        Join[First[#], Last[#], add] & /@
          Tuples[{triangulationsForVertices[left], triangulationsForVertices[right]}]
      ],
      {k, 2, m - 1}
    ];
    DeleteDuplicates[Sort /@ Flatten[pieces, 1]]
  ];

triangulations[n_Integer?Positive] := triangulationsForVertices[Range[n]];

diagramDenominator[n_, diag_List] := Times @@ (Xcanon[n, Sequence @@ #] & /@ diag);

localAnsatz[n_] := Module[{diags = triangulations[n]},
  Total @ MapIndexed[q[First[#2]]/diagramDenominator[n, #1] &, diags]
];

localAmplitude[n_, overall_: 1] := overall Total[1/diagramDenominator[n, #] & /@ triangulations[n]];

(* Visualizes the planar cubic graph by its dual polygon triangulation. *)
triangulationGraphic[n_, diag_List] := Module[{pts, boundary, diagonals},
  pts = AssociationThread[Range[n], CirclePoints[n]];
  boundary = UndirectedEdge @@@ Partition[Append[Range[n], 1], 2, 1];
  diagonals = UndirectedEdge @@@ diag;
  Graph[
    Join[boundary, diagonals],
    VertexCoordinates -> Normal[pts],
    VertexLabels -> Placed["Name", Center],
    VertexSize -> .18,
    ImageSize -> 150,
    EdgeStyle -> Join[
      Thread[boundary -> Directive[GrayLevel[.65], Thick]],
      Thread[diagonals -> Directive[RGBColor[.10, .35, .75], Thick]]
    ]
  ]
];

diagramTable[n_] := Grid[
  Prepend[
    MapIndexed[
      With[{den = diagramDenominator[n, #1]},
        {First[#2], HoldForm[1/den], triangulationGraphic[n, #1]}
      ] &,
      triangulations[n]
    ],
    {"term", "denominator", "planar graph"}
  ],
  Frame -> All,
  Alignment -> {Center, Center},
  ItemSize -> All
];

(* ---------------------------------------------------------------------- *)
(* 3. Solving coefficients from hidden zeros                              *)
(* ---------------------------------------------------------------------- *)

(* This mirrors your notebook's strategy: impose hidden zero relations, then
   evaluate many random kinematic points so the rational constraints become a
   finite linear system for the q[i].
*)

randomKinematicRules[n_] := Thread[planarXs[n] -> RandomInteger[{2, 97}, Length[planarXs[n]]]];

zeroSampleEquations[ansatz_, n_, anchors_List, samplesPerZero_: 30] := Module[
  {zeroed, sampleRules},
  SeedRandom[240604234 + n + 10 Length[anchors]];
  Flatten @ Table[
    zeroed = Together[ansatz /. hiddenZeroRules[n, a]];
    sampleRules = Table[randomKinematicRules[n], samplesPerZero];
    Numerator[Together[zeroed /. #]] & /@ sampleRules,
    {a, anchors}
  ]
];

hiddenZeroSolve[ansatz_, n_, anchors_List, samplesPerZero_: 30] := Module[
  {coeffs, eqs},
  coeffs = DeleteDuplicates @ Cases[ansatz, q[_Integer], Infinity];
  eqs = zeroSampleEquations[ansatz, n, anchors, samplesPerZero];
  First @ Solve[Thread[eqs == 0], coeffs]
];

(* ---------------------------------------------------------------------- *)
(* 4. Local 5-, 6-, and 7-point ansatze                                   *)
(* ---------------------------------------------------------------------- *)

A5Local = localAnsatz[5];
A6Local = localAnsatz[6];
A7Local = localAnsatz[7];

(* These are the direct analogues of your B5 and B6:
     B5 has 5 arbitrary q[i], one for each planar cubic graph.
     B6 has 14 arbitrary q[i].
     B7 has 42 arbitrary q[i].
*)

localCounts = Association[
  5 -> Length[triangulations[5]],
  6 -> Length[triangulations[6]],
  7 -> Length[triangulations[7]]
];

(* The paper says n-3 distinct 1-zeros are enough.  For n=5,6 this matches
   your choices.  For n=7 we impose anchors 1,2,3,4.
*)

runLocalBootstrap[] := (
  s5Local = hiddenZeroSolve[A5Local, 5, Range[1, 2], 20];
  s6Local = hiddenZeroSolve[A6Local, 6, Range[1, 3], 30];
  s7Local = hiddenZeroSolve[A7Local, 7, Range[1, 4], 50];

  A5FromZeros = Simplify[A5Local /. s5Local];
  A6FromZeros = Simplify[A6Local /. s6Local];
  A7FromZeros = Simplify[A7Local /. s7Local];

  localChecks = Association[
    "5 point coefficient rules" -> s5Local,
    "6 point coefficient rules" -> s6Local,
    "7 point coefficient rules" -> s7Local,
    "5 point equals common-coefficient amplitude" ->
      Simplify[A5FromZeros - q[1] localAmplitude[5] == 0],
    "6 point equals common-coefficient amplitude" ->
      Simplify[A6FromZeros - q[1] localAmplitude[6] == 0],
    "7 point equals common-coefficient amplitude" ->
      Simplify[A7FromZeros - q[1] localAmplitude[7] == 0]
  ];
  localChecks
);

(* Use these in a notebook to inspect the graphs:
      diagramTable[5]
      diagramTable[6]
      diagramTable[7]
*)

(* ---------------------------------------------------------------------- *)
(* 5. Non-local ansatze                                                   *)
(* ---------------------------------------------------------------------- *)

(* Your non-local 5-point ansatz takes all products of two cyclic 2-particle
   channels in the denominator.  Your 6-point version takes all products of
   three available planar channels: six 2-particle channels plus three
   3-particle channels.  The uniform generalization is: use all planar
   channels X[i,j], and form all products of n-3 of them, with repetition.
   Most terms are non-local, e.g. repeated poles or incompatible channels.
*)

nonLocalDenominators[n_] := DeleteDuplicates[Times @@@ Tuples[planarXs[n], n - 3]];

nonLocalAnsatz[n_] := Module[{dens = nonLocalDenominators[n]},
  Total @ MapIndexed[q[First[#2]]/#1 &, dens]
];

A5NonLocal = nonLocalAnsatz[5];
A6NonLocal = nonLocalAnsatz[6];

(* These reproduce the logic of Bn5 and Bn6, but with X variables instead of
   dot products.  The solve is larger, so it is left explicit.
*)

runNonLocalBootstrap56[] := (
  s5NonLocal = hiddenZeroSolve[A5NonLocal, 5, Range[1, 3], 30];
  s6NonLocal = hiddenZeroSolve[A6NonLocal, 6, Range[1, 5], 80];

  A5NonLocalFromZeros = Simplify[A5NonLocal /. s5NonLocal];
  A6NonLocalFromZeros = Simplify[A6NonLocal /. s6NonLocal];

  nonLocalChecks = Association[
    "5 point non-local basis size" -> Length[nonLocalDenominators[5]],
    "6 point non-local basis size" -> Length[nonLocalDenominators[6]],
    "5 point non-local reduces to local amplitude" ->
      Simplify[A5NonLocalFromZeros/localAmplitude[5] // Together],
    "6 point non-local reduces to local amplitude" ->
      Simplify[A6NonLocalFromZeros/localAmplitude[6] // Together]
  ];
  nonLocalChecks
);

(* 7-point non-local setup.  This has Binomial[14+4-1,4] = 2380 basis terms,
   so the solve is substantially heavier than the local 42-term bootstrap.
   Run these only after the local 7-point check works on your machine.
*)

A7NonLocalSetup := nonLocalAnsatz[7];
A7NonLocalBasisSize := Length[nonLocalDenominators[7]];

(* Suggested long run:
      A7NonLocal = A7NonLocalSetup;
      s7NonLocal = hiddenZeroSolve[A7NonLocal, 7, Range[1, 7], 250];
      A7NonLocalFromZeros = Simplify[A7NonLocal /. s7NonLocal];
*)

(* ---------------------------------------------------------------------- *)
(* 6. Useful outputs                                                      *)
(* ---------------------------------------------------------------------- *)

Print["Planar cubic graph counts: ", localCounts];
Print["Inspect graphs with diagramTable[5], diagramTable[6], diagramTable[7]."];
Print["Run local hidden-zero solves with runLocalBootstrap[]."];
Print["Run 5,6 point non-local hidden-zero solves with runNonLocalBootstrap56[]."];
Print["7-point non-local basis size, if generated: ", A7NonLocalBasisSize];
