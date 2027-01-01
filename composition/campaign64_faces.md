# Two filled squares and two lost observations

[Single square](campaign63_directions.md) · [Prediction](campaign64_forecasts.md) · [Fibre generator](sixtyfour/faces.py) · [Cycle check](sixtyfour/faces.cpp) · [Census](../artifacts/campaign64/faces.json) · [Orientation experiment](sixtyfour/signs.py) · [Words](../artifacts/campaign64/signs.json)

## The charge follows the axes

Compare any simple cycle in the five-cube against the zero class modulo the two filled boundaries, over $\mathbb F_2$. Keep all descending pair information. For different axis pairs use their two pair coordinates to correct boundary values of each physical cubic **before** dropping those pair coordinates. Equivalently evaluate on the unique representative with both removed pairs zero. Charge one per corrected individual reading. The simultaneous choice is fixed before the cycle.

| Second axis pair, first fixed at 01 | Second square base, as vertex bit mask | Exact extra cubic price |
|---|---|---:|
| 02 | 0, 8, 24 | 18 |
| 23 | 0, 16 | 16 |
| 01 | 4, 8, 12, 24, 28 | 15 after quotienting a selected list |

The last row uses a different tariff, specified below. Translate, permute axes and move the base of either face within itself to get these normal forms. The first two cases include both touching and separated squares, contrary to a price determined just by whether they meet.

On any triple pay two for the full reading space. Reducing this to one, say keeping the reading at $a$ on $\{a,b,c\}$, allows the single extra cubic signature $W_{a;bc}$ toggling the other two readings. It is represented by the sum of two $bc$ faces separated by one step on $a$. Omitting a triple completely allows all three such signatures.

