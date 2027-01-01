# LXI · Branching changes the sign jet and the mark price differently

[Shared action prices](campaign61_conflicts.md) · [Labeled collapse](sixtyone/conflicts_flags.py) · [Exact trees and paths](../artifacts/campaign61/conflicts_flags.json) · [LX relative orientation](campaign60_flags.md)

On a rooted forest with the parent ordered before each child there is a direct analogue of the occurrence fibre on disjoint chains. It gives the same primitive signed coefficient at **every** legal flag after a common normalization. Its first integer jet can precede the cheapest possible ordering marks by an arbitrarily large number of degrees. For some forks no reassignment of the labelled input words among outputs can make the two dates agree.

## One map on the original labels

Use $n$ distinct labels numbered by depth-first preorder, keeping each subtree contiguous. Each legal output is a linear extension. Give every permutation of the labels its original weight $q^{\mathrm{inv}}$. In the subword on a subtree, promote the root to the first place by a stable shift. Process roots before their descendants. At each promotion, keep the slots allocated to that subtree unchanged. All earlier ancestor inequalities survive. A legal permutation is fixed.

Let $s_x$ be the size of the subtree at $x$. For each legal output $w$ the entire labelled fibre has polynomial
$$
q^{\mathrm{inv}(w)}H(q),\qquad H(q)=\prod_x [s_x]_q,
\qquad [s]_q=1+q+\cdots+q^{s-1}.
$$
Indeed, undo the promotions in reverse order. At vertex $x$ put the root into any one of the $s_x$ positions of its own subword. Every choice is legal in the inverse construction, and the original ranks are recovered from the forward process. Moving past $j$ other letters adds exactly $j$ inversions internal to the subword since the root has its smallest label. Every external label is smaller than all these labels or larger than all of them. The inversion count across this interval is fixed by its positions. Thus all choices are independent, with additive exponents. For a disjoint union of colour chains the map is exactly occurrence sorting. Reversing the precedence by reversing words gives the dual case with a common reference sign adjustment. The contiguous labeling matters.

Write $E=\#\{x:2\mid s_x\}$ and expand at $q=-1+v$. The first coefficient in each fibre occurs at $E$ and equals
$$
(-1)^{\mathrm{inv}(w)} \prod_{2\mid s_x} (s_x/2).
$$
The integer coefficient is a divided derivative. After dividing out the common positive integer this gives the primitive sign on every top flag. Since all fibres together sum to $[n]_q!$, the scalar polynomial counting each legal extension once has first order
$$
J=\lfloor n/2\rfloor-E.
$$
This derivation uses the actual map of labelled inputs. The formula for total inversion weight is the rooted-forest hook formula.

## What the boundary costs

