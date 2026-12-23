# R2 · What is a geometric operation?

[Campaign R](../campaignR.md) · [Realizations](composition.md) · [Calculations](cuts.py) · [Records](../../artifacts/campaignR/cuts.json)

## A common interface

Here is a proposed representation with explicit tests for the domains it can handle. An interface is a finite family of typed ports, with an equivalence relation identifying references to the same source. A diagram carries a set of witnesses $W$ with restriction maps to input and output assignments and a guard on the witnesses. A witness may contain an ordered expression, an attaching path, a choice of logarithm sheet or a schedule. Its boundary assignments respect the equivalence relation. Ports typed as resources need an explicit copying or splitting operation if used twice.

Compose by taking pairs in $W_1\times W_2$ with equal restrictions to the whole common boundary. Keep the hidden boundary as part of the proof. A cut records the two pieces and their matching restrictions. Juxtaposition uses an ordinary product for independent systems. A rewrite is a directed change with a proof of the required comparison. A two-cell between rewrite paths requires its own compatible witness. One can first use sets, then graphs of moves and complexes with specified attachments. For topological spaces use continuous restrictions and the subspace topology. Replacing ordinary fibre products by homotopy pullbacks would change the problem and needs its own laws.

This organizes the [dimension-indexed equational work](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/dimension-indexed-equational-campaign.md), [guarded equations](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory147-common-guarded-equations.md) and [geometric compiler](../../poly_complex_atg.md#11-the-geometric-compiler) around the operation of gluing. A signed identity, a proof of equality in the intended quotient and a running program require different witnesses.

| Domain | Primitive piece | Retain at the seam | Earliest obstruction |
|---|---|---|---|
| Gadget | Rank-one occurrence | Three factor labels, coefficient, output | Off-target residual |
| Pascal | One addressed choice | Slot, letter, input identity | Distinct prefix cuts at one site |
| Work2 | Based route | Attaching word and orientation | A nonbounding commutator |
| Associahedron | Graft of ordered trees | Intermediate witnesses | Failure at three inputs, or holonomy at four |
| EML | One partial gate | Both arguments and log guard | A rotated expression can change value |
| Rooted arrivals | Graft at a parent | Direction and elapsed steps | Equal shapes with different clocks |
| Polynomial arithmetic | Monomial product decomposition | Coefficient domain and allowed units | An absent proper factor or a missing divisibility lift |

A generic representation earns its use when it **transports an operation**. Each row still requires a realization. No equivalence of these categories is presumed.

## When laws emerge

Composition of a fixed diagram is associative up to the canonical reassociation of tuples, as proved in [the polynomial companion](composition.md#1-what-should-the-representation-remember). For a binary operation, choose a witness set $W(a,b;c)$ for each boundary. Its two three-input solution spaces are
$$
\bigsqcup_u W(a,b;u)\times W(u,c;z),\qquad
\bigsqcup_v W(b,c;v)\times W(a,v;z).
$$
A bijection natural in boundary assignments transfers actual derivations. Equality of nonemptiness transfers possibility. A common refinement can explain why both are possible while recording different histories. A coherent associator requires equality of the composites between the extreme four-input bracketings around the pentagon. For reversible exchanges of independent addresses the transposition squares to the identity and adjacent exchanges satisfy the braid relation by comparing permutations of triples. These statements require that every intermediate move be legal. For example two writes requiring an initial empty slot can each succeed alone and fail in sequence.

**A sufficient law without declaring a permutation quotient.** If the same carrier has two everywhere-defined products $\circ,\star$ with a common two-sided unit $e$ and interchange $(a\star b)\circ(c\star d)=(a\circ c)\star(b\circ d)$, insert the units into $(a\star e)\circ(e\star b)$ and $(e\star a)\circ(b\star e)$. This gives $a\circ b=a\star b=b\star a$. Interchange then gives associativity by taking the upper-right entry to be $e$. This is the Eckmann–Hilton argument. Addition and multiplication have different units, and a sequential wire need not have parallel boundary type. These are actual reasons this proof cannot simply be used for every diagram.

[Work 1783](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/hyperaddition-associativity-span-theorem.md) supplies a hostile comparison. Identify residues modulo seven under sign and write $q$ for this quotient. Add by allowing either sign. Enumerating all 256 input-output panels, coherent triples project onto both sets of intermediate labels, yet 12 pairs differ in size. At $(1,1,2;2)$ four source triples cover one left and two right intermediates. Above the quotient, the same source tuple supplies all bracketings at once. Below it, histories cannot be matched bijectively. Independently all sixteen Boolean binary operations give six associative commutative operations, two associative asymmetric ones, two symmetric nonassociative ones and six with neither property. On this set equality of the five four-leaf values detects exactly the associative operations. This is a finite value check, weaker than coherence of proofs.

## Cuts and observations

**Descent criterion.** A chosen cut $c$ with incident boundary data descends through a surjective observation $p$ exactly when its observed cut is constant on each fibre of $p$. Necessity follows by composition, sufficiency by evaluating on any representative. If the requirement is a complete family of cuts, apply the same proof to the set of attainable cuts. A probability distribution requires equality of the pushforward laws. Recovering a unique construction is a stronger requirement again.

The words $xy,yx$ have equal Pascal counts and different first letters. For an exchangeable lift of a site $\alpha$, $|\alpha|=n$, a prefix of length $k$ has count law
$$
\Pr(\beta\mid\alpha)=\prod_i\binom{\alpha_i}{\beta_i}/\binom nk,\qquad |\beta|=k .
$$
Choose the addressed slots of the prefix uniformly. Conditioning on its contents leaves uniform orders within both pieces. Thus nested cuts agree under either grouping by counting ordered partitions. The 24 addressed permutations of $xxyy$ split $4,16,4$ at length two. This constructs a compatible randomized section and exhibits why it cannot recover a chosen source order. A geometric compiler must decide which demand it has.

**Context theorem.** For a boundary with possible histories $H$, freeze a set of future contexts $C$ and the whole response $R(h,c)$ including impossibility. Histories have a common deterministic summary sufficient for every context exactly when its fibres refine equality of response rows. The quotient by equal rows is minimal. The proof applies the descent criterion to the row map. When contexts include prefixing by each permitted next move with labelled failure, equality is a right congruence by substitution. For a finite scalar table the least dimension of a *linear* factorization over a field is instead its rank, by rank factorization and the product inequality. Three rows $(1,0),(0,1),(1,1)$ require three deterministic symbols and two linear coordinates. The map $[2]$ has full rank over the rationals yet misses the integral target 1. This separates communication, linear dimension and integrality in the earlier [wire tests](../campaign14_wires.md).

Pairwise compatibility can fail globally. On three binary ports prescribe differences modulo two along the three edges. Each relation projects onto the whole local alphabet. The joint lift has two witnesses if the sum of differences is even and none otherwise, since any initial bit forces the other two. The eight explicit triangles in the archive verify both outcomes. For repeated use of one bit, the diagonal has two assignments while its marginal product has four. An unequal pair of consumer requests exposes the missing guard.

## A theorem for the compiler

Fix an acyclic program in which every gate feeds an output, a labelled output sink remains, each gate runs once and the state records **logical** live values, including values temporarily off site. Executed gates form a lower ideal $I$. Every maximal gate of $I$ has a user outside $I$ or feeds the sink. Hence it is live. Every live gate is executed. Taking the downward closure of the live gate identities recovers $I$ exactly. A dead gate with no users, an evicted value excluded from the logical inventory or recomputation breaks this proof.

Conversely, if every successful continuation lists all remaining gate IDs once, the language of such continuations determines the residual set by reading any one word. Thus there is no nontrivial exact quotient of distinct viable ideals preserving that language. One can still compress the **description** of each ideal. Physical locations, openings and forgotten allocations may need extra state.

### Replay on the false splice

Reconstruct case 1874 from the XLV third edits with the existing [XLVI graph](../fortysix/compiler.py). Traverse every legal cut at peak 17. Closure recovers all 18,804 visited masks including dead ends. A second bottom-up labelling by viable gate and child-language pairs gives 17,053 distinct nonempty languages, exactly the viable masks. The two capacity floors are 69 and 36 and the joint floor is 105. In the XLVII failed splice the proposed gate 42 is absent from the source choices 20,21,32,35,38.

| Observation on viable states | Classes | Classes with different joint prices | Nonsingletons tied on price |
|---|---:|---:|---:|
| Number live | 12 | 3 | 8 |
| Sorted multiplicities capped at three and single-use ID sum parity | 287 | 179 | 77 |
| Same plus all viable next gates | 16,923 | 20 | 110 |
| Viable next gates alone | 15,892 | 830 | 129 |
| Logical live IDs | 17,053 | 0 | 0 |

This sorted observation deliberately forgets order. XLVII's shuffled, ordered list has a different equivalence relation. The viability test uses future knowledge as a mathematical control. Even with this knowledge some merged prices disagree. A useful next target is the smaller observer that asks only for **one** jointly optimal, replayable continuation.
