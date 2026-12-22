# Can two Collatz predecessor families stay separate?

22 December 2026 · [XXXIII scope](campaign33_plan.md) · [Earlier cyclic experiment](campaign30_joins.md) · [Delayed attachments](campaign32_proofs.md#delayed-attachment-on-certified-paths) · [Pilot](rival_pilot.py) · [Evidence](../artifacts/campaign33/rival_pilot.json) · [Tests](../test_rival_pilot.py)

**Include the rival-component question as a separate assignment.** The 22 December handoff `collatz-rival.md` proposes a valid conditional mixing argument. It also identifies the missing step between observing a sum and computing a test from individual inputs. The most useful next experiment is to enforce several actual predecessor identities on one integer, while testing a control that preserves the same affine symmetry.

Three further deductions narrow the search.

* [Equal-depth tests](#exactly-what-an-extra-predecessor-level-buys) form a strict hierarchy. For every fixed depth two dense colors can pass all such tests and fail at the next level.
* [Delayed mixing](#how-long-can-a-required-layer-stay-small) can defeat every linear bound on the sufficient ambient precision under the supplied abstract hypotheses. One fixed disjoint coloring suffices.
* [A dimension bound](#what-can-the-letters-implement) for the exact proposed diagonal survives simultaneous template perturbations of any relative common codimension below one. This closes a proposed way around the exact-template obstruction. A test with different entries and the desired ranks remains a separate question.

## Which hypothesis does a missing leaf supply?

Use $C(n)=n/2$ on even integers and $C(n)=3n+1$ on odd integers, counting each operation separately. Write $T$ for the odd-to-odd map. If an integer never reaches 1, an odd iterate $b>1$ prime to 3 also avoids 1. The powers $2^a$ for $1\le a\le6$ cover the six units modulo 9. Choose the unique exponent with $2^ab\equiv1\bmod9$. Then $(2^ab-1)/3$ is an odd multiple of 3 with parent $b$. Such leaves have the form $n_j=6j+3$.

There is an important qualification to the handoff's gap argument. A gap in a finite certification run supplies unresolved leaves. To infer a rival, a leaf must actually fail to reach 1. The marked target $b$ can be on a cycle or a nonrepeating orbit. The entire complement of the 1-tree is invariant in both directions. The set of starts reaching a specified $b$ need only be closed under taking predecessors.

The [XXXII delay bound](campaign32_proofs.md#delayed-attachment-on-certified-paths) concerns the price of forgetting a start before a suffix is revealed, even on certified paths. It supplies no rival. Keep its three-deviation extension independent.

For $q_t=3^t$, $H_t=\lceil 10.46\ln q_t\rceil+7$, let $A_t,B_t$ be the sets of $0\le j<q_t$ reaching 1 and $b$ respectively by $H_t$. A genuine rival makes them disjoint. In experiments we keep a hit bit for each target, including simultaneous membership.

### External input and elementary consequences

[Kenny Lau, Theorem 1.3 and Remark 1.4](https://hexagonmath.org/pdf/2610.00249v2#page=1) give at least $\lfloor c(u)N\rfloor$ odd positive starts $x<N$ reaching a fixed odd target $u$ prime to 3 within $\lfloor10.46\ln(x/u)\rfloor$ ordinary steps. We use this statement as a premise. The Lean formalization has not been rerun.

Take $N=\lfloor9q_t/32\rfloor$. Retain multiples of 3. Prepend the leaf above to every remaining start, using $x$ in place of $b$. The leaf is below $64N/3\le6q_t$, costs at most seven extra steps, and has at most two sources, itself and its parent. Hence each family has at least $\alpha q_t$ members for all sufficiently large $t$, with any fixed $0<\alpha<9\min(c(1),c(b))/64$.

Set $F(n)=64n+21$ and $G(j)=64j+35$. Then $F(n_j)=n_{G(j)}$ and $3F(n)+1=64(3n+1)$. The extra six halvings preserve the first odd parent. Neither target is a candidate leaf, $G(q_t-1)<q_{t+4}$, and the clock increases by at least six. Therefore, for $X=A,B$,

$$
X_t\subseteq X_{t+4},\qquad G(X_t)\subseteq X_{t+4}.
$$

These are inclusions on actual integers. Modulo $3^r$, $G$ is one cycle. Indeed $G^d(j)-j=(63j+35)(64^d-1)/63$, and $v_3(64^d-1)=2+v_3(d)$ since each cubing adds one and a power prime to three adds none. Thus the valuation of the difference is exactly $v_3(d)$. This also proves agreement of the residue partitions with the [XXX orbit order](campaign30_collatz.md#a-concrete-connection-to-the-cyclic-control).

## What the two counts prove

Let $a_c,b_c$ count the labelled starts in the class $c$ modulo $3^r$. Define

$$
M_{r,t}=\sum_c\min(a_c,b_c),\quad E_{r,t}=M_{r,t}/q_t,\quad
P_{r,t}=\sum_c a_cb_c,\quad
\Delta_{r,t}=\frac{P_{r,t}-P_{r+1,t}}{2q_t^2/3^{r+1}}\quad(r<t).
$$

A one-answer classifier seeing $r$ low trits loses exactly $M$ labelled copies at optimum. The opposite-label conflict graph in each class is complete bipartite, with a matching saturating the minority and a cover of that size. The matches at different levels can reuse starts. When the caller accepts either true answer, discard the doubly labelled starts from both sides before taking the minimum. The reported $M$ retains both copies.

$P_{0,t}=|A_t||B_t|$, $P_{t,t}=M_{t,t}=|A_t\cap B_t|$. The consecutive difference counts ordered opposite-label pairs at exact valuation $r$. Each pair forces an error at one endpoint under the majority classifier. Every misclassified copy has at most $2q_t/3^{r+1}$ partners. Hence **$\Delta_{r,t}\le E_{r,t}$**, including for overlapping controls. The converse fails even when both sets are dense at a given precision. For example, use the disjoint sets $0\bmod9$ and $3\bmod9$. For $t\ge2$ they give $E_{0,t}=1/9$ and $\Delta_{0,t}=0$.

### Review of the common subsequence

Take any two families satisfying the two inclusions and the eventual density bound. Disjointness is unnecessary. The following argument verifies the handoff's (2) and (3).

1. On $\mathbb Z_3$ let $\lambda$ be uniform probability. Normalize the counting measures by $3^t$. Along one subsequence $t_i$, take limits on every fixed cylinder, for both families and all offsets $t_i-4l$, $l\ge0$. This countable diagonal extraction yields compatible finite measures. A fixed cylinder contains at most its uniform proportion of the whole range once the precision is high enough. Each limit therefore has density $0\le f_l\le1$ with integral at least $\alpha$.
2. Within each family the limit measure at offset $l$ dominates separately $1/81$ times the next measure and $1/81$ times its pushforward under $G$. The factor is $3^{-4}$. Nothing requires adding the two bounds. The positive sets $S_l=\{f_l>0\}$ satisfy $S_{l+1}\subseteq S_l$ and $G(S_{l+1})\subseteq S_l$ modulo null sets.
3. Their intersection has measure at least $\alpha$. It is invariant modulo null sets because $G$ preserves measure. The single cycle on every finite quotient gives the same relative measure in every cylinder of a fixed depth. Uniqueness on the cylinder algebra forces the invariant indicator to be constant almost everywhere. The intersection has full measure.
4. Write $f,g$ for the two densities at offset zero. For every fixed $r$ the limit of $E_{r,t_i}$ is at least $\int\min(f,g)\,d\lambda>0$, by comparing each cylinder's minimum of integrals with its integral of the minimum.
5. The limit of $\Delta_{r,t_i}$ is the conditional expectation of $f(X)g(Y)$ for independent uniform 3-adic points conditioned on $v_3(Y-X)=r$. This follows by counting cylinder pairs modulo $3^{r+1}$. Both conditional marginals are uniform by translation invariance. Choose $\tau>0$ with both sublevel sets below $\tau$ of measure less than $1/4$. The union bound gives a simultaneous lower bound $\tau^2/2$ for every fixed layer. This product calculation requires no independence of arithmetic trajectories.

Taking $\delta=\tau^2/4$, for each fixed $k$ there are arbitrarily large $t\ge k$ with $\min_{r<k}\Delta_{r,t}\ge\delta$. One subsequence and one constant work. The choice of how far along it to go can depend on $k$. Coincident residues supply no common physical start.

## Exactly what an extra predecessor level buys

**First level.** For a fixed odd parent $u$ prime to 3, its candidate leaf children are $(2^au-1)/3$ with $a$ in one positive class modulo six. Increasing $a$ by six applies $F$ to the leaf and $G$ to the index. Thus constancy of an unbounded leaf coloring on first-parent classes is exactly $G$-invariance. For clocked witnesses the same change costs six more halvings.

**Second level.** The [pilot](rival_pilot.py) locates the following opposite colors among the synthetic splits. Each arrow is one odd jump, with the exponent counting the halvings after the odd step. The search skips common endpoints at or below 5.

| Split | First start and exponents | Second start and exponents | Common physical integer |
|---|---|---|---:|
| Fixed geometric | $9\to7\to11$ via $(2,1)$ | $309\to29\to11$ via $(5,3)$ | 11 |
| Changed root rule, both indices at least 81 | $645\to121\to91$ via $(4,2)$ | $1293\to485\to91$ via $(3,4)$ | 91 |

A genuine component label must agree after any such meeting. For finite visits this is a necessary condition under the rival hypothesis. Merely sharing a future does not imply the same hits by the same deadline. For example, the first pair uses five and ten ordinary steps to meet.

**New strict hierarchy for equal numbers of odd steps.** Fix any $d\ge1$. Color each candidate leaf by $T^d(n)\bmod4$, taking values 1 and 3. This coloring respects every meeting $T^e(n)=T^e(m)$ for $0\le e\le d$. It is $G$-invariant by the first-level observation. Both colors have positive lower density at this fixed $d$. Take $n=2^{d+1}u-1$ with $u$ chosen in the unique class modulo 3 making $3\mid n$. The first $d$ exponents are all one and $T^d(n)=2\cdot3^d u-1$. The two parities of $u$ produce both colors in arithmetic progressions.

Yet $7$ and $29$ differ modulo four and both go to $11$. Lift each backwards through $d-1$ unit-producing odd predecessors and one final leaf predecessor. At every unit, among exponents 1 through 6 there are three legal choices, two unit-producing and one leaf-producing. The two starts now have different colors and meet at step $d+1$. The archive gives full paths for $d=1,2,3,6,12,24$, and the tests independently replay every depth through 24.

This is a family of controls indexed by $d$. It does not assert one coloring surviving every depth or every unequal-time meeting. The density lower bounds here may depend on $d$. The construction identifies an experiment that goes beyond increasing a fixed common depth, namely requiring one label along multiple paths with **different** numbers of odd steps.

## How long can a required layer stay small?

**New counterexample to a rate from the two inclusions alone.** There is a single coloring of the nonnegative integers into two disjoint classes of positive lower density, invariant under $G$, such that for infinitely many $k$, throughout $k\le t\le3^{\lfloor k/8\rfloor}$,

$$
\min_{r<k}\Delta_{r,t}=o(1)
$$

uniformly as those $k$ increase. In particular no $t=O(k)$ guarantee for all sufficiently large $k$ follows from the hypotheses of the mixing lemma.

Every integer is uniquely $G^d(j_0)$ for a root $j_0$ outside the image $35\bmod64$. Give the entire orbit the color of its root. Start at $s=16$ and take successive cutoffs $s'=3^{\lfloor s/4\rfloor}$. For roots $3^s\le j_0<3^{s'}$, put $r=\lfloor s/2\rfloor$, $m=3^r$. Use the index $i$ for which $G^i(0)\equiv j_0\bmod m$, $0\le i<m$. Color the first $\lfloor m/2\rfloor$ indices A and the rest B. Color the finitely many earlier roots arbitrarily.

For each integer height $s\le u<s'$, $[3^u,3^{u+1})$ contains whole periods modulo $m$. Each color therefore occupies at least a third of that shell before omitting nonroots. At most a fraction $1/64$ plus one rounding unit is lost. Each color has positive lower density, even using just the previous full shell. The truncations inherit both inclusions.

Now let $k=2s$ and $k\le t\le s'$. Predict the color directly from the index of the observed $j\bmod m$. Every orbit in the range has depth at most $t$ since $G(j)\ge3j+2$. Older roots contribute at most $(t+1)3^s$ points. For a current root the observed index advanced by $d\le t$ modulo $m$, so a mistake requires one of at most $2t$ indices next to the two color boundaries. Uniformity over the full range gives

$$
\Delta_{r,t}\le E_{r,t}\le(t+1)3^{s-t}+2t/3^{\lfloor s/2\rfloor}.
$$

Both terms tend uniformly to zero in the stated interval. The troublesome $r$ moves with $k$, which is why the common-subsequence theorem survives. This construction obeys the parent-preserving affine rule, with no claim of respecting every Collatz predecessor.

## What can the letters implement?

For disjoint sets, the proposed diagonal on $x\in R_t=\mathbb Z/3^t$ and units $u$ has entries

$$
D_t(\xi)_{x,u}=1-\mathbf1_{A_t}(x)\mathbf1_{B_t}(x+u\xi).
$$

Its rank is full at zero. When $v_3(\xi)=r<k$, multiplication by the units is uniform on the exact valuation layer, so its corank fraction is $\Delta_{r,t}$. Nonzero multiples of $3^k$ have no promise. At overlap the zero-sum corank fraction is $|A_t\cap B_t|/q_t$.

### Check against the cited model

The [OpenAI test definition](https://github.com/openai/math/blob/main/preprints/The-Tate-conjecture-for-divisors-in-positive-characteristic-December-19-2026/build/main.tex#L704-L785) assigns one local tuple of letters to each symbol. Each tensor summand reads each cell at most once. The common list, simultaneous conjugation, possible joint errors and closure matter. The [quantitative corollary](https://github.com/openai/math/blob/main/preprints/The-Tate-conjecture-for-divisors-in-positive-characteristic-December-19-2026/build/main.tex#L994-L1028) permits a finite quotient of an arbitrary abelian group and arbitrary finite workspace. The earlier theorem's bounded kernel assumption would be a problem for $t-k$ growing. Use the corollary.

With one row $a=s+1$. For fixed characteristic different from 3, quotient order $q_0=3^k$, prime powers $s\asymp k^2$, joint relative error $\eta$ and zero-sum corank $f_0$ at most $k^{-10}$, the three terms $s^4\eta,s^2a f_0,s^2q_0(1-\delta)^a$ are respectively $O(k^{-2}),O(k^{-4}),o(1)$ for fixed $0<\delta<1$. The corollary excludes such tests when cell memory is polynomial in $q_0$ and list length and maximum template dimension are $q_0^{o(1)}$. Computing $\xi=\sum z_i$ first bypasses the proposed interface. A memory polynomial in $3^t$ has no automatic polynomial bound in $q_0$.

### Literal diagonal, including joint errors

Suppose at least two cells implement exactly $I_{\rm memories}\otimes D_t(\sum z_i)$ in this layout, $A_t,B_t$ are disjoint, and $\Delta_{k-1,t}>0$. Let $3^h$ be the minimal positive period of $\mathbf1_{B_t}$. A pair at valuation $k-1$ forces $h\ge k$, since a smaller period exponent would put the two starts on the same side.

Hold $x\in A_t$ fixed, specialize every other memory to a diagonal entry and leave the first memory intact. Varying a second symbol and the workspace multiplier supplies scalar matrices with coefficient functions $\mathbf1_{B_t}(z+uv)$ of the first symbol $v$, for all $z$ and all units $u$. This uses the allowed identity to subtract the displayed output. The span, including the constant, has dimension at least $1+\varphi(3^h)$. Over an algebraic closure, translation projects onto each nonzero Fourier coefficient by character orthogonality since 3 is invertible. Period minimality requires a character of order $3^h$, and unit dilations supply all characters of that order. Thus the number of nonidentity letters satisfies $D\ge2\cdot3^{h-1}$.

With zero template errors, at least $3^h$ templates are required. Indeed any two symbols distinct modulo $3^h$ admit a scalar combination separating zero from identity. At fixed memory dimension there are finitely many multiplicity vectors. Each symbol belongs to the orbit closure for some fixed sum of blocks. The characteristic polynomial of the separating combination survives closure. A common block in those two sums would have to have all eigenvalues zero and all eigenvalues one. This verifies the handoff's exact-template argument.

**New bound with joint errors.** Let $d_j$ be the dimensions of the common templates, $L$ their number and $D_0$ the maximum dimension. Even for $0\le\eta<1$, exact reproduction of the literal matrix requires

$$
L D_0^2\ \ge\ \sum_{j=1}^L d_j^2\ \ge\ 1+2\cdot3^{h-1}.
$$

To see this, send each coefficient vector $c$ of an affine combination of letters (including identity) to its list of matrices on all templates. A vector in the kernel vanishes on all direct sums and simultaneous conjugates. After the allowed perturbation its combination still kills the common error kernel. Thus its rank is at most $\lfloor\eta\dim M\rfloor$. This upper bound survives Zariski closure by the minors. Restrict now to the subspace of coefficient vectors giving scalar matrices on every actual symbol. On this subspace a vector in the template kernel gives the zero scalar function, since a nonzero scalar matrix would have full rank. Evaluation into scalar functions therefore factors through a space of dimension at most $\sum_j d_j^2$. Apply the preceding Fourier bound.

The distinction is important. The **letters** may have simultaneous perturbations. The required **output matrix** is exact. Different entries, an approximate output matrix or a construction satisfying only the rank promises need separate arguments. The displayed obstruction is independent of workspace size and the numerical budget on $D$.

## Finite replay

Run `python -B -m composition.rival_pilot` for JSON on stdout and `python -B -m unittest test_rival_pilot` for independent checks. The [archive](../artifacts/campaign33/rival_pilot.json) stores $M,P$ from $r=0$ through $t$, each $\Delta$ as an unreduced count and denominator, and for $k=1,\ldots,t$ the first minimizing layer and reduced minimum over $r<k$. The size triple counts hits at 1, hits at 5 and common starts. `neither` means unresolved by this clock. For the minus map $3n-1$, the odd cycles through 1 and 5 are disjoint. Its intrinsic affine rule is $64n-21$, giving $64j+28$ on indices. Only the seeded shuffles use the historical plus ordering for both signs.

| Map | Steps at $t=4$ | Hits at 1, 5, both | $M$ | Exact-valuation pair counts |
|---|---:|---|---|---|
| Plus | 53 | 50, 46, 44 | 46, 45, 45, 44, 44 | 1515, 508, 174, 59 |
| Minus | 53 | 27, 24, 0 | 24, 23, 17, 8, 0 | 432, 152, 53, 11 |
| Plus | 128 | 78, 74, 72 | 74, 74, 73, 72, 72 | 3844, 1287, 427, 142 |
| Minus | 128 | 27, 25, 0 | 25, 24, 18, 9, 0 | 449, 159, 55, 12 |

All four rows agree with the handoff, including direct pair enumeration. All 18 combinations of $t=7,9,11$, two signs and horizons $32,H_t,512$ reproduce [XXX's sizes and last three layers](../artifacts/campaign30/attachments.json) and their seeded shuffles. The tests also enumerate all 510 nonconstant binary indicators on $\mathbb Z/9$ for the scalar-span bound.

| Example at $t=11$ | Both | Neither | $M_{10,11}$ | First weakest layer over $r<11$ | Minimum $\Delta$ |
|---|---:|---:|---:|---:|---:|
| Plus, 32 steps | 181 | 176,509 | 181 | 10 | 0 |
| Plus, 134 steps | 81,399 | 81,010 | 81,873 | 10 | 0.250665 |
| Minus, 134 steps | 0 | 86,340 | 17,292 | 8 | 0.065649 |
| Minus, 512 steps | 0 | 61,846 | 25,127 | 10 | 0.105429 |
| Fixed geometric split | 0 | 0 | 29,589 | 2 | 0.139131 |
| One change of root coloring | 0 | 0 | 154 | 4 | 0.000863 |

The fixed split from the handoff uses the leading base-64 digit of $63j+35$, separating digits 1–7 from 8–63. Applying $G$ multiplies that expression by 64. Both colors occupy a fixed fraction of each complete geometric interval up to rounding, so even the last complete interval gives positive lower density. The residue-separated control has zero gaps at all $r\ge1$. The last row is a finite illustration of delayed mixing. Use the fixed split below $3^4$, then color new roots by the two halves of the cycle modulo $3^4$ and inherit along $G$. Its minimum falls from 0.022151 at $t=7$ to 0.004100 at $t=9$ and 0.000863 at $t=11$. The proof above uses an infinite series of changes. None of the plus-map experiments supplies a known rival, and we use no density premise on the minus map.

## Next discriminating experiment

Start with unequal odd depths, beginning with a difference of one. Use the first few actual inverse words $P_a(u)=(2^au-1)/3$ and their forward returns. Carry the target, ordered exponents, valuation sum, signed affine translation, integer range and remaining ordinary clock. Keep each physical integer consistent across heights and all jointly required transitions. A residue with different representatives at successive checks is a failed lift. On minus use $(2^au+1)/3$.

1. Begin with the static minority matching. Add one observation at a time. Find the first change in the best error or the smallest pair of hidden histories whose common answer fails after a legal update. In reverse, extract a separating word from the controller and verify it directly on the two starts.
2. Seek a constraint forced by the plus arithmetic that the two artificial splits violate. Replay the sign change on the genuine minus cycles. A sign-independent argument excluding those cycles fails. Compare attainable layers with the quantitative delay example before budgeting memory in $3^k$.
3. Reopen the operator question only with an explicit use of the arithmetic restriction. Give the recipe from individual inputs, quantify the joint error and bound the common list and cell memory in the quotient scale. A direct diagonal on a supplied sum is already understood.

The question worth carrying forward is which labelled predecessor requirements force different behavior from the affine controls. Neither mixing at every fixed precision nor an information cost for certified paths establishes Collatz convergence.
