# Campaign LIV · Residues, derivatives and a change of position

[The two supplied pages and their limits](campaign54_digits.md#assessment-of-the-two-supplied-pages) · [Editable masks](campaign54_masks.md) · [Sender switch](campaign54_sender.md) · [Tests](../test_composition54_editable.py)

## An integral inverse can still leave holes in the finite chart

[Integral forms and exact fibres](../artifacts/campaign54/jetlattice.json) · [Derivation checks](fiftyfour/jetlattice.py)

Take $x=b^k\ge2$ and the three blocks $A,B,C$ of $W=Ax^2+Bx+C$ in $[x,x^3)$. Thus $0\le A,B,C<x$ and $(A,B)\ne(0,0)$. For $F(T)=AT^2+BT+C$ the rows at $0,1,-1$ have Smith factors $1,1,2$. Replacing the last by $F^{[1]}(1)=2A+B$ restores an integral inverse.

Reduce the three coordinates modulo $x,x-1,x+1$, respectively. Call the two resulting charts sign and jet. Both reveal $C$. Subtract its known contribution from rows where needed. Per fixed $C$, the sign chart has $x^2-1$ singleton fibres for even $x$, or $(x^2-1)/2$ doubles for odd $x$. This follows from the period of the three residues. The **jet chart** has exactly
$$
d=\max(0,3x-7)
$$
doubles, $x^2-1-2d$ singletons and $d$ holes, for **either** parity. In particular at $x=8$ there are seventeen doubles and 29 singletons per last block. The one-bit selector $\lfloor A/2\rfloor\bmod2$ splits every double.

Indeed the displacement $(a,c)$ of two leading-block pairs in a jet fibre satisfies $a+c=p(x-1)$ and $2a+c=q(x+1)$. Both integer multipliers lie between −2 and 2. Interchanging the endpoints if necessary, take $a>0$, since $a=0$ forces $c=0$. The bounds $|a|,|c|\le x-1$ in
$$
(a,c)=(q(x+1)-p(x-1),\ 2p(x-1)-q(x+1))
$$
leave $(2,x-3)$ for $x\ge3$ and the double step $(4,4)$ at five. The latter requires the excluded origin. There are $3(x-2)$ starting cells for the first step before dropping the origin. No triple survives. The signed difference on this displacement is $5-x\equiv6\bmod{x+1}$. Thus the two charts **together** recover the word except at $x=5$, where all eight jet doubles per last block persist.

For odd $x=2h+1$ the original two lifts differ in the first two blocks by $(h,h)$ or $(h+1,-h-1)$. One of these changes has both entries even. Thus a single parity of the block values cannot be a universal sign-chart selector. A nonlinear bit testing which half of the interval contains the word does suffice. One bit is necessary in both noninjective charts if every word is to be recovered. The checks include all $x$ through 66 and selected larger sizes through 512.

### What survives refinement?

For any odd multiplier of width, each old modulus divides its new counterpart, and the complete sign-period projection has constant fibre size equal to the period ratio. This fails as a description of a general legal population. On the pilot the 20 messages occupy all six width-one period classes with multiplicities 1, 3 and 6 on two classes each. The 84-fold unrestricted refinement to width three separates all twenty. At width two the legal words already have distinct triples.

The derivative row also changes the refinement question. At fine radix $y=x^3$ take the jet-equal words $y^2$ and $3y^2+(y-3)y$. Their difference $3y(y-1)$ changes the old sign coordinate by $6\bmod(x+1)$. Thus except at two and five a fine jet address cannot in general be projected to the original coarse sign address. At two and five all jet displacements vanish in that coarse period. This test concerns projecting the chart on a physical word. An identity of formal evaluations under substitution alone would not prove it.

## An integer lattice for longer jets

Take degree below $n=1+r+s$. Retain $F(0)$ and the first $r$ and $s$ Taylor coefficients, including order zero, at $1$ and $-1$. The last $s$ Smith factors, allowing units, are the Smith factors of multiplication by
$$
(Z-2)^r\quad\text{on }\mathbb Z[Z]/(Z^s).
$$
All preceding factors are one. First interpolate the constant and jets at one by an integer polynomial of degree at most $r$. One may correct its value at zero by a multiple of $(T-1)^r$, a unit there. The kernel consists of $T(T-1)^rG(T)$. In the second chart $Z=T+1$, multiplication by $T$ is unimodular and the change of coefficients of $G$ is Pascal translation. This proves the reduction by integral operations on both sides.

The index is $2^{rs}$. The rank loss at two is $\min(r,s)$ by truncated multiplication by $Z^r$. All odd characteristics preserve rank. If $r\ge s$, replacing the second block by the next $s$ consecutive Taylor rows at one gives a unimodular matrix. Fewer replacements cannot restore rank at two. For $s=1$ the last factor is $2^r$, whereas for $r=s=2$ the two nonunits are $4,4$. The archive checks both Smith matrices on every size through 24 up to exchanging signs. This prices raw linear information on unrestricted coefficients. The [binary mask experiment](campaign54_masks.md) prices different observations on the legal cube.

## A single future splice can require the entire past

[Marked updates and optimal rereads](../artifacts/campaign54/splices.json) · [Search and shortest failures](fiftyfour/splices.py)

Positions count from the low end. Keep the length, including leading zeroes, and let $D_j$ remove digit $x_j$ in base $b$. With $S=W\bmod b^j$, insertion of $z$ at cut $j$ and deletion give
$$
I_{j,z}=bW+zb^j+(1-b)S,\qquad
bD_j=W-x_j b^j+(b-1)S.
$$
Appending a known $L$-digit word of value $v$ only needs $b^L W+v$. For a residue one must track $L$ or phase. Appending a padded value 0 of length one or two to a prefix 1 already gives different residues 2 and 4 modulo nine. At an odd binary modulus the two splice formulas use the residue and a suffix residue, plus the old bit for deletion. One can instead use the high part. At a last-block modulus division by $b$ needs extra precision.

**Theorem.** For $m\ge b$ coprime to $b$, the empty reading and all single deletion responses modulo $m$ distinguish all words of any fixed length. Indeed $W-bD_0$ gives the low digit. Then
$$D_j-D_{j+1}=b^j(x_{j+1}-x_j)$$
gives every next digit modulo $m$ and hence exactly. For insertions with the same digit $z$ at every cut, neighboring readings differ by $(b-1)b^j(z-x_j)$ in the order $I_{j+1,z}-I_{j,z}$. Recovery follows when $m/\gcd(m,b-1)\ge b$. Thus for binary odd $m>1$ any two distinct words agreeing now have a shortest separator of length **one** under either alphabet, even on a restricted population. The address itself may be revealed late. With only last-block observations $m=b^k$ and at most $d$ deletions, the exact unrestricted quotient keeps just the low $\min(n,k+d)$ digits. Successive removal at position zero exposes them all and no higher digit can enter. Insertion alone never needs a higher digit. A query returning the current sum of the bits has the same late-address obstruction since deleting position $j$ subtracts the actual bit.

For a concrete shortest interior failure modulo nine, take width four, `0000` and `1001`. They agree even on the removed bit at position one. Deletion yields 0 and 5, insertion of zero yields residues 0 and 8. Shorter widths have distinct residues. The archive checks every base-two block rule of widths 1, 2, 3, 4, 5 and 9 on the full eleven-slot population, both orientations of every legal two-origin schedule at modulus nine, and the first interior examples for each rule where possible. Retaining full leading zeroes matters.

### A marked cut versus a late address

For a fixed disclosed cut charge the extra tag after the residue, and after the deleted bit if it is supplied. The maximum number of distinct answers in any such fibre is the exact number of tag values. Rank the answers separately inside each fibre. If instead the address arrives **after storage**, the theorem requires an injective label within each residue fibre. Modulo nine over all eleven-bit words this is 228 tags, or eight bits. For the pilot the maximum is four tags, two bits. All 224 schedule and reversal trials have twenty distinct full future classes. The largest pilot-family fibre ranges from three to six.

A separate option is to reread original positions after learning the address. Permit an adaptive deterministic tree depending on the residue and any supplied bit. Within each disclosed fibre minimize worst depth, then total at that cap. At each mixed node try every bit splitting the remaining words. At a fixed depth cap the price is its population plus the two child totals, with failure if the cap runs out. The following maxima are over the named positions, each solved separately.

| Marked operation | All 2,048 words, tags / reads | Twenty pilot words, tags / reads |
| --- | ---: | ---: |
| Insert | 9 / 5 | 4 / 2 |
| Delete, old bit hidden | 9 / 6 | 4 / 2 |
| Delete, old bit revealed | 9 / 5 | 2 / 1 |

Over the full cube, if the cut splits into lengths $p,q$, rereading the shorter side is optimal for insertion and for deletion with known removed bit. With unknown bit add one read to the smaller side of the remaining word. For example middle deletion needs worst depth six but only 12,064 reads summed over 2,048 inputs under the fibre caps, strictly below six each. These are exact checks for $n=11,m=9$. There is an infinite sharp family for the shorter-side rule. For $m=2^k\pm1>1$ take both side lengths equal to a multiple of $k$. Pair opposite-side positions with equal exponent modulo $k$, omitting the known middle bit if present. Within each pair, the two weights agree up to sign. Choose baseline bits opposite for equal weights and equal for opposite weights. Toggling both preserves the old residue and changes the new one because only the high position moves. Disjoint toggles force at least one read in every pair on the baseline, even adaptively.

### Pascal transport and sender prices

For a positional polynomial $P$, shifting by $q$ acts at either sign $a$ by the triangular matrix
$$
(T^q P)^{[i]}(a)=\sum_{j=0}^{\min(q,i)}
 \binom qj a^{q-j} P^{[i-j]}(a).
$$
Pascal's recurrence gives the columns, and the inverse is the truncated Taylor series of $T^{-q}$ at this unit. Apply it separately to the high part, then add the low part. This gives every coefficient after insertion of either bit and deletion at every address. [Direct replay](fiftyfour/wordjets.py) checks 1,400 such operations on the pilot at the two signs. On the integers an equivalent formula uses the coefficient of $X^j$ in $(1+X)^i$, whose forward difference is $\binom{i}{j-1}$. This connects forward differences to the charged positional measurements without dividing by factorials.

[Actual probe menus and books](../artifacts/campaign54/wordjets.json)

Allow any binary character of the six source bits. It costs one probe. Complementing its support flips its label since the input weight is three. Enumerate all 374 subspaces in dimension five. Alternatively take coefficients of $F(1+X)$ for the eleven **positions**, at integer value or reduced modulo two or three. Enumerate every subset of the eleven orders. These choices differ from the [binomial probes on $W$](campaign54_sender.md#three-probes-for-all-rates-even-allowing-every-order). Test confusable pairs first. To attain an optimal price, additionally separate each prescribed short class and check the remaining graph on measurement fibres is bipartite.

| Minimum counts on `01122303324` | Characters | Integer | Mod two | Mod three |
| --- | ---: | ---: | ---: | ---: |
| Every confusable pair | 2 | 2 | 3 | 2 |
| Central optimum | 3 | 2 | 4 | 3 |
| Both shifts, separate books | 3 | 2 | 4 | 3 |
| All three regimes | 4 | 2 | 5 | 3 |

Masks 3 and 17 suffice to distinguish pairs on the pilot. At the opposite extreme its common menu uses 1, 4, 8 and 18. Across all 112 schedules, 98 need two characters for pairs, fourteen need three. For every one of the ten schedules that can attain a shifted optimum the same three characters suffice for either sign on that schedule. All six schedules that attain all three regimes require four. With integer readings the schedule `01122343320` can do everything with just order two. It takes twenty distinct values there, requiring five fixed bits to name by rank. Counting measurements and counting retained bits therefore lead to different recommendations.
