# Four copies of CZ · The product-60 cases

[Campaign XXVII](campaign27.md) · [Checks](twentyseven/square.py) · [Finite tables](../artifacts/campaign27/square.json) · [Seven by nine](campaign26_extraction.md)

**Claim.** Over $\mathbb Q$, four unassisted copies do not restrict exactly to $X_{6,10}$ or $X_{5,12}$. With the [prior exclusions](campaign26_extraction.md) and [construction](campaign24_square.md#four-copies), the maximum product lies in **[44,56]**. The next candidate is $(7,8)$, with two spare dimensions. These are deductions about four local maps. They give no bound here for degenerations or assisted maps.

## Scalar groups and an exceptional region

Use the [one extra dimension argument](campaign25_extraction.md#reducing-the-one-extra-dimension). Let $H_{xy}=(-1)^{x\cdot y}$ for four-bit addresses. The two lists of rank-one evaluations have spans containing the identities, of dimensions summing to at most 17. A side at its minimum dimension gives disjoint scalar groups. Choose coordinates taking value one on the identity. Between each row and column group the weighted Walsh sum is one. Discard zero evaluations and zero scalar weights. A side with one spare dimension either still provides the required number of scalar groups or replaces two groups by one region with at least five distinct projective evaluations in a three-dimensional space. The region contributes a fixed rank-two matrix $h$ against every opposite group. All remaining isolated scalar coordinates there are disjoint from that region.

For $(5,12)$ both dimensions are minimal and there are at least eight singleton columns. They include an affine plane since seven points would already give 21 distinct pair sums if there were no plane. Translating and inverting four Walsh characters forces each scalar row group to use a slot in the same four-slot coset. Five do not fit.

For $(6,10)$ let $s$ count singleton scalar columns. There are ten scalar column groups in sixteen slots or eight isolated groups in at most eleven slots. Thus $s\ge4$ or $s\ge5$, respectively. Again there is no plane. Even with an exceptional row region the same nonzero coset coefficient would require at least two slots for a nonzero multiple of $h$, in addition to the four scalar rows. Hence $s\le6$. After translating one singleton to zero, let $d$ be the binary span dimension of the singletons. It is three for $s=4$ and four otherwise.

Normalize the total row weights to one using the zero singleton. The row evaluations at the other singletons are prescribed common nonzero numbers, multiplied by $h$ in the exceptional row region. Use independent singletons as coordinates. Each row address has a sign pattern on these $d$ coordinates, occurring $2^{4-d}$ times. Translate rows to absorb a fixed pattern into the column signs as needed.

## Small scalar rows

Call a scalar row small if it has at most two addresses. The prescribed vector is an affine combination of its sign vectors. If this vector is a sign vertex, any small row uses only that vertex. Otherwise any small row must be a pair. The two weights are determined up to interchange by their sum one and the magnitude of their difference at any changed coordinate. Their difference is nonzero. Thus all small rows use the same two patterns. There are at most $2^{4-d}$ small rows in either case.

For a pair of different patterns translate the first to the positive vertex. Replace each sign by its negative-bit indicator, so the common target becomes $\lambda m$ for a nonzero cube vertex $m$ and $\lambda\notin\{0,1,1/2\}$. This affine change of coordinates uses the sum-one equation. If both endpoint patterns are used up, consider the planes of triples of the other vertices. A repeated pattern would reduce the triple to an affine combination of at most two other patterns and is impossible. The following finite calculation uses exact fractions.

| Dimension | Weight of $m$ | Possible parameters | Largest number of disjoint pattern triples at any one parameter |
|---|---:|---|---:|
| 3 | 1 | $-1,2$ | 1 |
| 3 | 2 | none | 0 |
| 3 | 3 | $1/3,2/3$ | 1 |
| 4 | 1 | $-1,2$ | 2 |
| 4 | 2 | $-1,2$ | 1 |
| 4 | 3 | $1/3,2/3$ | 1 |
| 4 | 4 | $1/3,2/3$ | 2 |

For each triple solve its sum and two independent coordinates at parameters zero and one. The remaining residuals are affine. Reject inconsistent equations and zero weights. The [archive](../artifacts/campaign27/square.json) records every surviving triple up to normalizing $m$ by permuting coordinates. In dimension three each nonempty entry has just **one** triple per parameter.

For a positive target pattern, a triple avoiding that pattern has coefficients $1,1,-1$ in some order. At each coordinate the subset of negative signs must have total coefficient zero. Every member occurs in such a subset, which must be a pair. Two distinct zero-sum pairs give the assertion. The third pattern is the XOR of the first two. At full span this holds on the actual addresses and the triple evaluates everywhere to one or $-3$, with four occurrences of $-3$.

## At least five singleton columns

Here $d=4$. With six scalar row groups, at most one is small. They must have sizes $1,3,3,3,3,3$. Normalize the singleton row to zero. The five triples are disjoint binary lines with zero removed. Each contributes a four-point set of bad columns where its value is $-3$. Two such sets meet in exactly one point, because their two underlying two-dimensional spaces are complementary. The union therefore has size at least $20-10=10$ by inclusion/exclusion. The enumeration over all line partitions and choices of negative member gives sizes 10, 12 and 13.

The singleton row implies that each scalar column group's weights sum to one. No singleton or pair can contain a bad column. A pair would have to average one and $-3$ with nonzero weights, or average two copies of $-3$, to give one. But at least eight addresses lie in such groups. Indeed, for eight isolated column groups at $s=5,6$ at least three or one pairs respectively fit by necessity in the eleven slots. For ten groups the bounds are stronger. This leaves at most eight addresses even counting unused slots and the exceptional region.

With an exceptional row region only four scalar rows remain, in at most eleven slots. One is small. If the common pattern is a nonvertex, a pair and three triples must use all eleven slots. This contradicts the dimension-four plane calculation. Otherwise a singleton and at least two triples are forced. We finish this case after the following observation.

### When all seven dimensions are used

In the exceptional row case write $V$ for the span of the coordinate functions of the row evaluations on the sixteen addresses. Its dimension is seven. The ten ordinary column groups give a surjective linear map $L$ from row weight vectors to their ten weighted Walsh sums, since the column weights have disjoint support and $H$ is invertible. Every vector in $V$ has constant image across groups. As the preimage of that line also has dimension seven, they coincide.

In particular for a paired column group at $y,z$ with weights $q_y,q_z$ the vector
$$
q_z H_{\cdot y}-q_y H_{\cdot z}
$$
belongs to $\ker L\subset V$. Its restriction to each isolated row group must be proportional to that group's weights. Equal magnitudes of $q_y,q_z$ are impossible when the isolated rows occupy more than eight slots. On each row group either the displayed vector vanishes identically or it is nowhere zero. In the latter case the two weighted characters cancel everywhere on that group, contradicting block sum one. Vanishing on more than eight addresses is impossible for distinct characters.

If the magnitudes differ, the sign of the display is fixed up to global reversal by the character with the larger coefficient. On a triple with weights $1,1,-1$ both characters must individually be proportional to these weights. Indeed, after multiplying the entries by the corresponding signs the difference is constant, and the four signed differences are distinct. For the case deferred above there are at least ten isolated slots and at least one column pair. For each of the two triples both column indices must take odd dot product on its two positive-weight addresses, since the third address is their XOR. The four constraints are independent, leaving just one column index. A pair is impossible.

## Exactly four singleton columns

The remaining columns are six pairs. Two singleton rows would force every column address into the same eight-slot half. Translate one singleton row to zero and observe that the negative subset at the second row in any pair must sum to zero. Neither one nonzero entry nor the entire pair can do so.

For an exceptional row region the isolated rows occupy at least ten slots. In the nonvertex case at most two are pairs and none is a singleton. In the vertex case a pair needs both slots of that vertex, or one singleton leaves only triples or larger groups. Some group has size at least three. The six column pairs each give a distinct dominant character by the preceding observation. All six must restrict to the same sign vector on that group up to individual global signs. Their pairwise differences have span dimension at least three, since an affine plane has only four points. Thus the group lies in a coset of size at most two, a contradiction.

For six ordinary scalar rows with a nonvertex pattern, exactly two pairs and four triples are necessary. Both copies of both endpoint patterns are used up. The dimension-three calculation allows at most two actual triples using the single surviving pattern triple. For a vertex pattern, the only possible sizes are a singleton and five triples. Translate the singleton row to zero. With the three independent column singletons at $1,2,4$, the other copy of the origin pattern is 8. Its triple must be $8,x,x+8$ with weights $1,b,-b$, $1\le x\le7$. It evaluates to one on the first eight columns and to $-1\pm2b$ elsewhere.

Another triple takes the value $-3$ on some first-half column by the three-coordinate XOR rule. Its partner must be outside this half, since the first-half values are one or $-3$. Both column weights are nonzero and sum to one. The special triple therefore has to evaluate to one on that partner too. This forces $b=\pm1$, making the special triple itself take only one and $-3$ everywhere, with four bad columns. These cannot occur in any column pair. This exhausts the cases.
