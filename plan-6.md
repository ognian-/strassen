# Plan 6 — Structure-First Gadget Discovery and Scoped Optimality

> **Status: proposed, not yet activated or independently reviewed.** Drafted
> 2026-08-09 from the audited synthesis in `theory-2.md`. Phase 0 is responsible
> for registry activation, resource freezing, and review dispositions before
> any scientific search run is interpreted under this plan.

This plan applies the reduction theory assembled in `theory-2.md` to the next
search frontier. It follows the status, evidence, scope, and review discipline
of `plan-4.md` and `plan-5.md`; it does not reopen their frozen experimental
records or silently promote their bounded attempts.

Plan 5 already used the name “Phase 6,” and the research registry contains
historical `RR-P6-*` rows. New implementation and evidence identifiers in this
plan therefore use the prefix **`P6A-*`**. The plan number, old phase numbers,
and research-row prefixes are not interchangeable.

## Objective, stated at the correct scope

The primary objective is:

> Discover and classify rank-$\le23$ configurations in the $U_3$, GF(2),
> support-cap-two chart; attempt an exact rational lift of every discovered
> candidate; prove novelty or equivalence at the relation actually checked;
> and establish optimality or completeness only for branches with exhaustive,
> independently checkable coverage.

The required engineering outcome is a reusable, structure-first search and
certificate pipeline. A new configuration is a desired scientific outcome,
not a condition that can be guaranteed in advance. A complete no-hit ledger,
a scoped impossibility certificate, or a proof that all hits lie in known
classes can be a successful terminal result.

This plan has four distinct mathematical targets:

1. **Chart discovery:** find a new binary word in the fixed affine coset.
2. **Chart classification:** decide its orbit or equivalence class under a
   precisely declared, verified chart action.
3. **Rational realization:** lift its fixed support to an exact nonzero
   presentation over $\mathbb Q$ and verify all 729 Brent equations.
4. **Scoped optimality:** exclude all lower weights in the declared chart.

None implies the next. In particular, a new GF(2) support is not automatically
a rational algorithm, an inequivalent chart word is not automatically an
inequivalent rational decomposition, and cap-two chart optimality is not the
global rank of $\langle3,3,3\rangle$.

---

## 1. Claim and terminal-state contract

Every result uses one of the following statuses.

| tag | meaning | admissible completion evidence |
|---|---|---|
| **ENG** | deterministic implementation result | exact tests over the complete declared input domain |
| **EXP / EXP_INCONCLUSIVE** | bounded experiment | reproducible run plus a complete visited/unvisited coverage ledger and frozen resource cap |
| **THM** | positive mathematical result | proof or independently checkable exhaustive certificate |
| **THM-NEG** | negative result at an exact locus | exact counterexample or exhaustive impossibility certificate at that locus |
| **REGISTERED** | typed formulation only | checked schema and completion contract, with no result claimed |
| **DEFERRED** | execution deliberately postponed | written dependency/resource rationale and review sign-off |
| **OPEN** | unresolved endpoint | registry row with falsifiable completion criteria |

Every machine result carries the established analysis-context tuple

```text
{base_ring, characteristic, rank_kind, matrix_format, coefficient_locus,
 support_locus, term_locus, equivalence_group, relation_kind}
```

Exact code paths must run non-vacuously under both `python` and `python -O`.
Each certificate loader is strict, bounded, deterministic, hash-binding, and
covered by hostile-input and mutation tests. Samples, timeouts, absence of a
solver, failed randomized searches, numerical residuals, and exhausted budgets
are never theorem evidence.

### 1.1 Meaning of “new”

Every candidate receives one or more of these labels; no stronger word is used
without the corresponding gate.

| label | exact meaning |
|---|---|
| **new word** | a previously unrecorded labeled incidence vector in the fixed chart |
| **new chart orbit** | no element of the declared verified chart group maps it to a recorded candidate |
| **new GF(2) class** | a complete declared GF(2) equivalence test separates it from the compared locus |
| **new signed lift** | a new exact returned certificate in the fixed $\{\pm1\}$-coefficient lift chart |
| **new rational class** | exact rational invariants separate it, or a complete declared rational equivalence procedure proves inequivalence |

Hash inequality, support inequality, different chart orbits, tangent-rank
mismatch modulo an unrelated prime, or failure to find an action witness do
not by themselves prove rational inequivalence.

### 1.2 Meaning of “optimal”

Let $U_3^{\le2}$ be the 91,125-column support-cap-two dictionary and let
$\Phi_3$ be the $3\times3$ multiplication tensor over GF(2). Define

$$
d_{\rm chart}=\min\{\operatorname{wt}(x):
  x\in\mathbb F_2^{91125},\ \varepsilon x=\Phi_3\}.
$$

A witness of weight $r$ proves only $d_{\rm chart}\le r$. The equality
$d_{\rm chart}=r$ additionally requires an exhaustive exclusion of every
weight below $r$. A rational lift supplies an exact rational rank-$r$ upper
witness at its fixed support; it supplies no unrestricted rational lower
bound. “Globally optimal” is prohibited unless a separately registered bridge
from the chart to all essential decompositions, or an unrestricted lower
bound, is proved.

---

## 2. Exact starting point and unresolved gap

The plan begins from the following audited baseline.

