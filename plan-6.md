# Plan 6 — Structure-first gadget discovery

## Goal

Use the reductions in `theory-2.md` to search the support-at-most-two
$U_3$ chart for new low-rank presentations of
$\langle3,3,3\rangle$, attempt exact signed/rational lifts of every valid
GF(2) hit, and turn the observed structure into proofs or sharper questions.

The critical path is experimental:

```text
exact calibration -> U3 branch compiler -> structured search
                  -> exact GF(2) check -> rational lift
                  -> comparison / scoped exclusion -> theory update
```

There are no activation records, review registries, lifecycle overlays, seals,
or certificate schemas. A run either produces an independently checkable
mathematical object or a plainly labelled bounded experimental result.

## Exact starting point

The column dictionary contains every triple of nonzero coordinate forms of
support one or two. With row-major coordinates, forms are ordered by support
size and then lexicographically, and columns use

```text
index = ((A_form_index * M) + B_form_index) * M + C_form_index.
```

For $n=3$, $M=45$, so $|U_3|=91,125$. The expansion map has rank 729
and kernel dimension 90,396. The target $\Phi_3$ has 27 terms.

For the goal-incidence count $c(g)=|\operatorname{supp}(g)\cap\Phi_n|$,
every cap-two column has $c(g)\le2$. With

$$
M=\frac{n^2(n^2+1)}2,\qquad
N_2=\binom{n^3}{2}+3n^2(n^2-1)\binom n2,
$$

$$
N_1=n^9-2N_2,\qquad N_0=M^3-N_1-N_2,
$$

the $U_3$ buckets $(N_0,N_1,N_2)$ are
$(72,441,17,685,999)$. Consequently a target word has at least 14 columns.

For a word of rank $r$, let $z,u,s$ count selected columns of incidence
zero, one, and two, and let $q$ be the number of paired cancellations on
the 27 goal coordinates. Then

$$
s-z=27-r+2q.
$$

The tight rank-23 branch $z=q=0$ therefore has exactly $s=4$ seed columns
and $u=19$ single-cover columns. The incidence/profile capacity matrix, with
profiles ordered as $(111,112,121,122,211,212,221,222)$, is

$$
\begin{pmatrix}
702&2700&2700&9963&2700&9963&9963&33750\\
27&216&216&1674&216&1674&1674&11988\\
0&0&0&27&0&27&27&918
\end{pmatrix}.
$$

There are 23,023,000 feasible joint incidence/profile histograms in that tight
rank-23 branch. A histogram is a branch descriptor, not a candidate and not a
proof of coverage.

The compact calibration is executable:

```bash
python theory2_exact.py
python u3_search.py summary
```

## Phase 1 — Reproduce the $U_2$ control

Before trusting a generic search engine, reproduce the complete $U_2$
control:

- no presentation of weight at most six;
- exactly four cap-two weight-seven presentations;
- the four form one chart orbit and each has one completing seed;
- every returned word passes the full 64-coordinate syndrome check.

Use the existing exact classification and chart tools. Search heuristics need
not rediscover all four with equal frequency, but the exhaustive/calibration
mode must reproduce the exact answer.

## Phase 2 — Compile the $U_3$ search structure

Build one reusable $U_3$ compiler that exposes:

- canonical columns, expansion masks, incidence buckets, and support profiles;
- branch descriptors $(r,z,u,s,q)$ and joint incidence/profile histograms;
- seed-to-port compatibility and remaining-syndrome lower bounds;
- the basis-permutation sandwich action and dihedral factor symmetries;
- canonical representatives for seeds, partial words, and completed words.

Every proposed symmetry generator must be checked on all 91,125 columns for
bijectivity, target preservation, and expansion equivariance. Do not claim
that the generated group is the full tensor stabilizer.

Complementation maps the $\Phi_3$ coset to the $J+\Phi_3$ coset and
maps weight $r$ to $91,125-r$. It may share computations but is a distinct
target; complementary words never enter the rational-lift queue.

## Phase 3 — Search in structural order

Search rank 23 first, beginning with the tight $z=q=0,s=4,u=19$ branch.
Only widen to $q>0$, $z>0$, or ranks 22 down to 14 when results justify
the cost.

Use this engine cascade:

1. orbit-reduced seed selection;
2. port compatibility and forced-coordinate propagation;
3. parity-cover or meet-in-the-middle completion;
4. structured split-syndrome/ISD on the unresolved residue;
5. SAT/ILP only for branches whose reduced instance is small enough to
   encode directly.

Heuristics may prioritize profiles but must never treat overlapping priority
queues as a partition of the mathematical search space.

Every hit is immediately reconstructed from its column indices and checked
against all 729 Brent coordinates. Store only:

- sorted column indices and target;
- the computed incidence/profile summary;
- the search command, random seed if any, elapsed time, and work count;
- for a completed result, the exact GF(2) presentation.

Raw logs, duplicated reports, review commentary, and environment inventories
are disposable.

## Phase 4 — Lift and compare

For every exact $\Phi_3$ hit of rank at most 23:

1. export its fixed support through `u3_lift.py`;
2. solve the sign/scalar equations over the exact declared locus;
3. feed any returned answer back through the independent 729-equation
   verifier;
4. remove zero/duplicate terms and reject any rank or support drift;
5. compare with locally available, source-verified rank-23 schemes using exact
   invariants and explicit actions.

A failed bounded lift is only a failed attempt for that support. A different
hash, chart orbit, or tangent rank is not by itself rational inequivalence.
Unavailable external coefficient files are skipped; they do not block the
search.

## Phase 5 — Scoped optimality

There are three legitimate levels of conclusion:

1. a new verified GF(2) word or rational lift;
2. exhaustive exclusion for an explicitly enumerated branch;
3. complete chart exclusion below a rank, obtained only after all branch
   descriptors at that rank are exhausted.

A timeout or work cap is reported with its first unvisited branch/work index
and remains experimental. It is not converted into a theorem by metadata.

Priority proof routes are incidence inequalities, exact branch enumeration,
symmetry-reduced covering arguments, and independently checkable UNSAT
instances. Global conductance, topology, and module-lift programs stay off the
critical path unless search data gives them a concrete target.

## Phase 6 — Feed results back into theory

For candidates and informative near misses, compute:

- incidence and support-profile distributions;
- port graphs and overlap/Gram data;
- exact tangent rank and declared action tangent;
- factor matroids and finite-field normal forms;
- transition distance or barriers only where actually computed.

Update `theory-2.md` with proved identities, reproducible measurements, and
sharpened open questions. Put durable exact algorithms in code and compact
facts in the theory; do not create a second status database.

## Immediate implementation order

1. Keep `u3_search.py` as the canonical dictionary and candidate verifier.
2. Add and exhaustively check the $U_3$ symmetry action.
3. Implement the tight rank-23 seed/port compiler.
4. Run bounded completion experiments and inspect real pruning rates.
5. Add structured ISD only for residues left by the structural compiler.
6. Send exact hits to `u3_lift.py`.
7. Attempt lower ranks or wider branches based on measured results.

The plan is successful if it yields a verified new object, a genuine scoped
exclusion, or a quantitatively useful frontier that changes the next
experiment. Producing process artifacts is not a result.
