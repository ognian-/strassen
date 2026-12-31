# The best arc after six paid swaps

[Joint pivots](campaign60_planar.md) · [Earlier cap-thirteen openings](campaign60_movement_search.md#how-long-can-one-bit-travel) · [The signed lattice](campaign57_erased.md#two-quotients-of-an-index-two-observation) · [Physical replay](sixty/planar_move.py) · [All 28 routes](../artifacts/campaign60/planar_move.json)

**The same six advice letters can attain either of two different optimal angular separations.** The choice of which losses share each letter matters. One arrangement stops at $\arctan(1/2)$. A different assignment achieves exactly $30^\circ$, optimal under *any* common invertible real calibration of the two channels. Both arrangements support the least possible number of integral decoders, with at most two late choices for any letter.

## The physical change of question

On each of the fourteen terminal orders let one of the fourteen free readings suffer an arbitrary additive integer error. The other old answers and the subsequent readings are intact. The sender knows the damaged **address**, even if the change is zero. This differs from the earlier problem of following an individually shortest suffix when told the damage. Here select the two distinguished two-step openings from that earlier study. Execute one, retrace to the terminal, then execute the other. Charge six moves, including both return swaps. Keep cap thirteen and the earlier signed row normalizations. Reverse the order of the excursions as a control.

Take the original determinant-two square $B$ of order 30. A supplementary reading $w$ has coordinates $z=2wB^{-1}$. On the fourteen free slots these entries are either all odd or all even. In fact the image of the whole signed lattice on any $k$ of those slots is
\[
 L_k=2\mathbb Z^k+\mathbb Z\mathbf1.
\]
It contains the doubled units by taking the old rows. Any odd projection supplies the missing class. When cancelling coefficients on the other positions, there is no further obstruction for $k\ge1$. A projected zero forces the whole vector even, so the remaining old rows suffice.

The two first swaps and both retraces have zero projection on these free slots in all 28 replays. The second swaps have the following pairs of coefficients up to a common sign at each slot, in the **named** order of the two openings. The classes are the same on every terminal.

| Class | Pair | Free slot names |
|---|---|---|
| A | $(1,1)$ | 0, 4, 14, 18, 24, 26 |
| B | $(1,-3)$ | 3 |
| C | $(1,-1)$ | 8, 16, 23 |
| D | $(3,-1)$ | 11, 12, 13 |
| E | $(3,1)$ | 21 |

For the received old vector $y$ and intact extra reading $b_w$, the residual $z y-2b_w$ equals the unknown error times the corresponding entry of $z$. Its line therefore reveals the class. If the error vanishes every individually valid branch gives the correct answer.

Two different slots in a single class give a genuine ambiguity. Choose the difference of the underlying populations to be $2B^{-1}(e_i\pm e_j)$ with the sign giving zero supplementary readings. It is integral. The old answers differ in just two entries, hence admit a common observation after one substitution on either side. An external message must distinguish all six A addresses, even if a nonlinear decoder is permitted.

## Which linear branches can be shared?

A common linear decoder for several possible error slots has to annihilate all those slots and act as the population inverse on clean data. For two erased free slots, a supplement pair of projected area $a$ generates a subgroup of index $|a|/2$ in $L_2$, with zero area meaning infinite index. Each single projection is primitive, so for positive index that number is also the least scalar multiplying the target that permits an integer linear decoder. The four zero projections cannot improve it. Three lost slots can never be covered by one branch since two nonzero rows do not span three directions. These statements also hold for a finite collection of branches selected after seeing the values, in the sense of the [finite-cover argument](campaign60_planar.md#the-price-of-one-common-linear-map).

The 91 pairs have the following indices.

| Index | Infinite | 1 | 2 | 3 | 4 | 5 |
|---|---:|---:|---:|---:|---:|---:|
| Pairs | 21 | 36 | 27 | 3 | 3 | 1 |

A shared **integral** decoder works on exactly the four class pairs AC, AE, BC and CD. Every such pair touches C or E, which have only four slots between them. Thus fourteen slots require at least ten different linear maps. At unrestricted denominator the floor is seven. A single address per branch is always feasible integrally since every column has gcd one.

These bounds can all be met with six external letters. Read each block as a letter, joining neighboring entries into pairs starting at the left. A map of denominator two suffices on every pair. Under the integral rule split a nonunit pair into its two individual maps. Each letter contains distinct classes, so the observed projective direction selects an exact decoder after that letter.

| Assignment | First letter | Second | Third | Fourth | Fifth | Sixth |
|---|---|---|---|---|---|---|
| First | 0 21 3 8 | 4 16 | 14 23 | 18 11 | 24 12 | 26 13 |
| Second | 0 21 8 11 | 4 16 | 14 23 | 18 3 | 24 12 | 26 13 |

Hence before seeing the readings one can select a single integral decoder with ten messages, or a denominator-two decoder with seven. Allow selection among two integral decoders on each message **after** observing the readings and the message alphabet drops to six. Two choices on the largest branch are necessary by the ten-map lower bound. The maps themselves may depend on the public terminal.

## Why thirty degrees is exact

Give the late selector only a direction modulo sign, measured after applying one common invertible real matrix to the pair of informative residuals. The linear decoders still act on the original exact readings. Let $\theta$ be the smallest projective angular separation **within a letter**, and $q=\cot\theta$. The nearest-line rule can identify every active class with angular perturbations strictly below $\theta/2$. This threshold is sharp by the ambiguous bisector. Even when two classes share a decoder in a particular arrangement, the angular task here still requires naming the class.

Suppose six messages are used and each allows at most two late integral decoders. Each message contains an A. No class can repeat within a message. **Either C meets D or C meets B** in some message. Indeed otherwise the three C slots and the three D slots occupy disjoint triples of messages. B must then join a message with A and D. None of those three classes can share an integral decoder with either other class. A further E in that message could pair only with A, still leaving at least three branches.

To allow any common change of frame, use the projective coordinate $u=2(m+1)/(m-1)$ for slope $m$ in the table. The images of A through E are $\infty,1,0,-1,-4$. Rotate the final directions to put A at infinity and if necessary reflect the result. The remaining transformation on $u$ is $u\mapsto t+su$ for $s>0$. This exhausts the allowed transformations, since any projective transformation fixing infinity is affine.

* E shares a message with A, giving $|t-4s|\le q$ and $4s\le q+t$.
* If C meets D, the cotangent formula for two slopes gives $|1+t^2-st|\le qs$. Thus $4(1+t^2)\le(q+t)^2$ and $q\ge2\sqrt{1+t^2}-t\ge\sqrt3$.
* If C meets B, the corresponding condition gives $1+t^2\le s(q-t)$. Thus $4(1+t^2)\le q^2-t^2$ and $q\ge2$.

The first assignment contains C with B and attains $q=2$ without changing the original gain. The second contains C with D. At a positive gain $r$ on the second coordinate, for $1\le r\le2$ its worst cotangent is
\[
 q(r)=\frac{3+r^2}{2r},
\]
attained by A with E and by C with D. To check the others use the absolute dot product divided by absolute determinant. AC gives $|1-r^2|/(2r)$, AD and CE give $|3-r^2|/(4r)$, DE gives $|9-r^2|/(6r)$ and AB gives $|1-3r^2|/(4r)$. These exhaust the comparisons. The optimum $r=\sqrt3$ gives $q=\sqrt3$. Hence $\sin\theta=1/2$ and the half-gap is exactly $15^\circ$. The angle comes from the actual projected signed readings and the cover constraint. No circular spacing was prescribed.

## Rational calibration has a fourth-order loss

The Niven connection has a precision caveat. The optimal sine is rational but no rational change of frame realizes the angle, since every finite absolute cotangent from rational vectors is rational. Bound the height by $Q$, meaning that after clearing a common scale the integer frame has entries of magnitude at most $Q$. Among all frames and six-message assignments under the two-branch cap, the best excess above $\sqrt3$ in worst cotangent is
\[
                  \Theta(Q^{-4}).
\]

For the lower bound write the worst cotangent $a/b$ in lowest terms. Its denominator divides an area, bounded by $20Q^2$ from the original areas at most ten and the matrix determinant at most $2Q^2$. If $q\le2$, then
\[
 q-\sqrt3=\frac{a^2-3b^2}{b^2(q+\sqrt3)}\ge\frac{1}{400Q^4(2+\sqrt3)} .
\]
Larger $q$ already pays a fixed excess. For attainment use diagonal gains $r=a/b$ starting with $(2,1)$ and iterating $(a,b)\mapsto(2a+3b,a+2b)$. These have $a^2-3b^2=1$ and $1\le r\le2$. The largest $a\le Q$ for $Q\ge2$ is at least $Q/4$ and $b\ge a/2$. The exact excess on the second assignment is
\[
 q(r)-\sqrt3=\frac{(r-\sqrt3)^2}{2r}
            =\frac{1}{2ab(a+\sqrt3 b)^2}.
\]
It is consequently $O(Q^{-4})$. The argument charges frame height independently of the integral coefficient cost of the seven or ten decoders. Allowing a different frame on each letter would remove the common $s,t$ in the lower bound. The [return to the Catalan observer](campaign60_planar.md#the-angle-test) asks when the same precision law survives.