| input | exact status | use in Plan 6 | forbidden inference |
|---|---|---|---|
| U₂ chart tail $W_{0..6}=0,W_7=4$ | **THM/Comp**, classification plus exact orbit intersection | positive calibration target for the generic search engine | transport of counts or stabilizers to U₃ or $\mathbb Q$ |
| U₂ seed, chart-group, hinge, and orbit-sum layer | **Comp-Eph** in `theory-2.md` | must be persisted before it gates search | planning directly from ephemeral results |
| exact U₂ code complex and low shells | **THM/Comp** | transition-metric calibration and move-generator baseline | assuming the U₃ kernel has the same low shells |
| U₃ cap-two dictionary | 91,125 columns, syndrome rank 729, kernel dimension 90,396 | primary search universe | treating one support-profile branch as the whole chart |
| prior structured U₃ ISD attempt | **EXP_INCONCLUSIVE** | benchmark and frozen historical comparison | interpreting zero hits as an exclusion |
| `u3_lift.py` | exact export and returned-certificate verifier | final gate for signed rational candidates | claiming it contains a solver or a general lifting theorem |
| four pinned rank-23 schemes | exact source-bound corpus contracts, with existing permission limits | comparison locus when the required payload is legally and locally available | calling the four schemes the rank-23 landscape |
| Phase-7 formulations | **REGISTERED** schemas | optional instruments when executed at an affordable child scope | treating a schema as computed output |

The operational gap is now narrow and explicit: the repository has a generic
decoding idea, but the working `isd_decode.py` instance is U₂-specific; it has
U₃ corpus and lift verifiers, but no structure-first U₃ candidate generator or
lift solver. Plan 6 builds the missing middle.

### 2.1 Findings this plan resolves

| id | finding | required response |
|---|---|---|
| **P6-F1** | `theory-2.md` contains exact but ephemeral facts that its own acceptance protocol forbids using as plan premises | persist and mutation-test them in Phase 0 |
| **P6-F2** | the old U₃ attempt partitions by factor-support profile but does not use the exact goal-incidence equation | compile joint support/profile/seed branches before search |
| **P6-F3** | the practical decoder is hard-coded to the U₂ 64-bit syndrome | separate the decoding engine from universe construction and support 729-bit syndromes |
| **P6-F4** | raw Dumer trials do not exploit seed or port structure | place orbit-reduced seed augmentation and port closure before ISD |
| **P6-F5** | the lift layer verifies returned answers but finds none | add a bounded solver adapter while retaining independent exact verification |
| **P6-F6** | “new,” “lifted,” “inequivalent,” and “optimal” are routinely conflated | enforce the label ladder in §1.1 and candidate-state machine in Phase 4 |
| **P6-F7** | no-hit and cap-overrun records are not exclusions | require complete ledgers and exact negative certificates |
| **P6-F8** | broad registered engines can consume the plan without helping discovery | keep full enumerators, global conductance, module lifts, and topology off the critical path |

---

## 3. Dependency architecture

The critical path is

```text
persist theory-2 facts
        |
        v
generic engine reproduces the complete U2 answer
        |
        v
U3 incidence/profile compiler + verified chart action
        |
        v
seed-orbit augmentation -> port closure -> parity cover/MITM -> structured ISD
        |
        v
exact GF(2) candidate verification
        |
        +--> fixed-support signed/Q lift -> exact Brent verification
        |                                  |
        |                                  v
        +--------------------------> novelty/equivalence/tangent analysis
                                           |
                                           v
                              scoped census and theory synthesis
```

The U₂ transition-metric and fixed-section questions run in parallel after
Phase 0. They improve heuristics and close theory rows, but their success is
not allowed to block the U₃ discovery lane.

---

## 4. Phase 0 — Freeze scope, resources, and the `theory-2` exact layer

**Purpose:** convert every premise used by later phases from prose or
`[Comp-Eph]` into a checked artifact, and preregister every scientific branch
before any search output is inspected.

### 4.1 Deliverables

1. `plan6_scope.json`, containing the exact U₂ and U₃ chart contexts, target
   masks, column orders, group generators, relation types, and forbidden
   transports.
2. `plan6_resource_envelope.json`, freezing per-branch work, memory, disk,
   solver, and checkpoint limits before Phase 3.
3. `theory2_exact.py`, or equivalently scoped modules, producing a canonical
   report for:

   - the 64 U₂ seeds and their ten $G16$ orbits;
   - the four-element completing-seed orbit and partial completion map;
   - the order-48 chart-preserving group $K$, its 36 gadget orbits, and the
     order-12 leader stabilizer;
   - the local 288/42/9 port data and unique fixed-seed wheel completion;
   - the four disjoint leaders, their weight-28 invariant XOR, and its failure
     to lie in the invariant atom image;
   - the 27,000/4,500 hinge multiplicities of the weight-four shell;
   - the wheel/colored-$K_{3,3}$ overlay and three-rim family;
   - the general $U_n$ cap-two incidence formulas and direct checks at $n=2,3$.

4. `p6a_phase0_checks.py`, normal and optimized-mode tests, strict report
   loader, mutation fixtures, and deterministic hashes.
5. Proposed typed child rows added to the registry and taxonomy during plan
   execution; the historical Plan-5 terminal records remain byte-for-byte
   unchanged.
6. `evidence/p6a-phase-0.json` and independent mathematics/scope and
   engineering/certificate reviews.

### 4.2 Gates

- The exact cap-free orbit intersection remains 36 presentations to four U₂
  chart leaders.