For two different pairs any winning list also wins on a single face when the other pair is restored. The [LXIII census at 19](campaign63_directions.md#the-exact-new-price-is-sixteen) gives exactly twelve ways to give up one dimension. All twelve are forced by taking the three sixteen-cost winners and restoring three of their four omissions. Thus the retained $a$ must be ordinary and $\{b,c\}$ must meet the special pair exactly once. Impose this for both pairs. At 02 the possible retained single readings are
\[
 3;04,\quad3;12,\quad4;03,\quad4;12 .
\]
At 23 they are $4;ij$ for $i\in\{0,1\},j\in\{2,3\}$. In neither case can a triple be omitted entirely. Test the $2^4$ allowed subsets of omissions, excluding two simultaneous single choices on one triple. At 02 save two by taking the first two or the last two. At 23 save all four. This proves the first two prices once the following fibre check is made.

For parallel squares, use the common pair to correct against the first square and then remove it. Select a list of individual cubics and return its vector **modulo the response to the sum of the two faces**. Only the independent output coordinates are charged. This last operation drops at most one dimension. One could implement it by retaining a pivot internally and adding it to each other affected coordinate, then discarding the pivot. These individual pivot values have no independent meaning on the quotient. A winning output of price $d$ gives a single-face panel of at most $d+1$ individual readings. Indeed lift the selected list, adding one raw cubic separating the two squares if the list did not already do so. If the list separated them, removing the quotient already detects the second face. The sum of the parallel boundaries is disconnected and cannot be a simple cycle. Hence $d\ge15$. Take the old sixteen with distinguished ordinary axis 2. All groups involving both special axes are fully bought, so the separating response is nonzero. The quotient costs fifteen. The five bases in the table cover all relative positions preserving axis 2.

## Small independent fibre check

For each subset of free signatures form their xor and add any of the four sums of filled boundaries. This is a closed seed with exactly the permitted raw signature. The difference between any two cycles with the same full signature is affine on each direction's four other bits. Indeed the indicator is orthogonal to constants by closure, to singletons by pairs, and to quadratics by cubics. The orthogonal complement has dimension $16-11=5$ and contains all affine functions by degree. Encode a direction by a 32-bit mask on both endpoints. Try all 32 affine corrections on each of the first four directions, rejecting degree above two immediately. The fifth mask is forced by vertex parity. Its correction is affine as a sum of the others, so only independence from bit four remains. Require one nonempty connected component. Subtract the literal filled boundaries when appropriate, including their sum for the two faces sharing an edge. A remaining cycle is an obstruction. The archive gives the seed indices, multiplicities and first actual masks. The invariant of a cycle is evaluated against the installed faces, without translating a witness separately.

## Can one extra pair measurement do the job?

On the full pair bank the eight cubics remain necessary even under arbitrary changes of reference **per reading**. On a closed walk all linear or constant corrections vanish on the pair-zero fibre. No combination of pairs sees that fibre. On the smaller bank (even total and even row parities) the unshifted singleton/pair cycle of LXIII works for every four-cycle on the axes. Three such four-cycles on the same four axes sum to zero. A single binary combination cannot take value one on all three, even with every unshifted higher reading.

A second reference does help reconstruct the missing pairs. Use the original eight cubics on axes 0–3, then repeat at displacement $e_0+e_1$. For closed walks the difference is $d_jP_{ik}+d_kP_{ij}$ at reading $i;jk$. On these four axes each row outside the diagonal must be proportional to the corresponding restriction of $d$ if all differences vanish.
 Symmetry leaves only edge 01. The four edges to axis 4 are forced by row parity and have even total, so total parity kills 01. Thus five independent repeated readings suffice by elimination on the five missing pair coordinates and are necessary for **linear reconstruction**. This gives a 13-reading implementation for detection on the smaller bank. We have not proved minimality of 13 for a direct yes/no decision. No reference shift reintroduces an individual pair that fails descent on the filled quotient.

## Missing before and after the product

Use the [transported octonion coefficient](campaign63_frame.md), recording the upper triangle of the ordered comparison matrix in lexicographic row order after **one unknown input matrix is lost**. Lose one scalar there as well. Recover both the reflected orientation and the missing **input** position. Do not require the place of an anonymous output deletion. Allow a stricter control with one unknown sign per surviving skew matrix. The coefficient is cubic-linear, so independent signs act by edge switching. A triangle product cancels them, retaining orientation precisely on three different colours.

| Input signs | Missing scalar position given | Missing scalar position hidden |
|---|---|---|
| Known | 5, `XYXZX` | 6, `XYXYZY` |
| Independent | 6, `XYXZYZ` | 8, `XYXYZXZY` |

These are minima for that output order. Start at five by the single-loss lower bound. Under switching, every surviving word needs all colours since the nonzero graph on two colours is bipartite, allowing a sign reversal on one part. Thus every colour must occur twice. Reject adjacent duplicates, normalize the first two letters and enumerate every remaining word through the first success. Any colour permutation changes only a common sign. For each orientation, each input loss and each sign assignment up to global reversal, group all scalar deletions by their surviving records. Any two different tasks in a group certify failure. Free access to the full input matrices, or declaring the lost scalar position, changes this comparison.

## Removing both gain labels on the tied Jones chart

Keep the same fixed sum and the two commanded values $P,Q$ of valuation ten in the [three integral orders](campaign63_frame.md#a-gain-after-the-first-command). The data are $\alpha,\beta,\sigma\alpha\beta$ modulo $2^e$. The mixed sign gives order exactly from 22, regardless of odd gains. A labelled late coefficient equal to the commanded product $PQ$ is symmetric and cannot name the assignment. With no gains the assignment threshold is $1+v_2(P-Q)$. With two independent hidden signs it is $1+\max(v_2(P-Q),v_2(P+Q))$, allowing infinity.

With two independent arbitrary odd gains an assignment swap can be absorbed at every precision by multiplying the gains by $P/Q,Q/P$ in order. Even the product of those gains is unchanged. Measuring one **labelled** gain to sufficient precision restores the unit-gain threshold. If only one common odd gain acts on both commands, write $P=2^{10}u,Q=2^{10}v$. For $e>10$ the ratio of the two gains between explanations must equal both $u/v$ and $v/u$ modulo $2^{e-10}$. This is necessary and sufficient, giving threshold
\[
 1+v_2(P-Q)+v_2(P+Q)-10 .
\]
This distinction survives an observation of the true product. The common gain itself can be learned from the observed sum once $e-v_2(P+Q)$ bits suffice, explaining the extra delay. Identifying which command came first is separate and still requires the order bit or enough precision. These are commanded weights, not a reconstruction of extra data from the Jones equations.
