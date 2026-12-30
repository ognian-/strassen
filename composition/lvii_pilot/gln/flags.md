# Entropy flags, exact recovery and the price of a return message

[Review](../../campaign57_gln.md) · [Lean extension](Flags.lean) · [Incidence calculations](flags.py) · [Certificates](../../../artifacts/campaign57_pilot/gln_flags.json) · [The same Fano complex](chambers.md)

## A converse in the clone's own flag geometry

Fix **one** uniform finite model `M` in [the entropy construction](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/FiniteCovers/Entropy/GaussianModel.lean). Write $f_X$ for the flag of a read $X$. All entropies are in bits. Let $J=(X,Y)$ and let $C$ be any common deterministic read. Set
\[
  \Delta=I(X;Y)-H(C)=I(X;Y\mid C), \qquad
  R=d_2(f_X+f_Y,f_C+f_J).
\]
The conditional identity uses $H(X,C)=H(X)$ and its analogues for $Y,J$. The paper-and-pencil deductions below are consequences of the supplied flag calculus. Its model existence hypotheses still apply. The finite protocols later in this note need no such model.

The [source estimate](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/FiniteCovers/Entropy/FlagCalculus/Bounds.lean#L51-L76) gives $R^2\le\Delta$. In the reverse direction we obtain
\[
 \boxed{\quad\Delta\le R\sqrt{H(J)},\qquad
       R^2+d_2(f_X,f_Y)^2\le H(J)-H(C).\quad} \tag{1}
\]
In particular $f_X+f_Y=f_C+f_J$ **if and only if** $X,Y$ are conditionally independent given $C$. The Lean statement `exact_iff` uses $I(X;Y)=H(C)$. Its usual interpretation follows by averaging the divergence from the product of the two conditional marginals over the positive-probability cells of $C$. If $H(J)=0$, all the quantities in (1) vanish.

Here are the two steps.

* Pair the two sums against $f_J$. By [superadditivity and the repeated summand identity](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/Foundations/Flag/Subquotient.lean#L119-L132) the first pairing is at least $H(X)+H(Y)$ and the second is exactly $H(C)+H(J)$. The [Lipschitz bound](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/Foundations/Flag/TriangleInequality.lean#L87) on this pairing gives the first inequality.
* Apply `quadrilateral_add` in cyclic order $X,C,Y,J$. The four squared side lengths add to $2(H(J)-H(C))$ by [factorization](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/FiniteCovers/Entropy/FlagCalculus/Sums.lean#L29-L44). One diagonal costs $H(J)-H(C)$. This gives the second inequality. When $C$ is constant and $J$ is injective, $f_J$ is the total flag. The [parallel sum identity](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/FiniteCovers/Entropy/FlagCalculus/Sums.lean#L91-L106) makes the second bound an equality. A balanced joint read admits the same reduction by restricting through a lens to its image. Indeed number each equally sized fibre, so that the sample space is a product of the joint image and a residual index. Both reads factor through the first projection.

In particular, writing $P$ for the pairing of $f_X,f_Y$, we get
\[
     H(C)+\tfrac12(\Delta+R^2)\ \le\ P\ \le\ I(X;Y).
\]
This sharpens the lower bound $I/2$ in `info_le_pair_flag`. It uses no cancellation of a flag. The more general `7√η` estimate in the source allows approximate common and joint reads. Its five hypotheses include **both** conditional costs for the proposed joint read. Formula (1) assumes the actual joint and an exact common read.

## Where the metric is a price

Let a finite group $G$ be uniform and read $X=gU,Y=gV$. Set $W=U\cap V$ and $L=\langle U,V\rangle$. The joint read is the $W$-coset. The maximal common read is the $L$-coset, since moving inside either fibre generates exactly this equivalence. Put
\[
    a=[U:W],\quad b=[V:W],\quad m=[L:V].
\]
The $a$ possible $Y$'s per $X$ are equiprobable, as are the $b$ possible $X$'s per $Y$. Direct counting gives
\[
 \Delta=\log_2(m/a)=\log_2(|L|/|UV|).
\]
Consequently the flag sum is exact precisely when $UV=VU$. This includes every pair in a finite abelian group. In that case
\[
    d_2(f_X,f_Y)^2=\log_2[L:W]=\log_2 a+\log_2 b .
\]
Each summand is the directional advice price. If the receiver knows $X$ and the sender sees $Y$ only, label the $a=m$ possible values of $Y$ in each common cell and reuse labels. The lower bound is the number of possibilities over a single $X$. This charges unrestricted symbols, before whole-bit rounding or constraints on the maps.

For general $U,V$, make a graph on the $Y$'s in a common cell. Join two when a single $X$ permits both. Zero-error sending with observation $Y$ alone costs exactly its chromatic number $\chi$. A conflict forces distinct symbols and a proper colouring supplies the decoder. If the sender can see both, $a$ symbols always suffice. For $n$ copies, two tuples conflict if equal or adjacent in every coordinate and different overall. With $\chi_n$ the corresponding chromatic number,
\[
  0\le \log_2(\chi_n/a^n)\le n\Delta. \tag{2}
\]
This is a budget on **excess alphabet cost**. It need not predict that cost. It is also different from the cost of the additive discrepancy $R$.

* On the six incident vertex-edge flags of a triangle the two subgroups are distinct order-two subgroups of $S_3$. The conflict graph is complete. There are three messages versus two with the edge disclosed to the sender. Equality holds in the upper bound at every length.
* On a square the vertex conflict graph is bipartite, so the left equality holds at every length despite $\Delta=1$. The vertices and edges are again coset reads of the dihedral group.
* The pentagon costs three symbols and then five, as opposed to four with full disclosure at length two. Send $i+2j\bmod 5$ for two vertices. The differences $0,\pm1$ allowed by a common edge tuple yield no collision. For the lower bound put $h=1/\sqrt5$ and map vertex $i$ to $(\sqrt h,\sqrt{1-h}\cos(2\pi i/5),\sqrt{1-h}\sin(2\pi i/5))$. Nonadjacent vertices are orthogonal. A message class of length $n$ yields orthonormal tensor products, each with squared overlap $h^n$ against the north-pole tensor. Hence it has size at most $5^{n/2}$. The exact even-length price is $5^{n/2}$. [The checker](flags.py) also finds the maximum class in the square directly.

This links `poly_complex/theory-234.md` on response-complete folds to [LVI's installed questions](../../campaign56_beforerate.md). The entropy proof supplies a way to measure common information. Our folds force a separate account of who may see the conditioning read and when.

## A finite counterexample to treating all flags as vectors

On uniform $\mathbb F_q^2$ take the constant and full reads as two poles, and the $r=q+1$ projective linear reads as leaves. Every two distinct leaves are independent with the full join. Each pair of leaves therefore sums to the same full flag. This rules out unrestricted cancellation. The squared distances in units of $\log_2 q$ are the graph distances of $K_{2,r}$. For $q=2$ the three leaves and full read would have Gram matrix
\[
  \begin{pmatrix}I_3&\mathbf1\\\mathbf1^t&2\end{pmatrix},
  \qquad\det=-1 .
\]
The least distortion into Hilbert space is $\sqrt{3/2-1/r}$. Make the embedding noncontracting. The mean squared cross-distance is at least the sum of the two within-group variances, at least $1/2+(r-1)/r$ by the within-group squared distances. A regular simplex of side $\sqrt2$ and two opposite points perpendicular to it at distance $1/\sqrt2$ from its centre attain the bound. There is no conflict with the [simultaneous chart theorem](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/FiniteCovers/Entropy/FlagCalculus/Sums.lean#L153). The latter uses actual product coordinates. The [translation identities](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/FiniteCovers/Entropy/FlagCalculus/GaussianFlagLines.lean#L63-L99) explicitly require alignment.

## An exact feedback theorem on projective flags

Take the incident pairs of points and hyperplanes in $\mathbb F_q^d$, $d\ge3$, uniformly, with $q$ a prime power. These are coset reads for the general linear group. Let $X$ be the hyperplane, $Y$ the point. Write
\[
 N=(q^d-1)/(q-1),\qquad k=(q^{d-1}-1)/(q-1).
\]
Every pair of points lies in a common hyperplane. Therefore $\chi_n=N^n$ and $a=k$, attaining the upper bound of (2) at every length. For the [21 Fano flags](chambers.md) these prices are seven and three. The complete error curve with $1,\ldots,7$ forward labels has respectively $7,13,17,18,19,20,21$ correct flags out of 21. This is the maximum over all 877 partitions. It exhibits the difference from a [typical-register argument](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/Foundations/Motives/Readings/Values/TypicalRegisters.lean#L7-L26) that allows rare failures.

Now allow the receiver to send one feedback message depending only on the hyperplane, then let the sender reply with one of **exactly $k$** symbols. Each feedback value installs a colouring of points. It serves precisely the hyperplanes where every colour appears once.

**The minimum number of feedback values is $d-1$.** This is an alphabet size. Two values mean one bit.

**Construction.** Pick $d-2$ independent points. Projection from each point to the quotient by its line gives $k$ colours on all other points. Colour the centre arbitrarily. This serves every hyperplane avoiding the centre. The remaining hyperplanes all contain the $(d-2)$-dimensional span of the centres. They form a pencil. Give each point of the common span a separate colour. The other points in the different members of the pencil are disjoint, so label them separately with the same remaining $q^{d-2}$ colours. That is one additional colouring.

**Lower bound.** Suppose $r=d-2$ colourings suffice. For colouring $i$ take the linear span of all points alone in their colour class. Denote its dimension by $t_i$, sorting so these numbers increase. Every served hyperplane must contain this entire span. A colouring missing any colour serves no hyperplane and can be discarded or replaced.

Choose $g$ by taking the initial segment on which
\[
             q^{t_i}\le (r-i+1)q^i,\qquad i=1,\ldots,g,
\]
stopping at the first failure or at $r$. The singleton sets of these $g$ colourings cannot cover all points. Indeed
\[
 \sum_{i=1}^{g}q^{t_i}\le \sum_{i=1}^{r}(r-i+1)q^i<q^d ,
\]
where division by $q^d$ bounds the last finite sum strictly by $\sum_{j\ge2}(j-1)/q^j=1/(q-1)^2\le1$. The projective point count follows by subtracting one for each nonempty term and dividing by $q-1$.

Choose a point outside the union. For each of the $g$ colourings choose a second point with its colour. Their joint span $V$ has dimension at most $g+1\le d-1$. Every hyperplane containing $V$ defeats the first $g$ colourings. If $g=r$ we are done. Otherwise each remaining colouring requires a span of dimension $t_i$ with $q^{t_i}>(r-g)q^{g+1}$. Among hyperplanes containing $V$ the fraction also containing its required span is at most
\[
  \frac{q^{d-t_i}-1}{q^{d-\dim V}-1}\le q^{g+1-t_i}<\frac1{r-g}.
\]
The union misses at least one hyperplane. This proof includes $g=0$. Counting singleton classes requires the forward alphabet to be saturated. The construction and the count have independent checks over the prime fields in the [data](../../../artifacts/campaign57_pilot/gln_flags.json).

**One extra price in dimension four.** With only two feedback values, for $q$ odd or $q=2$ the minimum forward alphabet is
\[
      N-q\left\lfloor(q^2+1)/2\right\rfloor.
\]
Use the $q^2+1$ disjoint projective lines supplied by the one-dimensional subspaces of $\mathbb F_{q^2}^2$. Split them as evenly as possible. Each colouring collapses the lines on its side and uses singletons elsewhere. A hyperplane cannot contain two disjoint lines, so at least one colouring works.

Conversely, any line through a repeated pair in one colouring must be skew to every such line of the other colouring. Otherwise one plane defeats both. Thus the sets of nonsingleton points are disjoint. If both colourings have collisions, projecting from any repeated line on the other side embeds each nonsingleton class in a projective line, giving size at most $q+1$. Saving $s$ colours requires $s+\lceil s/q\rceil$ or more nonsingleton points per side. Hence $2(s+\lceil s/q\rceil)\le N$. This gives the stated bound for odd $q$ and $q=2$. For even $q>2$ the two bounds can differ. The exact binary tradeoff, indexed by one, two or three return values, is **15, 11, 7** forward symbols.

## Two copies use three feedback values in the Fano plane

Fix a centre $o$ in a projective plane of order $q$. Encode any other point by $(i,x)$, with $i$ its line through $o$ and $x$ its index among the $q$ remaining points there. Use indices modulo $q+1$ and $q$ respectively. A line avoiding the centre sees every $i$ once. A line through the centre sees the centre and every $x$ for a fixed $i$.

Use the number of the two received lines through the centre as feedback. With zero or two such lines use independent encoders. With one such line the sender does **not** learn which. Send
\[
  (i+j\bmod(q+1),\ x+y\bmod q)
\]
for points $(i,x),(j,y)$. If one point is the centre send the other point's line index with a special second coordinate. The through-centre line index is known to the receiver. Subtraction recovers the other line index, which fixes the point on the avoiding line, and hence the remaining coordinate. This uses exactly $(q+1)^2$ symbols for every feedback value. The double-centre input cannot occur in this branch and may receive a dummy label. The construction uses only plane incidence.

**Two feedback values are impossible for the Fano plane.** Here is a small certificate for the lower bound. Identify the seven line labels with nonzero binary triples, where point $x$ belongs to line $u$ if $u\cdot x=0$. Each of two hypothetical nine-colour encoders is responsible for a subset of the $7\times7$ line pairs. Allocate overlaps arbitrarily.

1. Fix the second line. One colour appears at most twice among the 21 point pairs with second point on that line. The first lines served by that encoder must see the colour exactly once. If the two occurrences have different first points, this permits at most four lines, precisely the four avoiding the third point on the line joining them. One occurrence permits at most three. Two on the same first point permit none. Thus the split is four against three. The four form the complement of a pencil and the three are that pencil. This holds for every row and column.
2. The binary allocation function $F(u,v)$ is affine in $u$ and affine in $v$ on the punctured binary spaces. The four functions $1,u_1,u_2,u_3$ are linearly independent there. Evaluating at an affine basis shows that the coefficients in the first variable are affine in the second. Hence
   \[
     F(u,v)=u^t Mv+a^tu+b^tv+c .
   \]
   No slice can be constant. If $M$ is invertible this forces $a=b=0$. If $\operatorname{rank}M=r<3$, then $a,b$ lie outside the respective column and row spaces, since every vector in those images has a nonzero preimage. Independent invertible changes of the two bases preserve incidence with the inverse-transpose changes on points. Choose the first $r$ basis vectors in the coefficient spaces to give a rank decomposition of $M$, then take $a,b$ themselves as the next vectors. Swapping the two encoders removes $c$. The four representatives are
   \[
     \sum_{i=1}^{r}u_i v_i+[r<3]\,(u_{r+1}+v_{r+1})
   \]
   with the extra term omitted at full rank.
3. For each representative, connect two point pairs if some line pair allocated to the same encoder contains both. The [four explicit ten-cliques](../../../artifacts/campaign57_pilot/gln_flags.json) use the zero class at ranks $0,1,2$ and the one class at rank $3$. Each of the 45 edges in each list has a directly checkable incidence witness. Ten distinct colours would be necessary. This argument allows arbitrary mixing inside the two encoders.

The exact price is therefore **three**. A palette formed by two fixed separate three-colour maps serves at most $4^2=16$ line pairs, so three such palettes miss at least one of the 49 demands. Four product palettes work. The mixed encoder serves 24 line pairs without learning the orientation. With a fixed binary message budget, three and four both cost two bits. Over repeated two-copy blocks, packing these choices gives at most $\tfrac12\log_2 3$ feedback bits per instance asymptotically, with nine forward symbols per block. The all-length optimum remains open here.

For any $n\ge2$ the same obstruction rules out two feedback values and $3^n$ forward labels. Fix all but two received lines. In a one-line slice of free line choices there are $7\cdot3^{n-1}$ point tuples. Again a colour appears at most twice, so steps 1–2 apply. Each vertex of the ten-clique in step 3 can be replaced by all $3^{n-2}$ tuples of the fixed lines. The resulting clique has size $10\cdot3^{n-2}>3^n$.

## What to take back

Keep the common read, the actual joint, and the legal message direction as three distinct items in a fold. In the [common synthesis problem](../../campaign57_jointlifts.md), a choice before learning an assignment changes the set of allowable maps. In this example the analogous change multiplies the one-copy cost by $7/3$. The prices have different units. For controller searches include a check for nonlinear gains from **ambiguity in the feedback itself**. Here a summary that forgets which line went through the centre is sufficient for a joint encoder.