- Independent code paths agree on every group order, orbit partition, seed
  completion, hinge count, and incidence bucket.
- The declared group action is checked on every gadget and target coordinate;
  subgroup completeness is not upgraded to full-stabilizer completeness
  without exhaustive ambient coverage.
- The plan validator rejects absent contexts, unknown row IDs, changed frozen
  evidence, unregistered branches, and resource envelopes written after a
  scientific result.

### 4.3 Terminal semantics

Phase 0 is an **ENG/THM** gate. A discrepancy blocks every dependent claim and
is repaired or explicitly reported; it cannot be converted into an EXP
success. No U₃ search begins while a premise remains ephemeral.

---

## 5. Phase 1 — U₂ calibration and finite theory closures

**Purpose:** prove that the new generic machinery reproduces a completely
known answer, then use the finite U₂ instance to test the new metrics without
making them prerequisites for U₃.

### 5.1 Generic search interfaces

Refactor the useful decoding components into import-safe modules with no
universe construction at import time. A search instance supplies:

```text
column masks, target syndrome, weight range, incidence labels,
declared group action, complement action, deterministic branch id
```

The engine supplies exact-cover, meet-in-the-middle, and Dumer/Stern adapters
without assuming a 64-bit target, one fixed seed, the profile $(2,1^6)$, or a
complement that stays in the same coset.

### 5.2 Required U₂ replay

The calibrated Plan-6 pipeline must reproduce the complete answer by composing
two independent paths:

- the existing cap-free classification plus exact chart intersection supplies
  the certified absence of chart words at weights zero through six;
- the new structural search independently enumerates exactly four words at
  weight seven;
- the four completing seeds and one completion per seed;
- one orbit under the verified chart action;
- the complement tail at weights 993 through 1,000.

The structural replay must not import the expected leader list into its search
path. The expected list is used only after weight-seven enumeration for set
equality. Plan 6 does not require a second raw direct enumeration of the U₂
weight-five/six branches that already defeated the historical capped census;
it verifies and composes the independent classification certificate instead.

### 5.3 Parallel metric attempts

Run separately typed attempts for:

1. the exact atom length $\ell_A(d^*)$, currently only bounded above by 11;
2. the exact minimax barrier $\beta$, currently $8\le\beta\le15$;
3. minimum junk-buffer capacity along shortest and barrier-minimizing paths;
4. exact or symmetry-reduced $H_0$ persistence for explicitly bounded
   sublevel graphs;
5. the deterministic atom-versus-basis beam comparison registered in Phase 7.

Word length, barrier, path length, Hamming weight, and buffer capacity are
stored as different fields. A shortest path need not minimize the barrier or
buffer, and the existing 11-step path supplies upper bounds only.

### 5.4 Parallel structural questions

Attempt the cheap exact identifications isolated in `theory-2.md`:

- exhibit direct factors or an equivalent finite presentation certificate for
  $H_{\rm fld}\cong S_3\times S_3$;
- construct an explicit intertwiner with the colored-$K_{3,3}$ action;
- identify or leave open the one-dimensional tangent invariant;
- decide whether the two six-dimensional fixed-section quantities are linked
  by an actual duality, not merely equal in dimension;
- decide whether the two degree-nine incidence systems—weight-three lines
  through a gadget and glue choices at a port—are isomorphic at a typed locus.

### 5.5 T1 wire hull

Implement the exact Hankel/Kalman minimal linear realization proposed in
`theory-2.md` as a typed T1 plumbing layer. It must be canonical up to the
declared similarity relation, preserve the multiplicative slot count, and
report linear plumbing cost separately. It may supply a deterministic branch
ordering or post-candidate invariant; it may not delete T3 bilinear candidates
or claim a rank reduction.

This is an ENG deliverable but not a dependency of the U₃ search unless a
later reviewed pruning theorem explicitly connects the hull to branch
feasibility.

### 5.6 Gates and non-claims

- The U₂ replay is required and exact; failure blocks Phase 2.
- Each metric or structural question may terminate THM, THM-NEG, or
  EXP_INCONCLUSIVE with a complete ledger. These attempts do not block U₃.
- No transition atom is labeled S/G/E without an explicit typed map to PROP
  rewrites.
- No symmetry-reduced persistence computation is called full persistence
  unless the quotient reconstruction theorem is proved.

---

## 6. Phase 2 — Compile the U₃ structural search space

**Purpose:** replace a raw 91,125-column decoding problem by an exact hierarchy
of incidence, support-profile, symmetry, seed, and port branches.

### 6.1 Exact incidence compiler

For support cap two, freeze the theorem

$$
M=\frac{n^2(n^2+1)}2,
\qquad
N_2=\binom{n^3}{2}+3n^2(n^2-1)\binom n2,
$$

$$
N_1=n^9-2N_2,
\qquad
N_0=M^3-N_1-N_2.
$$

At $n=3$, independently enumerate and prove

$$
(N_0,N_1,N_2)=(72{,}441,17{,}685,999).
$$

For a weight-$r$ word with $z$ zero-cover columns, $s$ double-cover seeds, and
excess goal-pair count $q$, every branch must satisfy

$$
s-z=27-r+2q,\qquad q\ge0.
$$

The compiler enumerates every feasible integer tuple $(r,s,z,q)$ in the
declared weight range and crosses it with the eight ordered factor-support
profiles $(1|2)^3$. Empty branches receive exact arithmetic certificates.

