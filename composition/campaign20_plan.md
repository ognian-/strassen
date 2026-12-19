# Campaign XX assessment · Which folds survive the next operation?

19 December 2026 · [Campaign XIX](campaign19.md) · [Earlier scope](campaign19.md#recommended-next-experiments) · [Pilot](fold_pilot.py) · [Results](../artifacts/campaign20/fold_pilot.json) · [Independent checks](../test_fold_pilot.py)

**Recommendation.** Use the fold line across the recurring experiments. For each proposed identification of states, specify the observations, the allowed next operations and the outputs a decoder must recover. Ask for the smallest extra information that makes the identification work. The strongest immediate targets are six-mode Fox H, Jones planning and arriving unions. The same test exposes a failure of scalar chiral readouts and separates Walsh price recovery from recovery of a winning tree.

Sections 2–6 apply those ideas to our data and give new pilot results. Section 7 proposes the next experiments. The earlier preliminary Jones calculation is included here with an upper bound and a reproducible checker.

## 1. What the historical line actually established

I used the [source register](../poly_complex_sources.md) and checked the cited documents against the public [audit-4 continuation][pc] at commit `b0b5416e2567c51dce4047d60ee34fdc2055e96f`. The companion checkout on the main branch ends earlier. These are scoped results of the numbered Theories. The table distinguishes their mathematical settings from the experiments below.

| Primary sources | What survives a fold and what can go wrong |
|---|---|
| [12][12], [30][30], [35 §6][35] | Chain-level comparison requires compatible maps and homotopies. In the relative example a collapsed edge can still occur inside the attaching word of a higher cell. Transport the word with its signs. |
| [47 §§1–2][47], [63 §8][63], [75 §§2–8][75] | Boundary response, labelled distances and the history of a gluing answer different questions. A four-arm star and its reduced mesh agree in electrical response but disagree on two disjoint pair connections. The partition product checks whether gluing creates a cycle. |
| [100 §2][100], [138 A–B][138], [138.19][sign] | For composable group maps the new kernel contribution is the intersection of the outer kernel with the first image. For presentations, retain collapsed objects and how they attach. The signed path example breaks the chain identity when both edges receive the same sign. |
| [128.40][128], [143.102][143], [150.154][150] | Sharing expression nodes can preserve evaluations and derivatives with occurrence addresses. A last-letter state can preserve a scalar walk but fail for weighted transport. The direction example has an integral discrepancy of $7^{180}$ between two orders of saturation and identification. |
| [191.36][191v], [191.214][191s], [191.223][191], [192.33][192], [198.181][198] | Binomial reflection retains the address of each orbit. The RDIC Laplacian splits into two sectors over the rationals. A linear dimension bound for the full symmetric space depends on that input domain. Compatibility with affine cube completion imposes an additional condition. |
| [228][228], [234][234], [235 §§2, 5][235] | Equality inside every fibre characterizes exact recovery of a specified value. Fibre minima and maxima compose even when actual values differ. Static multiplicity does not determine the rate of path information loss. A derivative can reveal a branch invisible in the value. |
| [260][260], [306][306], [307 §§1–3][307] | Preserving incidences alone does not ensure the desired comparison. In the symmetric rational energy model, include the ports used for later coupling before minimizing a realization. A concrete coupling reactivates an invisible coordinate, raising the necessary external state count from two to three. |
| [317][317], [342][342], [387][387], [389][389] | Two integer elimination orders need intermediate congruences modulo 3 and 5 for a common period-22 answer. Distinct higher maps can share a boundary. A minimum-energy section can fail to respect a differential. The integral Walsh and Haar lattices can differ even on shared spectral subspaces. |

**The operational test.** On a fixed set of states let $o$ be a reported quantity and let $w$ range over legal continuations, including the empty one. For total deterministic updates set
$$
 x\sim y\quad\Longleftrightarrow\quad o(wx)=o(wy)\text{ for every }w.
$$
This is the coarsest exact fold for that task. Identical states must support the same future outputs, and prefixing any action to $w$ proves that the classes themselves support the updates. For partial operations include legality in the output or specify the external side information. For a common optimal witness the relevant test is intersection of all the sets of optima in a class. Even pairwise intersection need not suffice.

This finite argument transfers the question in Theory 307 to new settings. The symmetric pencil theorem itself assumes a fixed positive metric and specific couplings. It does not supply a theorem about discrete prices.

## 2. Fox H · Two more scalars suffice on six modes

Use the [XIX formal radical convention](campaign19_math.md#h-three-orders-are-sharp-for-six-nonnegative-real-modes). For $Q=(u\cdot X)(v\cdot X)$ with $u,v\ge0$, let $M_k$ be the vector of square-free radical coefficients of
$$
 \sum_{i\le j} [X_iX_j]Q\,(i+j)^k(\sqrt i+\sqrt j-\sqrt{i+j}).
$$
Keep $M_0,M_1$ in full. Write $a$ for the five entries of $M_2$ with radicands $1,2,3,5,6$ in that order. **The following two scalar readings together with the retained orders determine $Q$** over the nonnegative reals.
$$
 (1,1,1,5,11)\cdot a,\qquad (3,5,6,5,3)\cdot a.
$$

The observation rank is 15, compared with 13 after two full orders and 18 after three. Both readings mix formal channels. They require access to those channels or to the indicated linear combinations at the producer.

**Why these measurements work.** Put $z=(1,2,3,4,5,6)$. On the eight-dimensional kernel of $M_0,M_1$ the response $D\mapsto\nabla D(z)$ has rank two. Restricting the two displayed readings to that kernel gives rank two and their common kernel kills the gradient. Thus two is minimal for linear recovery of this gradient on the unrestricted linear observation fibre. This leaves open whether one extra scalar could suffice for the nonlinear product class.

**Certificate on the remaining six dimensions.** The checker constructs a rational basis of the remaining kernel. Write $H(c)$ for the Hessian of its general element with six coefficients $c$. Take all three-row and three-column minors of the leading five-by-five block, up to transpose. Multiply each of the 55 cubics by each of the 21 quadratic monomials in $c$. These quintics span the full space of dimension $\binom{10}{5}=252$.

The [certificate](../artifacts/campaign20/fold_pilot.json) gives 252 independent column indices in quadratic-major order. Evaluation on the 252 nonnegative integer vectors summing to five gives rank 252 modulo 1009. The [second check](../test_fold_pilot.py) expands the same minors coefficient by coefficient and gets rank 252 modulo 1,000,003. Either full rank proves the rational span. A common zero of the cubics must annihilate all pure fifth powers, hence must be zero. Every nonzero difference in this kernel has Hessian rank at least three.

Equal gradients give equal values at $z$ by homogeneity. At value zero both nonnegative products vanish. Otherwise normalize each factor to one there, keeping the common product scale. The two sums of normalized factors agree. Writing $4AB=(A+B)^2-(A-B)^2$ gives a difference of two squares, of Hessian rank at most two. The certificate forces equality. The unrestricted rational question for **only** $M_0,M_1$ remains open.

## 3. A common calculation for arriving unions and Jones prices

Let $S$ be a set of labels already inserted and $f(S)$ a scalar or vector observation. Write its unique Boolean expansion in the complement variables as
$$
 f(S)=\sum_{T\cap S=\varnothing} a_T,\qquad
 A(S)=\bigcup_{T\cap S=\varnothing,\ a_T\ne0}T.
$$
For insertion of any set $R$, the coefficients of $f(S\cup R)$ as a function of $R$ are exactly the surviving $a_T$. Möbius inversion recovers them. Their support union $A(S)$ determines the survivors since an originally active $T$ survives exactly when $T\subseteq A(S)$. Thus **equality of $A(S)$ is necessary and sufficient for all future insertion answers**. The update removes every support hit by a new label, including any other labels left in no surviving support.

For arbitrary idempotent insertions and clears, the coarsest exact state is the membership of every essential variable in $S$. A variable is essential if toggling it can change $f$ in some setting. For two inputs differing on it, set every other variable to such a setting. This continuation separates the inputs. Inessential coordinates never affect the answer.

### Unions

For each of the 240 eight-axis panels fix its centre, axis identities, depth and query function to be the [XIX inclusion–exclusion correction](campaign19_math.md#i-sharing-lifted-states-across-arriving-unions). The counts sum classes **inside each panel**, including the empty mask.

| Task | States across panels |
|---|---:|
| Literal masks | 61,440 |
| Current scalar answer only | 882 |
| All future insertions | **3,951** |
| All future insertions and clears | **11,474** |

The pilot compares all $240\cdot256^2$ insertion answers. Of these panels 154 have constant output. The 23,670 lifted keys in XIX measured shared acquisition work across panels. The numbers here measure the states of an already specified answer function. Building the table, transferring it across panels, charging the first consumer and extending to unseen axes remain separate tasks.

At centre 294,001 and level 2, order the axes as $(2,4,8,10,12,16,41,53)$. Masks 244 and 246 give $-536870912$ and agree after every insertion. Clearing base 16, present in both, gives 0 and $-67108864$. The test reconstructs this witness directly from lifted observations.

### Optimal Jones scheduling

Use [XIX's centred support coefficients](campaign19.md#j-jones-comparisons-and-chiral-operations). Here $a_T$ is a vector of charges relative to the greatest label in $T$, zero off $T$. The observation is the vector of next charges, with zero for a repeated label. Minimize over active labels only. Choosing $i$ pays the surviving entries at $i$ and removes all supports containing it.

To recover the number of optimal orders, let $d$ be the active size and $e$ the new active size after choosing $i$. Insert the other $d-1-e$ newly inert labels freely into a winning child order, multiplying its count by $(d-1)!/e!$. Sum over minimizing first choices. To recover the lexicographically first order, merge the sorted inert labels with each optimal child by repeatedly taking the smaller available head. Apply the same rule to initially inert labels. This reconstructs the missing order information without keeping all inert prefixes in the optimization.

| Primary XIX cases | States | Candidate transitions |
|---|---:|---:|
| Sixteen full subset programs | 262,144 | 1,835,008 |
| Folded solver | **126,986** | **942,196** |

All sixteen primary cases and all ten stress cases reproduce the optimum, first order and full tie count. On the box batch the number of states per model falls to two. On the four primary perturbation batches it is 12,287 each. The Python pilot scans surviving coefficients at each step. The smaller state count alone gives no wall-clock speed guarantee.

### The boundary rank is exactly 432

Retain the [64 boundary failure masks from XIX](campaign19.md#avoiding-4-5-and-11), projecting away supports meeting tests 4, 5, 6 or 11. Labels here start at one. Those masks contain 3, 12 and 13, have equal membership for 1 and 2, and allow every other remaining bit to vary. A support is $T=F\cup U$ for a failure mask $F$ and a node's consumer set $U$.

* On the 64 supports with equal membership for 1 and 2, the sum of the centred dimensions $|T|-1$ is 352.
* On the other 64 supports, $F$ must omit both. Among allowed consumer sets supplying exactly one, the graph has only $\{1\},\{2\},\{2,3,10\}$. This gives at most one direction on each of 32 supports with 1 alone. For 2 alone there is one direction on each of 32 supports, plus one more on the 16 containing 10.

This yields $352+32+32+16=432$ for every profile on those masks. In particular the 448 active columns in XIX cannot all become independent by varying arithmetic scales alone. The pilot obtains ranks 64, 384 and 432 cumulatively, in both charge models. It starts with the 64 old tuples, makes 384 individual private-input edits on failing tests and then 64 edits of $w$ or $g$ on the branch where tests 1 and 2 pass. Each edit adds $2^{2048}$. The checker recomputes every failure mask and charge, then eliminates modulo 1,000,000,007. The upper bound proves equality over the rationals.

Both earlier families vanish in this projection. The new lower bound on the overall comparison dimension is **$89,088+2,816+432=92,336$**. A productive next search must change the failure family. On the $e=0$ branch of the [actual equations](residuals.py), passing test 4 forces $n=p=q=z=0$ by nonnegativity. Tests 1 and 2 then vanish together precisely for $h=j=0$. To split them while retaining the other conditions, start at $e>0$.

## 4. Chiral operations · A value can hide the next bracket

Use [XIX's four-label experiment](campaign19.md#repeated-labels-and-slot-changes), with zero-based labels in this section. A nonzero internal symbol $(D,i,j)$ reports $[D\subseteq T]([i\in U]-[j\in U])$ on a record $\varnothing\ne U\subseteq T$. A right attachment of $k$ replaces $D$ by $D\cup\{k\}$. This follows from the actual level-zero simple pole $[E_{12},L_k]=[k\in T]E_{12}$.

On $m$ labels give each record the integer price $\sum_{a\in U}2^a$. Sum after attaching the set $S$ and put $r=|D\cup S|$. Then the observed coefficient is
$$
 (2^i-2^j)2^{r-2}3^{m-r}.
$$
For each $T$ containing $D\cup S$, summing over consumers gives $(2^i-2^j)2^{|T|-2}$ by pairing terms with $i$ and $j$ interchanged. Summing over the other possible labels of $T$ gives the formula.

An attachment leaves a nonzero output fixed for $k\in D$ and multiplies it by $2/3$ otherwise. Thus the original output and singleton extensions determine $D$. Once its size is known, the sign, power of two and odd part of $2^i-2^j$ recover the ordered pair. This works for arbitrary $m$ under these prices.

For four labels the symbols $(\{1,2\},1,2)$ and $(\{0,1,2\},0,2)$ both give $-18$. Attach label 0 on the right. They give $-12$ and $-18$. The test replays this with matrix commutators. The best numbers of distinguished symbols with zero through four **fixed** additional singleton probes are $29,37,45,49,49$. The original value plus probes $0,1,3$ therefore suffices and three additional probes are necessary in this model. These count observations. The [six-bit formal code](campaign19.md#repeated-labels-and-slot-changes) already handles the entire alphabet. Symmetric charges can still annihilate every readout.

1. For grafts, preserve the side of attachment and generator identity. In the separate graded example [Work2 23](https://github.com/ognian-/poly_complex/blob/a06cdf89ddd4526251a034eedc9ba3c3e2e5bf5e/work2-23.md), identifying odd generators by degree misses a swap invisible modulo two. [Work2 24](https://github.com/ognian-/poly_complex/blob/a06cdf89ddd4526251a034eedc9ba3c3e2e5bf5e/work2-24.md) checks sign composition per face before summing.
2. Keep the two reasons for a vanishing scalar distinct. A zero current remains zero under every further bracket. A nonzero current with cancelling record contributions can become visible after attachment. The formula above describes a particular nonsymmetric test family.

## 5. Walsh · An interval of prices and a set of witnesses

Apply [Theory 234][234] to the [XIX placements](campaign19.md#recovering-a-third-target). Fix the tree and first two targets. Fold the possible third targets by their distance from zero and set of labelled first moves on shortest paths. For each class compute the least and greatest Steiner costs, plus the partition by exact cost. Fibre minima and maxima can be combined in any order along successive partitions. Their equality certifies a common price.

| Panel | Original classes | Classes with price variation | Classes after adding price | Equal-price pairs with no shared winner |
|---|---:|---:|---:|---:|
| Fit | 16,047 | 187 | 16,235 | 12,318 |
| Held out | 45,873 | 652 | 46,536 | 57,432 |

The largest spread is two moves. In configuration 3, targets 5592 and 8855 have distance five and first-move mask 16, with prices 13 and 15. Up to three prices occur per class. Given the class and a shared lookup table, two extra bits can therefore report the price in this sample. In the held-out data one price-refined class still contains 81 targets. The full tight-branch replay finds no common optimal tree for any pair within the original classes. A fixed-length message selecting an actual winner given the class and price can require **seven bits** on this sample. Ranking within the class attains seven. These conditional counts do not price construction of the lookup table or generalize to unseen placements.

This explains why recording one scalar per associahedral interval is risky. The interval can index shared computation while retaining the distinct boundary choices that later operations can use. [Theory 342][342] makes the related distinction between a shared indexing structure and the cost of expanding every route.

## 6. Integral and combinatorial controls

**RDIC.** [Theory 191][191s] uses rational reflection sectors. On one reflected pair modulo $2^d$, the map $(x,y)\mapsto(x+y,x-y)$ has kernel $\{(0,0),(2^{d-1},2^{d-1})\}$. Keeping the high bit of $x$ resolves the ambiguity. At depth three, $(0,0)$ and $(4,4)$ give equal sectors. The second row contributes the binary direction $(1,1)$ at the last lift and the first contributes none. The test checks the actual flag routine and exact reconstruction at depths one through three. This is a control for a proposed sector representation. It gives no claim that these are two specific rows of a historical digit panel.

**Directions and ATG.** Keep [Theory 150's][150] integral residual and [XIX's split of labelled cells](campaign19_math.md#g-shortest-example-in-a-two-position-family). There is a simple sufficient fold for fixed wire price $s$. Store cell demand $D$ and its full degree polynomial $P$. Under a specified split, demands and polynomials multiply. Compute $D-s\sum_{i\le b}[z^i]P$ only at the joined allowance. For a varying partition keep the order of cells used in the ideal test.

Here is a counterexample to composing just the current rank and price on the actual Theory 150 grid. Use the [XIX partition convention](nineteen/wires.py), which takes the indicated six column heights for one block and groups the remaining points in lexicographic order. The three profiles below have zero coloops in the [XVII convention](seventeen/wires.py). Each product therefore has just one cell.

| First block heights | Profile | Polynomial | Price at allowance 0 |
|---|---|---|---:|
| $(6,6,6,5,0,0)$ | $(23,21,0)$ | $1+20z+2z^2$ | 23 |
| $(6,6,5,4,2,0)$ | $(23,23,0)$ | $1+22z$ | 23 |
| Common continuation $(2,0,0,0,0,0)$ | $(2,2,0)$ | $1+z$ | 2 |

The first two have identical demand, available dimension one and wire price at allowance zero. Append the common continuation and allow a single global factor of seven. At total allowance one the two cumulative dimensions become 22 and 24. With demand 46 the exact prices are $\lceil 46/22\rceil=3$ and $\lceil 46/24\rceil=2$. The [test](../test_fold_pilot.py) rebuilds the partitions and checks both orders. This is a failure of the present-price summary. Both examples obey the endpoint-box rule, so the [thirteen-copy result](campaign19_math.md#g-shortest-example-in-a-two-position-family) is unaffected.

**Compiler, transport and matrix search.** The [DAG example][128] preserves repeated occurrences and the [signed fold control][sign] preserves orientation. For a compiler state keep the remaining ordered output requests, the active signed forms and the dependencies required to reuse them. For a projection keep the actual residual slice space and maps on every leg that can still be projected. Equal rank triples alone are useful strata. To justify merging search states one needs a transport of all allowed next projections, local costs and certificates. Positive controls must continue to admit their planted covers. These are proposals for the campaign.

## 7. Recommended changes to Campaign XX

1. **Jones and arriving unions.** Replace the old 384-column target by the exact 432-dimensional result on the current boundary and the search for genuinely new masks. Compare the folded order solver against full subset planning including wall time, updates, memory, first order and tie count. Separate acquisition of lifts, subsequent queries and first-consumer reassignment. Test changes to the panel itself.
2. **Fox H and directions.** Test whether one extra scalar can recover products when the gradient need not be recovered on the entire linear space. Keep the two-order rational question separate. On seven modes begin with the rank of the missing gradient. For heterogeneous direction records use the full degree profiles, then test how much can be dropped for a fixed range of future allowances.
3. **Chiral and Walsh.** Fit a small family of legal next attachments for each proposed summary. Test repeated labels, signed slot changes, disjoint contractions and Jacobi before accepting it. Use price intervals as bounds and reconstruct a tree before claiming a winner. Retain the twelve-bit nonlinear target comparison, local rotation experiments and mixed-parent gate extension.
4. **RDIC, matrix and execution.** Check row deletion after restoring addresses and any required parity information. Keep the five-base search, rank-eight census, rank-nine stratification, joint circuit synthesis, overlap deletions, frozen six-batch validation and independent prime checks from the [standing scope](campaign19.md#recommended-next-experiments).

For every attempted fold archive either a decoder with its allowed operations and cost or an explicit equal-summary pair and the continuation that separates it. A static value, an extremal bound, an actual witness and a distribution of lifted histories have different verification requirements.

## Reproduction

Run at repository root with Python 3.11 or later, the archived inputs and g++ with C++17 support. The pilot invokes the existing sixteen-leaf solver.

```bash
python -B -m composition.fold_pilot > /tmp/strassen-fold-pilot.json
cmp /tmp/strassen-fold-pilot.json artifacts/campaign20/fold_pilot.json
python -B -m unittest -v test_fold_pilot test_chiral_pilot test_composition19
```

The [tests](../test_fold_pilot.py) include independent finite-state refinement for every three-variable Boolean function, lifted-row replay of the deletion witness, direct pricing of every six-test permutation on 30 panels, matrix commutators and a second Fox H rank certificate. All 34 tests passed and the pilot replay matched byte for byte.

[pc]: https://github.com/ognian-/poly_complex/tree/b0b5416e2567c51dce4047d60ee34fdc2055e96f
[12]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-12.md
[30]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-30.md
[35]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-35.md
[47]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-47.md
[63]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-63.md
[75]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-75.md
[100]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-100.md
[138]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-138.md
[228]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-228.md
[234]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-234.md
[235]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-235.md
[260]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory260.md
[306]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory306.md
[342]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory342.md
[sign]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory138-fold-hostile-controls.md
[128]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory128-EML-DAG-fold-preservation.md
[143]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory143-prefix-equitable-boundary-fold.md
[150]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory150-interaction-Smith-fold.md
[191v]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory191-reflection-fold-values.md
[191s]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory191-spectral-fold-similarity.md
[191]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory191-rdic-fold-spectral-adapter.md
[192]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory192-folded-lower-bound.md
[198]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory198-completion-fold.md
[307]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory307-metric.md
[317]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory317-metric.md
[387]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory387-synthesis-v1.md
[389]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory389-synthesis-v1.md
