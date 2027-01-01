# The intersection, the last backup and the renewal date

[Movement](campaign62_movement.md) · [Prediction log](campaign62_movement_predictions.md) · [Verifier](sixtytwo/movement_mark.py) · [Archive](../artifacts/campaign62/movement_mark.json) · [Tests](../test_composition62_movement.py)

## One marked contraction at every size

[Smaller observation](sixtytwo/movement_sparse.py) · [Independent inversions](../artifacts/campaign62/movement_sparse.json) · [Two degrees at every job](campaign61_movement_singular.md#two-numbers-per-job-globally)

Use the rank-three omission system with exactly two long lines and at most two nonsingleton nonloop classes in every contraction. Keep the anonymous ordinary job degrees $D$, recording inactive jobs separately. A job degree counts legal omission triples through that job. **All remaining ambiguity is separated at the intersection**, given just three numbers there.

* Record its weight $h$ and the number $d$ of pairs completing an omission there.
* Of the positive counts of completions with each partner record only the greatest, $g$.

If the lines are disjoint use a virtual intersection, putting $h=0$ and counting the pairs that would complete a new point on both lines. This is a legitimate simple rank-three incidence extension. Each old pair still determines a unique line, with the two old long lines now meeting in the new point. It is an extra incidence measurement. Realizability by a single insertion on the old interval board has not been established. For intersecting lines $d$ is already one of the recorded degrees and the mark identifies that entry. We do not assume that the job carrying the mark can be found from the histogram alone.

Write $n=|D|$, $C(s)=\binom{s}{2}$. Let $A,B$ be the two exclusive side masses. Each side has at most one heavy point (weight greater than one) by contracting an exclusive point on the other line. Denote the two heavy weights by $x,y$, zero when absent. In addition to $t$ outside lights there can be a single outside heavy of weight $z$, and then only if $h=x=y=0$, by the same contraction test and the intersection test. Each side contains a light, at least two if $h=0$.

At the marked contraction the classes are $A,B$, any $z$, and $t$ ones. The full row would recover every class size $j$ as $n-h$ minus its partner count, with multiplicity $j$. For the smaller observation retain
$$
 C(n-h)-d=C(A)+C(B)+C(z),\quad
 n-h-g=\min\{\text{positive class sizes}\}.
$$
If the minimum is one, $t$ is exactly the multiplicity of the **largest** ordinary degree. Outside lights have that degree, with every long-line light strictly below by its line defect. A heavy loses partners through its own weight. Otherwise $t=0$.

### Recovering the side masses

For $h>0$ the sum and pair sum determine $A,B$ immediately. For $h=0,t=0$, remove one minimum class from the contraction. At most two classes remain, allowing zero padding. The same calculation gives the unordered masses. If there are three, identify the outside mass by
$$
 C(z)(n-z)=\binom n3-\sum_{j=A,B,z}\binom j3-\tfrac13\sum D .
$$
For two candidate sizes $u<v$ the left function strictly increases between those arguments, using $n≥u+v+1$. The sum in this formula counts repeated sizes separately.

For $h=0,t>0$ the maximum degree equals $C(n-1)-C(z)$ in the outside-heavy model. This determines a proposed $z$ and hence both side masses. In the model without it the same degree equals $C(n-1)-C(x)-C(y)$, and the side masses $A',B'$ are determined assuming no $z$. The two models cannot both fit. In fact equality would imply $C(z)=C(x)+C(y)$ and the triples of sizes $(A,B,z)$ and $(A',B',0)$ have the same sum and sum of squares. Therefore
$$
 (z-A')(z-B')=AB,\qquad
 \sum_{j=A,B,z}\binom j3-\sum_{j=A',B',0}\binom j3=ABz/2.
$$
Compare missing triples on the two boards. Repeated jobs at a heavy point on an exclusive side lose pairs times the mass outside its line. Thus
$$
 ABz/2=(z-A')C(x)+(z-B')C(y).
$$
Both coefficients have the same strict sign. They must be positive. Taking $A'≥B'$ gives $ABz/2≥(z-A')C(z)$ and consequently $B'≤1$, impossible.

### Two heavy weights cannot trade places at unequal masses

It remains to identify $x,y$ when $z=0$. Remove $h$ copies of $d$ and the $t$ outside lights. Holding $A≥B$ fixed, the decrease in the number of triples upon merging lights into the two exclusive heavies is,
$$
 (B+t)C(x)+(A+t)C(y).
$$
The remaining lights on side $A$ have degree
$$
 L_A=C(n-1)-C(A+h-1)-C(y),
$$
and the heavy there, when present, has degree $L_A-(x-1)(B+t)$. Exchange the sides for $L_B$.

Two different explanations with equal loss must have $x_2>x_1$, $y_2<y_1$ after possible reversal. Then $L_A$ strictly increases, $L_B$ strictly decreases. The only way to preserve the maximum remaining degree is $L_{B,1}=L_{A,2}$, unique as a side in each explanation. Comparing multiplicities gives $r=B-y_1=A-x_2$. Equality of degrees requires
$$
 C(x_1)-C(y_2)=(A-B)\big(h-1+(A+B-1)/2\big).
$$
But conservation of the triple loss gives
$$
 C(x_1)-C(y_2)=C(x_2)-C(y_1)-\frac{A-B}{B+t}(C(y_1)-C(y_2))
 ≤ (A-B)\big((A+B-1)/2-r\big).
$$
For $A>B$ this contradicts $h+r>1$. At equal masses the two solutions exchange sides. This proves reconstruction up to permutation, including ties in the ordinary histogram.

The two programs compare the full row and the three-number inverse against actual enumeration of all legal triples on **1,160** guarded two-line models through twelve jobs. They include 46 models with an outside heavy. Retain the [earlier controls](campaign61_movement_singular.md) for uniform support and the one-heavy inverse, the [unguarded collision at ten](campaign60_movement_search.md) and the guarded degree-only census through 57 (895,042 models at 57). The stronger degree-only question remains open. This test narrows the point of possible failure to recovering a maximum, a weight and one degree at one incidence. In reverse, the price of an intersection measurement on a disjoint board should be tested against an actual paid cut before counting it as a physical receiver.

## The endpoint 128

On the [59 to 78 transfer](campaign61_movement_backwards.md), peak **96 stays sharp through 128 edits** on both rosters and under both service rules. The upper witness still uses six. Here is why the missing payment at the sole tight row survives even with the new intermediate charges.

Use the [LXI ledger](campaign61_movement_backwards.md#ledger-without-the-previous-pre-crossing-surcharges) and its names. Only terminal 170 and $(b,m,x)=(1,1,1)$ could give 128. All other rows are at least 130. The longer chain at that row is already 129. At equality the two mobile late slots are $l_1=78$ and $l_2$ one of 79 and 80. Displacing both terminal residents even temporarily would incur a second singleton and restoration. At the packed instant $X$ is at 78. The sole double at $l_2$ must be $O$, since installing $J$ late needs an extra write. The intermediate supplier credits for $B,H,54$ and 147 are all **early**. Of the further credits in LXI, last contacts and private replacements occur after packing, the displaced coverage is on the other branch and neither allowed filling of 208 supplies any of $45,147,78,211$. The actual early first-replacement list meets the eight tested owners only at 84 and 155. In particular it has no singleton 211.

Replay the [LVIII installation order](campaign58_movement.md#where-another-late-backup-is-compulsory) with those credits. Here $\tau(i)$ is the first time earliest service of $i$ moves to or beyond 78. No repeated **late** installation of any of the displayed chain edges has a credit before packing.

1. At entry to $l_2$ before $\tau(22)$, $O$ must introduce 166. Its 155 singleton must be early when it first replaces the early original, with no second installment before packing. The only prior late 166 is $A$ at that slot. Before $\tau(166)$ this $A$ itself must introduce 45. Its prior late supplier must be $D$ there. A second late backup at 54 would be unpaid. Any intervening early coverage would have to end with late coverage already in place before the new mask can introduce 45.
2. Before $\tau(45)$, $D$ must introduce 147. Once it does, releasing $D$ requires new cover for 147. The early 147 credit at packing can cover this payment. **It cannot also serve before the introduction**, since an early supplier still present would prevent it. Nor can that paid supplier be late. The only earlier late cover is therefore the unique $F$ at $l_2$.
3. Before $\tau(147)$, $F$ must introduce 78. A second late 74, singleton 78 or repeated late $B$ has no credit. Thus the compulsory earlier $B$ was also at $l_2$. Before $\tau(78)$ it introduces 211 since 84 has only the early singleton alternative, just as for 155.
4. The paid $G$ entered before $\tau(211)$ and cannot remain at either late slot when $B$ introduces 211 at $l_2$. But $B$ must leave to reach its paid early position at packing. The same physical name cannot move between dates in one edit. Another $G$ or singleton 211 must intervene. The late return $G$ is required **after** packing and cannot serve this purpose. This is a new payment.

The [supplier ledger](../artifacts/campaign62/movement_mark.json) lists originals, fresh masks and resulting inequalities on every shortened path. The proof does not exhibit a path at peak 95 or settle its existence.

## Buying another checkpoint

Retain the [sixteen sellers, 136 possible failure sets and prefix law](campaign61_movement_backwards.md#a-bit-about-the-initial-failure-set). Let $V(S,i,k)$ be the old least bill over legal continuations at interruption $i$ with checkpoint $k$. Choose $k$ before service with the stipulated advice about the original $S$. At known date $d$, if still live, disclose $T$ and either retain $k$ or pay $f$ for one newly issued checkpoint $j≥d$, before the interruption date is known. A checkpoint in the past cannot be newly installed. Compute
$$
 L(S,k)=\max_{i<d}V(S,i,k),\quad U(T,k)=\max_{i≥d}V(T,i,k),
$$
$$
 W(S,k)=\max\{L(S,k),\max_{T\sim S}\min(U(T,k),f+\min_{j≥d}U(T,j))\}.
$$
Choose one initial checkpoint, a pair with one disclosed bit, or minimize per $S$ before taking the worst $S$. The panel evaluates every $1≤d≤14$, fees 0,1,3,7 and the three change laws, each allowing no change.

| Date, fee | Law | No initial advice | One bit | Full initial set |
|---|---|---:|---:|---:|
| 6, 1 | one flip | 78 | 77 | 77 |
| 6, 1 | move or reset | 78 | 78 | 78 |
| 8, 0 | any | 62 | 62 | 62 |
| 11, 0 | any | 73 | 67 | 65 |

The original one-bit equality can fail **even with free renewal**. At date eleven full advance information beats using either of the best two initial checkpoints 4 and 5. Conversely a later free choice can make the original seller bit worthless at date eight. These are bills conditional on the specified one-time option. Moving an already used checkpoint retrospectively would solve a different problem.