### 6.2 Tight rank-23 branch

The first discovery tranche is

$$
(r,s,z,q)=(23,4,0,0).
$$

Only this branch may discard the 72,441 zero-cover columns and require exactly
four seeds plus nineteen cover-one columns. Its resulting column pool has size

$$999+17{,}685=18{,}684.$$

This is a high-priority branch, not a complete rank-23 theorem. Every report
and function name includes `tight` or the full tuple to prevent accidental
promotion.

### 6.3 Verified symmetry action

1. Declare a concrete target-fixing chart subgroup generated by exact row,
   column, transpose, and legal factor symmetries.
2. Verify every generator coefficientwise on $\Phi_3$ and every permutation
   on all 91,125 columns.
3. Deduplicate the generated action as actual permutations; record kernel and
   generator overlaps.
4. Compute orbits on incidence buckets, seeds, compatible seed pairs, and
   canonical seed tuples.
5. Use canonical augmentation so a four-seed orbit is generated without
   materializing all $\binom{999}{4}$ raw tuples.

Any verified subgroup gives a sound exhaustive orbit partition. It is called
the full chart stabilizer only after an exhaustive ambient-stabilizer proof.

### 6.4 Port and compatibility compiler

For each canonical seed tuple:

- compute the residual target and junk syndrome;
- record opened ports and required parity at every tensor coordinate;
- remove columns that violate a proved local parity or capacity bound;
- build seed-pair and seed/glue compatibility graphs;
- partition the residual goal-parity problem before inspecting full junk
  parity, specializing to ordinary exact cover only when the branch really
  has one required incidence per residual goal cell;
- emit a deterministic branch digest from the tuple, profile, residual, and
  admitted column order.

Every pruning rule ships a local proof checker and a counterexample mutation.
Heuristic scores may change order only; they may not delete candidates.

### 6.5 Complement handling

At odd $n$, the capped-universe all-column word has syndrome $J$, so
complementation pairs the $\Phi_3$ and $J\oplus\Phi_3$ cosets. The compiler
creates tandem branch records for the paired cosets. It does not fix a gadget
bit, halve ordinary Hamming weights, or identify the two targets. Any quotient
key retains orientation and both ordinary weights.

### 6.6 Gates

- Formula, direct enumeration, and rank accounting agree.
- Every one of the 91,125 columns appears in exactly one incidence bucket and
  one ordered support-profile branch.
- Every admitted orbit reconstructs to the full labeled set with no duplicate
  or missing member.
- Branch union and empty-branch certificates cover the complete declared
  $(r,s,z,q)$ domain.
- A cap during seed-tuple augmentation is EXP_INCONCLUSIVE and records the
  first unvisited canonical frontier; it is not a smaller “complete” universe.

---

## 7. Phase 3 — Structure-first candidate discovery

**Purpose:** execute the search hierarchy, producing either exact candidates
or auditable frontiers rather than an undifferentiated randomized failure.

### 7.1 Search order

The search runs in the following fixed order.

1. **Positive fixtures:** naive-27 and synthetic syndrome fixtures validate
   the 729-bit engine and certificate round trip.
2. **Tight rank 23:** search $(23,4,0,0)$ by canonical seed tuple.
3. **Improvement tranche:** search every feasible branch at weights 22 down to
   the strongest cheaply certified lower bound, using incidence bounds before
   decoding.
4. **Remaining rank 23:** search non-tight profiles with $z>0$ or $q>0$.
5. **Classification completion:** revisit capped branches with exact methods
   only when Phase 5 attempts a complete chart census.

Finding a candidate does not silently stop other branches. Early stopping is
allowed only for a separately declared “first witness” EXP tranche; the
coverage ledger remains explicit.

### 7.2 Engine cascade

Each branch applies, in order:

1. incidence and support-profile feasibility;
2. verified symmetry canonicalization;
3. seed-tuple compatibility and port closure;
4. goal-side parity cover, with an exact-cover specialization on tight
   branches;
5. junk-syndrome meet-in-the-middle;
6. systematic Dumer/Stern or a structure-restricted ISD fallback;
7. optional deterministic beam ordering as an EXP performance comparison.

An earlier exact layer may close a branch without invoking later layers. A
heuristic layer can find witnesses but cannot close a no-hit branch.

### 7.3 Candidate certificate

Every returned GF(2) candidate includes:

- exact chart context and universe hash;
- sorted distinct gadget indices and factor supports;
- weight, $(r,s,z,q)$, ordered support-profile histogram, and seed tuple;
- direct XOR syndrome equal to $\Phi_3$;
- complete 729-equation GF(2) Brent verification reconstructed independently
  from the indexed factors;
- orbit canonical representative under the declared chart group;
- search-branch and checkpoint hashes;
- explicit statements that rational lift and novelty are not yet known.

The verifier rejects duplicate terms, zero factors, wrong target, wrong chart,
changed column order, subclassed shells, oversized integers, and certificates
whose claimed profile does not match their actual columns.

### 7.4 Coverage ledger

The ledger is append-only and branch-complete. For each canonical branch it
records:

```text
branch id, parent profile, orbit size, admitted columns, pruning counts,
MITM records, ISD parameters, deterministic RNG seed, work units,
wall/CPU time, peak RSS, checkpoints, hits, verified hits,
first unvisited frontier, terminal status
```