Keep [the same permission](campaign60_flags.md#the-marked-boundary). One paid operation marks every incident cover for the relative boundary. The necessary and sufficient charge $M$ is the minimum vertex cover of the forest. Equivalently it is the maximum matching. This equality follows by taking a leaf edge and deleting both endpoints. A minimum cover may use the neighbour instead of the leaf and then needs only a cover of the remainder. A maximum matching can include that edge by exchanging at its neighbour. Isolated vertices affect neither count.

**Every such forest satisfies**
$$
E\le M,\qquad J+M=\lfloor n/2\rfloor+(M-E).
$$
Each even subtree must have an odd number of odd child subtrees. Match its root to one of them. These edges have distinct parents and distinct children, and the two roles cannot overlap by parity. This exhibits a matching of size $E$. Hence equality with the jet is equivalent to maximal *size* of this explicit matching, which can be tested by looking for an alternating augmenting path. The path criterion follows by taking the symmetric difference with any larger matching. With $e$ lost marks and repetitions the physical price is $(e+1)M$, by placing $e+1$ at the vertices of a cover and testing the disjoint edges of a maximum matching.

The largest gap $M-E$ is $\lfloor n/2\rfloor$ at odd $n$ and $n/2-1$ at even $n$. An even total made of odd trees cannot have a perfect matching, while an even tree has an even root. For $n=2r+1$ take a full binary comb. Every internal vertex has a leaf child and one other child. All subtrees are odd, and matching each internal vertex to its leaf gives $M=r$. Adjoin an isolated vertex for $2r+2$, retaining $E=0$ and $M=r$.

For a **single even tree** of size $2r+2$ with $r\ge1$ the largest gap is $r-1$. Indeed, a perfect matching forces every even subtree root to be paired downwards and every odd one upwards by counting the matched endpoints inside the subtree. Thus $E=M$ in that case. Otherwise $M\le r$ and $E\ge1$. Adjoin a unary root above the odd comb. Then $E=1$, and the old matching has size $r$. A perfect matching is impossible because the final sibling leaves have only their common parent. This proves sharpness.

There is a stronger obstruction for the odd combs with $r\ge1$. Suppose one redistributed the same weighted permutations, without changing their total, so that every legal flag first had an equal-magnitude signed coefficient at the mark degree $M=r$. The coefficient sum in that degree would be zero since $J=r>0$ gives equally many orders of each sign. But the total $[2r+1]_q!$ has nonzero divided coefficient $r!$ there. Thus even a new collapse with *unequal higher coefficients* could not reconcile these costs. For a common polynomial factor times $q^{\mathrm{inv}(w)}$ the simpler division argument already forces $H(q)$ exactly.

## Which marking or observation failed?

* Removing one source permutation from a fibre with $E>0$ introduces a unit constant term there. This is detectable before the predicted order. Losing one collapsed output flag instead leaves all surviving fibres unchanged. When some other flag survives, its normalized coefficient determines the erased one by extending along incomparable swaps, which connect all legal orders. A unique flag with its sign erased needs an external orientation convention.
* At a single fork $0<1,0<2$ the two outputs are $012,021$ with fibres $[3]_q$ and $q[3]_q$. The jet survives at degree zero. Yet one mark, at the central operation, is compulsory. At the [repeated Jones observation](campaign60_flags.md#two-returns) take $t,t,s,h,w$ and add $t_1<s$ to $t_1<t_2$. This measured intervention changes $E$ from one to zero, leaves $M=1$, and changes $J$ from one to two. Legal orders fall from 60 to 40. Keeping only the original colour erasure would still separate two permutations per word, including outputs violating the new order. The new collapse has three permutations per legal flag.
* For the [direct-use comparison](campaign60_flags.md#two-returns), the old covers $30,40,01,12$ in the arrow notation have two extensions and the replacement $30,01,12$ one. Their dual rooted trees have $(M,E,J)=(2,1,1)$ and $(2,2,0)$. The shortcut $02$ supplies no new merger. Here the actual change of proof dependencies preserves the price but moves the first sign reading. This assertion concerns the induced comparison of direct uses.
* The diamond $0<1,2<3$ with incomparable middle labels has extension polynomial $1+q$, hence $J=1$, while its minimum cover costs two. Its principal upper filters have sizes $4,2,2,1$. Substituting these into the tree rule gives three even sizes, more than $\lfloor4/2\rfloor$. The reverse shifts would no longer have disjoint or nested support. No general-poset hook rule was assumed.

The checker computes the parity matching and exact cover prices on all rooted plane tree shapes up to seven labels. It enumerates every labelled permutation for all shapes through five, the seven-label comb and the physical controls. The forecast of a single corrected equality at branching fails even on three labels. The matching test specifies the forests where it survives.


## Return to the signed release histories

On the [shuffled 3,11 square predictor](campaign61_conflicts_paths.md) use the six real labels $1,3,4,7,8,9$ in that order. Compare $1<3,4$ with $3,4<1$ and weight the legal permutations by their inversions in those labels. Both have 240 orders, minimum cover one and total leading term $6v^3$ at $q=-1+v$. In the forward fork only four distinct reversal patterns occur. Every pattern first registers at order two. Reversing the fork allows eight patterns and some first register at order one. For example reversal only after step two has 12 paths with first term $v^2$ in the first experiment and 26 with first term $v$ in the second. Thus the total order and the physical mark can both agree while even the prices of observed sign distinctions differ. The diamond on labels $1,3,4,7$ allows only two patterns among 60 orders.

More generally, let $L(q)$ count legal words by inversion degree, with the original labels retained. If the sole requirement is a collapse fixing every legal word and attaching one common factor to each legal monomial, such a collapse exists precisely when $[n]_q!/L(q)$ is a polynomial with nonnegative integer coefficients and constant term at least one. Necessity follows by summing, after dividing the fibres by their prescribed monomials. A negative power is impossible when the identity is legal. If it is illegal the nonnegative-power requirement must be explicit. For sufficiency allocate each legal word to itself, then assign the remaining words in each degree arbitrarily according to the required counts. This argument enforces no incidence, local moves or calendar restrictions. The forest construction does.
