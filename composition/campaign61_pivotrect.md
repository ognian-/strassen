# Can the two partial pivot rectangles extend?

[Forecast](sixtyone/pivot.md#beyond-the-two-selected-partial-pivot-rectangles) · [Earlier rectangles](campaign60_batch.md#a-different-rectangle-at-the-surviving-ranks) · [Symbolic tests](sixtyone/pivotrect.py) · [Elimination data](../artifacts/campaign61/pivotrect.json)

Keep the six occupied pairs of each [LX partial board](../artifacts/campaign60/batchdistance.json) but forget **all** their weights. Use $H_{xy}=(-1)^{x\cdot y}$. Require unit direct readings $p^\top H q=1$ at the nine crossings. Nonzero endpoints are required over the rationals. A whole side can be scaled by an arbitrary nonzero rational, with reciprocal scaling on the other. The complementary readings on the selected pairs are $(Jp)^\top H Jq$ with $J(l,r)=(r,-l)$. A full minimal solution of spans $(7,8)$ or $(7,7)$ bounds their rank by two or three respectively, including after any extra pure pairs are attached.

There is a local answer **before adding any addresses**. At the rank-two board every direct solution with complementary rank at most two has bad reduction at three. At the rank-three board good reduction would turn all six pairs into singletons. Consequently neither family can justify treating good reduction as automatic. The tests below use the original addresses, including their signs, and allow weights of any rational height.

## The two-dimensional rank allowance

In order, place row pairs at $(0,1),(2,6),(7,14)$ and column pairs at $(0,8),(2,6),(11,12)$. Denote their sums and differences by $S_i,D_i$ and $T_j,E_j$ with indices from zero. The first three all-positive cells let us normalize $S_0=S_1=T_0=T_1=1$. Put $a=D_1$ and call the actual two weights of column pair two $x,y$. The remaining direct equations imply
\[
 E_1=\frac{a+3}{a-1},\quad
 S_2=s=\frac{1-a}{a+3},\quad
 x=ay-1,\qquad
 D_0=\frac{1-y}{x},\quad D_2=\frac{sx-1}{y},\quad
 E_0=1-\frac{2(s-1)}{s-D_2}.
\]
Indeed the $(1,1)$ entry is $-1+(1-a)(1-E_1)/2=1$ and $(2,1)$ gives $-sE_1=1$. Against the last column the three readings are $D_0x+y,-x+ay,sx-D_2y$. The $(2,0)$ entry is $s-(s-D_2)(1-E_0)/2=1$. Every division uses a nonzero endpoint or a nonzero direct constraint. In the program $b=T_2=x+y$ is the second parameter, so $y=(1+b)/(1+a)$.

Suppose all six pairs are integral at three after reciprocal scaling. Normalizing the top-left entry preserves this since both sums there must be units. Modulo three $a$ cannot equal one by $E_1$ or zero by $s$. Thus $a=-1$. This gives $s=1$. If $y=0$ in the residue field, $x=-1$ and $D_2 y=sx-1$ is impossible. If $y=-1$, then $x=0$ and $D_0 x=1-y$ is impossible. Therefore $x=y=1$. The six pairs reduce respectively to
\[
 (-1,-1),(0,1),(-1,-1),\qquad (1,0),(0,1),(1,1).
\]
Their complementary table is
\[
                 \begin{pmatrix}0&0&1\\2&2&1\\2&0&1\end{pmatrix}.
\]
Its determinant is nonzero modulo three. Hence even this selected rank-two allowance already rules out such a scaling. This argument uses only the six pair responses, whose scalar coefficients are traces on their respective blocks. A change of basis cannot fix this obstruction. The LX example itself has $a=-5,b=-1/2$ and $E_1=1/3$.

## The three-dimensional rank allowance

Now the row addresses are $(0,1),(2,3),(4,12)$ and column addresses are $(0,4),(1,3),(5,15)$. Normalize $S_0=S_1=T_0=1$. The signs in the remaining singular cells require
\[
 (S_i,D_i)=(1,a),(1,b),(a,c),\qquad
 (T_i,E_i)=(1,1/a),(1/a,1/b),(1/a,1/b).
\]
The remaining invertible cell is $-1+(a-c)(1/a-1/b)/2=1$. Thus $c=a(a+3b)/(a-b)$. Here $a,b$ cannot be zero or $\pm1$, and $a\ne\pm b$ since all endpoints are occupied. The earlier example uses $a=2,b=3$.

For good reduction, $a,b$ must be units at three, and $a-b$ must be a unit since the second weight on the last row pair is $-2ab/(a-b)$. Conversely this suffices for all six pairs. The residues are opposite, each of $a,b$ being $1$ or $-1$. Each ordinary pair on the first two rows and all three columns loses exactly one endpoint. The remaining row loses its first endpoint $a(a+b)/(a-b)$. Thus **every** pair becomes a singleton. This predicted collapse is stronger than merely detecting a change of rank. At the earlier rational example $b=3$ already violates the unit test.

## Neither board extends over the rationals

These statements survive allowing **every weight** on the given addresses. At complementary rank two take the three $P$ pairs on the seven-scalar side and the $Q$ pairs on the five-scalar side with a conic. At rank three both sides are seven scalars. Each incomplete seven-scalar side still needs four nonempty, disjoint supports on ten unused positions. If there is no singleton there must be at least two further pairs.

Here are the exact tests. The [code](sixtyone/pivotrect.py) substitutes the two parameters of each board in the signed readings. For an unused position $x$ on the $P$ side write $g_j(x)$ for its reading against $Q_j$. A singleton is possible only when the three readings agree and are nonzero. Its weight is then fixed. For an additional pair at $x,y$ take any indices $i,j$ and put
\[
  u=g_j(y)-g_i(y),\quad v=g_i(x)-g_j(x),\quad
  h=u g_i(x)+v g_i(y).
\]
If one difference is nonzero both must be, since both weights are required nonzero. The only possible weights are $(u/h,v/h)$. A solution must have $h\ne0$. Test these weights against **all three** readings. Reverse the sides in the same manner.

For each chart clear denominators and add any required complementary minors. Ask for the ideal of those equations over the rationals, saturated by the nonzero weights and denominators, via [the earlier elimination code](sixty/batchpivot.py). A unit ideal rules out all such points. When a common factor is cancelled in forming the extra weights, any actual pair covered by the chosen nonzero contrast still has that factor nonzero. Thus these tests may keep extra points but do not drop such a pair. The [archive](../artifacts/campaign61/pivotrect.json) gives the surviving bases, including the charts which agree only on an algebraic extension. The final rational step below is essential.

### Rank two

Try every unused $P$ singleton and all three contrasts on every unused $P$ pair. In addition to the original complementary determinant require every new three-row minor against the three selected $Q$ pairs whenever a pair is added. There are 136 nontrivial charts. Twenty-eight survive this step, including just one singleton chart, at 13. There it is necessary that
\[
   ab-a-b-3=0,\qquad
   b^3-2a^2+3b^2-8a-21b-13=0.
\]
Substitute $a=(b+3)/(b-1)$ and clear denominators. The resulting monic polynomial
\[
 (b^3+3b^2-21b-13)(b-1)^2-2(b+3)^2-8(b+3)(b-1)
\]
has no root modulo three. It has no rational root either. This uses a monic equation in characteristic zero and makes no good-reduction assumption about an original pair.

Consequently at least two further disjoint pairs are required. If a pair has all contrasts vanishing at both endpoints, one endpoint already admits a singleton since the common readings cannot both be zero. Otherwise the three contrasts cover it. Join the surviving charts for **each** disjoint pair of supports at the same parameters. Even omitting the new minors involving both extra pairs at once, of 219 joins just fifteen remain. All require
\[
                  a=b-2,\qquad b^2-4b-1=0.
\]
The only possible two nonsingleton supports there are $(3,5),(10,15)$. The quadratic has discriminant twenty. This excludes every rational completion.

### Rank three

On the ten unused $P$ positions, $g_1$ and $g_2$ always differ since $a,b\ne0$ and $a\ne\pm b$. The possible ordered pairs of readings are of opposite sign at a common nonzero magnitude, or have different magnitudes $1/|a|,1/|b|$. Thus there is no singleton and we can demand an additional pair other than $(5,15)$. On the other side the readings of $P_0,P_1$ differ except at 8 and 12, where both are one. A singleton requires $c=1$ or $c=-1$ respectively. Try both. Without a singleton we need a pair other than $(8,12)$. Any such pair must use the contrast of $P_0,P_1$, since it cannot contain just one of 8 and 12.

The initial lists of 48 and 30 charts reduce to 21 and 20 after the three readings on each. There are 420 crossings. Adding the missing direct unit leaves eighteen. Adding the four-by-four complementary determinant when both new groups are pairs leaves eight. For example, before the latter test, the pairs $(10,14),(6,7)$ leave the curve $a^2+ab-3a+b=0$. After it, this example requires $2a+3b=7$ and $3b^2-6b+7=0$.

For all four pair-pair survivors the necessary quadratics are $b^2\pm10b+5=0$ or $3b^2\pm6b+7=0$, with discriminants eighty or minus forty-eight. For the other four, up to simultaneous sign reversal of $a,b$, the equations include
\[
          5b^2+2a-2b-1=0,\qquad ab-a+3b+1=0.
\]
Eliminating $a$ gives
\[
                  (5b^2-2b-1)(1-b)+2(3b+1)=0.
\]
Its leading coefficient is a unit at three and it has no root in the residue field, so it has no rational root. This also excludes the singleton cases.

Both failures transport by simultaneous Walsh address equivalences, including affine translation, with the corresponding signs on the opposite weights. They apply to the stated two address families with their assigned components. Other address families require their own exclusions.

## Return tests

The complementary rank predicted which rows to attach. The **unused** positions returned a condition on an apparently free local parameter, even when no good reduction was available. For the next test ask which other near-singular pivot shapes admit a contrasting pair on every unused endpoint and therefore the same elimination. In reverse start from the admissible extra supports and deduce the needed rank of the old pivot before testing a conic. Keep the sign and normalization controls from the [local lift](campaign60_batchdistance.md), especially when a whole active pair would collapse to one residue.
## Exchanging the conic

Move the conic to the $P$ side of the rank-two example, keeping all six marked pair addresses. This change is substantive. The [test](sixtyone/pivotreverse.py) permits any affine transformation on the four address bits and the inverse transpose with a separate translation on the other side. Match the three ordered pairs with arbitrary flips and pair permutations. The six old points affinely span the four-bit space, so their images determine every candidate. Four row transformations work, none induces the required column arrangement.

Now ask for four more scalar groups on $Q$ instead of $P$. The [same simultaneous test](../artifacts/campaign61/pivotreverse.json) on the transposed pair lists leaves thirteen of 136 one-group charts. The unique singleton at 13 requires $5b^2=1$. Thus there must be two additional disjoint pairs over the rationals. Of 54 disjoint joins, 35 survive. Every one requires $5b^2-1=0$ or $b^2-4b-1=0$, so none works over the rationals. Both component assignments are therefore excluded. Retaining algebraic possibilities through the final rational check was necessary on both sides.