The only negative theorem terminal is `EXHAUSTIVE_ZERO` with a certificate
covering every labeled member of the branch. `NO_HIT_AT_CAP`, `TIMEOUT`,
`MEMORY_CAP`, and `SOLVER_UNAVAILABLE` are EXP_INCONCLUSIVE.

### 7.5 Cross-coset constraints

Run any affordable signed-character, Krawtchouk, or LP constraints on the
$\Phi_3$ and $J\oplus\Phi_3$ branches in tandem. A partial character family is
a pruning or falsification instrument only. It is not a full affine coset
enumerator, and U₂'s $2^{64}$ formulation must not be relabeled as the U₃
$2^{729}$ computation.

---

## 8. Phase 4 — Signed/rational lift, exact novelty, and corpus comparison

**Purpose:** distinguish a binary support discovery from a genuine exact
rational matrix-multiplication algorithm and determine precisely what is new.

### 8.1 Candidate state machine

Every candidate moves monotonically through these states:

```text
GF2_VERIFIED
    -> LIFT_EXPORTED
       +-> SIGNED_LIFT_UNSAT_EXACT   [terminal for this signed chart]
       +-> LIFT_INCONCLUSIVE         [terminal until resumed]
       +-> SIGNED_LIFT_SAT
              -> Q_BRENT_VERIFIED
              -> INVARIANTS_COMPUTED
              -> EQUIVALENT_WITNESS
                 | SEPARATED_AT_DECLARED_RELATION
                 | RELATION_OPEN
```

No state may be skipped in evidence. `SIGNED_LIFT_UNSAT_EXACT` applies only to
the fixed signed coefficient chart encoded by the solver; it does not prove
the absence of arbitrary rational or algebraic lifts.

### 8.2 Lift solver

Extend the existing solver-neutral export with at least one bounded adapter:

- SAT/SMT for $\{\pm1\}$ factor signs, with exact rational term-scalar solving;
- or a Gröbner/elimination adapter over the exact fixed-support equations.

The solver is untrusted. Every SAT result is translated to the existing
returned-certificate format and checked independently coefficientwise over
$\mathbb Q$. Every UNSAT claim requires a proof object accepted by an
independent checker; otherwise it is inconclusive. Solver absence is explicit.

### 8.3 Novelty and equivalence

For every exact rational lift:

1. compute intrinsic factor-matroid, quiver, realization, scalar, and other
   proved invariants;
2. compute exact rational tangent rank/nullity with both lower-rank and upper-
   dependency witnesses;
3. compute stabilizer data only inside a declared verified action;
4. compare against every locally available, source-bound pinned scheme allowed
   by its manifest and redistribution contract;
5. search for an exact rational action witness when invariants agree;
6. claim separation only when a proved invariant differs or a complete
   declared equivalence test rejects the pair.

Equal finite fingerprints are bucket membership, not equivalence. Failure to
find a witness is not inequivalence. GF(2) orbit separation is not rational
separation.

### 8.4 Generated-data provenance

New candidates generated entirely by Plan 6 receive their own canonical
source, factor order, hash, and exact coefficient payload. They do not inherit
the permission limitations of external corpus sources. Comparisons against
external schemes still obey each pinned manifest; unavailable payloads remain
unexecuted rather than reconstructed from secondary descriptions.

### 8.5 Registry targets

This phase supplies typed children or successor attempts, not automatic parent
closures, for:

- a new `P6A-STRUCTURED-U3-DISCOVERY/N3-GF2-CAP2` successor that cites but does
  not mutate the frozen `RR-P6-STRUCTURED-U3-ISD-LIFT` terminal;
- `RR-FOUNDATION-GENERAL-LIFTING` at the fixed signed-support chart;
- `RR-P6-RATIONAL-PAIRWISE-RELATIONS` on generated-versus-available pairs;
- `RR-P6-REMAINING-EXACT-Q-TANGENTS` for exact-Q generated candidates;
- `RR-P6-COMPLETE-DEGENERATION-NEIGHBORHOOD` only if a separately declared
  bounded neighborhood is actually executed.

The maximal rows remain OPEN unless their own full completion criteria are
met.

---

## 9. Phase 5 — Scoped optimality and classification attempts

**Purpose:** turn witness discovery into exact chart statements only where
coverage supports them.

### 9.1 Lower-tail exclusion

To prove $d_{\rm chart}=23$, Phase 5 must certify

$$W_0=W_1=\cdots=W_{22}=0$$

for the complete $U_3^{\le2}$ affine coset and provide at least one verified
weight-23 word. Previously proved weight-one/two exclusions may be imported
only through their exact matching chart context. Every remaining weight and
every feasible $(r,s,z,q)$ and support-profile branch must terminate
exhaustively.

If Phase 3 finds a witness of weight $r<23$, the same gate moves to that
candidate value: prove $W_0=\cdots=W_{r-1}=0$ and retain the higher-weight
records as classification data rather than continuing to call 23 optimal.

A tight-branch zero, an ISD failure, a conservation inequality, an LP bound,
or an unvisited seed frontier does not prove this statement.

### 9.2 Rank-23 chart census

A complete weight-23 census requires:

- all tight and non-tight incidence profiles;
- every labeled word or a proved orbit reconstruction under the declared
  action;
- exact syndrome verification;
- orbit/stabilizer counts with Burnside or direct reconstruction checks;
- a separate lift state for every chart orbit;
- no merging of chart, GF(2)-equivalence, and rational-equivalence classes.

