# LIX · Learn the table even when some answers are wrong

[Exact access](campaign59_multiply.md) · [Clifford test and lower bound](campaign59_fourprobes.md) · [Forecast](fiftynine/triality.md) · [Online replay](fiftynine/recoverlaw.py) · [Transcripts](../artifacts/campaign59/recoverlaw.json)

Give the receiver $e$ erased attempts with an erasure mark and permit up to $f$ arbitrary substitutions of whole vector replies. Require exact recovery of the same unknown orthogonal transport, including its handedness. Count every attempt. Then

$$
 \boxed{N_{\rm adaptive}=3+e+2f,\qquad
 N_{\rm fixed}=4+e+2f .}
$$

The optimal online construction needs no advance knowledge of the budgets to choose its next action. It can use integer input pairs up to a known rescaling. The result is a worst-case noiseless statement on the good replies. It does not offer a robust analogue of the small-error constants for the four fixed probes.

## Lower bounds with a common transcript

Erase the first $e$ calls. Give truthful replies to the next two in an adaptive strategy. Some other law also fits, by reflection. For a fixed schedule choose **three** common replies by the cup-square argument instead. If at most $2f$ calls remain, answer from each of the two laws up to $f$ times. The recorded transcript is feasible under either one, including the actual questions chosen in response to past answers. These constructions also apply when the requested number of calls stops part way through a stage.

## A scheduled list

Any finite number of two-planes can be chosen so that **every four** identify the table. To see the simultaneous condition, the space of two-planes in seven dimensions has dimension 10. Four generic planes span the seven axes, excluding opposite signs. An ambiguity at one sign would give a unit $n$ and an orthogonal complex structure $J$ on its six-dimensional perpendicular space such that each two-plane lies in the span of $n$ and a complex line. Even allowing every such $J$, the choices of $(n,J)$ have dimension $6+6$, since $O(6)/U(3)$ has dimension $15-9$. For each of the four queries allow a complex line in complex dimension three, then a real two-plane in real dimension three, adding $4+2$ dimensions per query. The total is at most 36, below 40. The bad choices lie in the image of this compact smooth parameter space, which has measure zero by its dimension. The same holds for the common-normal condition. Thus the good set is open dense, including after any finite number of four-sublist requirements. Rational bases are dense too.

Take $4+e+2f$ such questions. Two candidate laws that both fit would have at least four common truthful positions. Hence they agree. This step is an existence proof for arbitrarily long fixed lists. The four explicit planes need no genericity assumption when no reply is damaged.

## How to choose the next question

Select each new plane disjoint, as a vector subspace, from every earlier one. At any date examine each pair of earlier unmarked replies. For each sign separately solve the two stacked linear conditions of the [Clifford test](campaign59_fourprobes.md). A reply off the required product sphere or inconsistent with the external inputs can be ignored in this operation. It still counts as a call and a possible substitution.

Whenever some law fits those two replies, the corresponding associative three-planes $B_1,B_2$ meet in dimension at most one. Two independent common vectors would determine their cross product and hence their entire three-plane, impossible since the input planes span four dimensions. For a sign with solutions the linear kernel therefore has dimension at most two. The opposite kernel has dimension at most two as well, since it is the common normal space in the coordinates at a solution. So there are at most two projective lines of candidate laws, counting isolated points as well.

For this **already seen pair of replies** impose two requirements on the next query.

1. Its input plane must project onto $(B_1+B_2)^\perp$. This space has dimension at most two, and surjectivity is generic. An opposite-sign coincidence after the next reply would require a remaining common normal, now impossible.
2. In each two-dimensional solution kernel pick two independent vectors. Require their predicted products to differ. They describe different laws, so this is a nontrivial bilinear test. If *any* two different lines in this kernel gave the same new reply, both would satisfy the same linear equations, which would then hold on the entire kernel. The chosen test prevents that.

There are only finitely many constraints, even with arbitrarily many false replies in the history. They can all be met at once. For a constructive bound after $m$ attempts take
$$
 D=1+m+3\binom m2 .
$$
Choose one nontrivial minor of the two input columns ensuring rank two, one minor ensuring disjointness for each earlier plane, and at most one projection minor and two distinguishing coordinates per earlier pair. Each factor is nonzero as a polynomial, with degree at most one in each entry of the proposed pair. The product has degree at most $D$ per entry. Interpolation guarantees a nonzero value somewhere on $\{0,\ldots,D\}^{14}$. Search using the actual rank and product tests. The first input may subsequently be normalized. This bound controls the integer magnitudes, without promising an efficient search at large $m$.

Thus **no two different laws agree at three positions of this actual record**. A decoder tries signs and subsets of all but $f$ of the unerased replies and solves linear equations. If necessary use at least three positions and retain all that fit. At $3+e+2f$ any two survivors would agree on at least three. The legal table always survives.

The asymmetry is important. A fixed list must control all possible triples of answers in advance. The adaptive procedure has to avoid only the continuations of pairs actually seen. This is how a geometric condition on the space of laws becomes a reduction of one in the price of an error-correcting observation.

## Reversing the test

The [replay](fiftynine/recoverlaw.py) starts at $12$ and $34$ with the original table. The other law with spinor $e_3$ and the same sign gives identical replies. The positive kernel has basis $1,e_3$ and the negative kernel has basis $e_5,e_6$. The plain $56$ question fails to break the first ambiguity. Changing the second input to $e_1+e_6$ breaks both. The replay tries this explicitly and then uses a fixed stream of integer proposals, accepting only those meeting the exact constraints. In the damaged cases it erases the third attempt, takes $f$ replies from the second law, and returns to the first. The prefix until the final call still permits both laws. Every allowed subset and both signs are checked at the final date. The record contains the two competing truthful replies and the reply actually seen. A lower-bound witness may use legitimate products for every substitution.