The resulting child may close a precisely named
`RR-P6-RANK23-LANDSCAPE/N3-GF2-CAP2-CHART` locus. It cannot close the maximal
rank-23 landscape over arbitrary fields or supports.

### 9.3 Certificate strategies

Permitted exact negative strategies include:

- exhaustive canonical augmentation with reconstruction;
- exact-cover/MITM tables whose collision and complement coverage are proved;
- SAT/ILP UNSAT certificates independently checked against the full branch;
- substitution or flattening certificates with exact hypotheses;
- a new classification theorem whose finite output is intersected with the
  chart by an exact predicate, as in U₂.

Bounded Dumer, beam, local descent, sampled characters, or numerical SDP may
guide branch order but cannot close a branch.

### 9.4 Success hierarchy

Plan 6 reports the strongest achieved level and retains every weaker artifact:

1. **Discovery:** one or more new GF(2) words.
2. **Lift:** one or more exact rational presentations.
3. **Novelty:** a new chart, GF(2), or rational class at a named relation.
4. **Chart upper bound:** a lower-weight witness improves $d_{\rm chart}\le r$.
5. **Chart optimum:** complete lower-tail exclusion proves equality.
6. **Chart classification:** complete orbit/equivalence census at the optimum.

Global rational optimality is outside this hierarchy until a new unrestricted
lower-bound or chart-completeness bridge is registered and proved.

---

## 10. Phase 6 — Extend the theory from the search output

**Purpose:** make discoveries and negative branch structure feed back into the
theory rather than remain isolated candidate files.

### 10.1 Candidate-centered invariants

For every verified GF(2) candidate and exact rational lift, compute at its
declared scope:

- incidence profile, seed count, port/junk distribution, and complement pair;
- support-overlap graph, colored substructures, genus, and automorphisms,
  without assuming the U₂ wheel or $K_{3,3}$ persists;
- factor matroids, quiver ranks, realization/scalar fingerprints;
- tangent complex, stabilizer action, and fixed directions;
- signed support-Gram/SNF diagnostics as chart data, not descended invariants;
- typed restriction, composition, and bounded degeneration relations to known
  schemes where exact certificates exist.

### 10.2 U₃ transition layer

Construct only what is computationally supported:

1. enumerate low-weight U₃ kernel words within declared support/profile
   slices;
2. prove which enumerated moves are complete shells and which are samples;
3. test whether they connect discovered candidates inside bounded sublevel
   graphs;
4. measure atom length, minimax barrier, and junk capacity separately;
5. define S/G/E labels only through an explicit map to typed PROP rewrites.

No U₂ code parameters, atom completeness, pair-groupoid presentation, or
cohomology dimensions transport to U₃ without new certificates.

### 10.3 General theory updates

Update `theory-2.md` or a successor theory document with:

- proved general consequences of the $U_n$ incidence theorem;
- successful U₃ orbit/seed/port reductions;
- exact discovery, lift, and classification results;
- negative structural results and their precise loci;
- the disposition of the U₂ metric and fixed-section questions;
- revised search priorities supported by measured branch reductions.

Do not preserve failed conjectures as facts. Interesting false identifications
are recorded as scoped THM-NEG results when an exact counterexample exists.

### 10.4 Noncritical optional lanes

The following may receive bounded children but are not completion gates:

- full signed MacWilliams or complete dual-shell execution;
- global $2^{936}$ basin conductance;
- $\mathbb Z_4$ hulls and equivariant module lifts;
- topological or analytic proof grammars;
- general PROP coherence or minimal higher resolutions;
- full degeneration neighborhoods;
- unrestricted rational normal forms or quotient stacks.

They become critical only through a reviewed plan amendment showing a concrete
dependency on candidate discovery or exact branch closure.

---

## 11. Phase 7 — Integration, registry reconciliation, and review

### 11.1 Required integration artifacts

- `p6a_phase0_checks.py` through the final phase checker;
- canonical per-phase reports under `evidence/p6a-phase-*.json`;
- search and lift coverage ledgers with stable hashes;
- candidate manifests and exact returned certificates;
- updated `claims_registry.json`, `registry_taxonomy.json`,
  `research-registry.md`, `historical_threads.json`, and
  `implementation_status.json`;
- `verify_all.py` integration in normal and optimized modes;
- final mathematics/scope, certificate, and engineering reviews.

### 11.2 Registry reconciliation rules

1. Historical Plan-5 evidence and terminal states are immutable.
2. A new exact theorem gets a typed child with its own context and evidence;
   it does not retroactively rewrite an earlier EXP attempt.
3. Every Plan-6 attempt ends THM, THM-NEG, EXP_INCONCLUSIVE, or DEFERRED under
   its declared contract.
4. Every OPEN parent touched by the plan lists the exact child and the boundary
   that remains open.
5. New candidate IDs are stable and content-derived, not order-of-discovery
   labels.
6. The validator rejects any “new,” “lifted,” “inequivalent,” “optimal,” or
   “complete” claim lacking its required evidence transition from §1.

### 11.3 Review protocol

Before execution, the plan receives three independent reviews:

- architecture/dependency review;
- mathematics/scope review;
- feasibility/resource/certificate review.

Each implemented phase then receives independent mathematics/scope and
engineering/certificate reviews by reviewers who did not implement it. The
lift and optimality phases additionally require a certificate review. Findings
are assigned stable IDs, severity, disposition, and regression tests. No
blocker or major finding is waived silently.

---

## 12. Initial resource envelope

Phase 0 freezes the machine-readable envelope before scientific execution.
The initial limits below preserve the scale of the existing structured-U₃
attempt; raising them requires a reviewed amendment, not an edited ledger.

| resource | initial hard limit | terminal on exhaustion |
|---|---:|---|
| Dumer/Stern trials | $2^{28}$ per declared profile tranche | EXP_INCONCLUSIVE with next RNG/work index |
| resident memory | 4 GiB per process | EXP_INCONCLUSIVE with first unadmitted record |
| MITM table | $2^{25}$ admitted records per table | EXP_INCONCLUSIVE with deterministic frontier key |
| CPU time | 3,600 seconds per declared profile tranche | EXP_INCONCLUSIVE with checkpoint |
| lift solver | 3,600 seconds and $2^{28}$ solver nodes per candidate/adapter | LIFT_INCONCLUSIVE unless checked SAT/UNSAT proof returned |
| artifact disk | 16 GiB total Plan-6 working evidence | phase pause before loss or truncation; never silent eviction |

The initial Dumer budget is exactly eight parent support-profile tranches times
$2^{28}$ trials. Incidence, weight, seed, and port subbranches share the budget
of their parent profile; creating more subbranch names does not create more
work allowance.

Parallel workers receive disjoint deterministic branch ranges. Work counts are
additive and deduplicated by branch key; parallelism does not change the cap.
The profile-tranche partition is frozen in `plan6_scope.json` and may not be
refined after results are seen merely to multiply the available budget.
Checkpoints are atomic and content-addressed. No test imports a module that
starts a search, writes files, invokes a solver, or accesses the network.

Exact finite tasks expected to fit comfortably—formula checks, 91,125-column
bucket enumeration, generator verification, and U₂ replay—are required ENG/THM
gates rather than cap-based experiments. If their preflight exceeds the
envelope, Phase 0 must revise the architecture before execution.

---

## 13. Proposed registry disposition map

The exact child IDs are validated and added in Phase 0. This table fixes their
intended relation to existing parents.

| existing or new row | Plan-6 disposition | parent boundary retained |
|---|---|---|
| `P6A-THEORY2-EXACT-LAYER/U2-GF2-CAP2` | persist the ephemeral U₂/chart and general-incidence premises | no general-field or unrestricted-support theorem |
| `P6A-GENERIC-SEARCH-REPLAY/U2-GF2-CAP2` | exact replay of the four-leader chart | no new U₂ configuration expected or claimed |
| `RR-P5-EXACT-WORD-DISTANCE-DSTAR/PLAN6-EXACT-ATTEMPT` | exact or capped atom-distance attempt | upper 11 remains the only imported distance fact until closed |
| `P6A-U2-FILTERED-METRICS/U2-GF2-CAP2` | separately typed barrier, buffer, and bounded-persistence attempts | no exact metric promoted from the recorded path alone |
| `P6A-U3-INCIDENCE-COMPILER/N3-GF2-CAP2` | exact buckets, profiles, action, and seed/port branches | no rank or lift result by compilation alone |
| `P6A-STRUCTURED-U3-DISCOVERY/N3-GF2-CAP2` | structure-first successor search plus mandatory lift queue; cites the frozen prior attempt | bounded no-hit proves no exclusion |
| `RR-FOUNDATION-GENERAL-LIFTING/N3-GF2-TO-Q-SIGNED-SUPPORT` | fixed-support signed lift child | arbitrary rational/algebraic lifting parent OPEN |
| `RR-P6-RANK23-LANDSCAPE/N3-GF2-CAP2-CHART` | census attempt for all rank-23 chart words/classes | arbitrary-field/support landscape parent OPEN |
| `RR-P6-RATIONAL-PAIRWISE-RELATIONS/GENERATED-CANDIDATES` | exact comparisons for generated and available pinned lifts | unexecuted pairs and full corpus parent OPEN |
| `RR-P6-REMAINING-EXACT-Q-TANGENTS/GENERATED-CANDIDATES` | exact-Q tangent certificates for new lifts | corpus-wide and moduli parents OPEN |
| `P6A-U3-CHART-LOWER-TAIL/WLE22` | exhaustive exclusion attempt across all chart branches | no unrestricted rational lower bound |
| `P6A-U3-TRANSITION-SLICES` | low-shell and filtered-geometry children on explicitly bounded slices | no complete U₃ transition presentation |
| `RR-P6-COMPLETE-DEGENERATION-NEIGHBORHOOD/GENERATED-BOUNDED` | optional typed neighborhood attempt | full neighborhood parent OPEN |
| `RR-P5-MODULE-LIFTS`, `RR-P7-Z4-HULL` | optional bounded children or reviewed deferral | formulations are not outputs |

---

## 14. Phase acceptance matrix

The filenames below are proposed implementation names and become normative
when Phase 0 freezes them in `plan6_scope.json`. A reviewed rename must update
the scope manifest, implementation status, evidence bindings, and commands
together.

| phase | proposed primary artifacts | minimum acceptance commands |
|---|---|---|
| 0 | `plan6_scope.json`, `plan6_resource_envelope.json`, `theory2_exact.py`, `p6a_phase0_checks.py`, `evidence/p6a-phase-0.json` | `python p6a_phase0_checks.py`; `python -O p6a_phase0_checks.py` |
| 1 | `gadget_search.py`, `u2_search_replay.py`, `u2_filtered_metrics.py`, `wire_hull.py`, `p6a_phase1_checks.py`, `evidence/p6a-phase-1.json` | `python p6a_phase1_checks.py`; `python -O p6a_phase1_checks.py` |
| 2 | `u3_incidence.py`, `u3_chart_action.py`, `u3_branch_compiler.py`, `u3_branch_coverage.json`, `p6a_phase2_checks.py` | `python p6a_phase2_checks.py`; `python -O p6a_phase2_checks.py` |
| 3 | `u3_structured_search.py`, `u3_candidate.py`, `u3_search_coverage.json`, `p6a_phase3_checks.py` | `python p6a_phase3_checks.py`; `python -O p6a_phase3_checks.py` |
| 4 | `u3_lift_solver.py`, `u3_candidate_analysis.py`, `u3_lift_coverage.json`, `p6a_phase4_checks.py` | `python p6a_phase4_checks.py`; `python -O p6a_phase4_checks.py` |
| 5 | `u3_chart_census.py`, `u3_census_coverage.json`, `p6a_phase5_checks.py` | `python p6a_phase5_checks.py`; `python -O p6a_phase5_checks.py` |
| 6 | `p6a_theory_synthesis.py`, reviewed theory update, `p6a_phase6_checks.py`, `evidence/p6a-phase-6.json` | `python p6a_phase6_checks.py`; `python -O p6a_phase6_checks.py` |
| 7 | registry/status/review updates, `p6a_phase7_checks.py`, final evidence aggregate | `python p6a_phase7_checks.py`; `python -O p6a_phase7_checks.py`; `python verify_all.py --suite full --mode both` |

Every phase checker reruns all prerequisite phase gates or verifies immutable
hash-bound prerequisite reports. The optimized command must exercise the same
scientific assertions; it is not a reduced smoke test.

### 14.1 Terminal matrix

| phase | required result | legal non-theorem terminal | blocks next critical phase? |
|---|---|---|---|
| 0 | persisted exact premises, registered branches, frozen resources | none for a false premise; repair or block | yes |
| 1 | generic engine enumerates the U₂ leaders and composes with the independent lower-tail certificate | metric/structural side attempts may be EXP | U₂ replay yes; side attempts no |
| 2 | exact U₃ buckets, branch compiler, verified action | capped seed augmentation may be EXP for affected search branches | yes for any claimed-complete branch |
| 3 | verified candidates or full capped-search ledger | EXP_INCONCLUSIVE | no; Phase 4 processes any hits |
| 4 | every hit gets an exact lift state and novelty state | lift/equivalence may remain inconclusive | no; unresolved states stay explicit |
| 5 | exact chart theorem where coverage closes | EXP_INCONCLUSIVE | no |
| 6 | theory updated to exactly match evidence | optional lanes may defer | yes for final integration |
| 7 | registry/evidence/reviews/full suite consistent | none | final gate |

---

## 15. Failure modes the implementation must test

1. Complement canonicalization loses the low-weight orientation.
2. A U₂-only 64-bit mask truncates a U₃ 729-bit syndrome.
3. A support-profile branch is confused with a goal-incidence branch.
4. Tight rank-23 pruning is applied to non-tight profiles.
5. A declared subgroup is called the full stabilizer.
6. Canonical augmentation misses a seed tuple or emits it twice.
7. A heuristic score deletes rather than reorders candidates.
8. A no-hit cap is serialized as an exhaustive zero.
9. A GF(2) candidate is labeled rational before exact lift verification.
10. Signed-chart UNSAT is promoted to no rational lift.
11. Equal invariants are promoted to equivalence.
12. Failure to find an action witness is promoted to inequivalence.
13. A chart optimum is promoted to global tensor rank.
14. An unavailable external payload is reconstructed or inferred from a
    secondary report.
15. Candidate or coverage hashes omit the column order, target, or chart.
16. Resume changes RNG order, work accounting, or the set of visited branches.
17. Parallel workers overlap or leave a gap in the deterministic partition.
18. A solver or search runs at import time or under a validation-only command.

Each failure mode gets at least one mutation fixture before the phase that
could make the corresponding claim.

---

## 16. Completion definition

Plan 6 is complete when all of the following hold:

1. every required ENG gate passes in normal and optimized modes;
2. the generic search pipeline independently enumerates the four U₂ leaders
   and composes them with the existing exact lower-tail certificate;
3. the U₃ incidence/profile/action compiler has exact coverage at its declared
   scope;
4. every search branch and candidate has a legal terminal state and complete
   ledger;
5. every GF(2) hit has an explicit lift state, and every exact rational lift
   has an explicit novelty/equivalence state;
6. every optimality or classification statement is backed by exhaustive
   coverage of precisely the locus named;
7. every touched registry parent records what the new child closes and what
   remains OPEN;
8. `theory-2.md` or its reviewed successor agrees with the final evidence;
9. independent final mathematics/scope, certificate, and engineering reviews
   are clear;
10. the full repository verification suite passes without weakening prior
    fixtures or rewriting frozen evidence.

Completion does **not** require that a new configuration exist. The preferred
scientific outcome is a new exactly lifted and demonstrably inequivalent
rank-23—or lower—configuration. The minimum acceptable scientific outcome is
still substantive: persisted reduction theory, a validated U₃ search engine,
honest branch frontiers, and exact closures or negative results at every locus
the evidence actually covers.
