# A hidden deletion makes three a second prime obstruction

[Guide](campaign60_calibrations.md) · [Prediction log](sixty/calibrations.md) · [All common prices](../artifacts/campaign60/calibrationsunions.json) · [Finite proof](sixty/calibrationsunions.py) · [Independent checks](../test_composition60_calibrationswires.py)

For the [golden pentagon](campaign59_gocstep.md#first-recover-the-exact-space-of-possible-answers), a physical position $(i,j,k,l)$ supplies a row in $E=K^{\otimes 4}$, where $K=\mathbb Q[t]/(t^2-t-1)$. Each leg has basis $1,t$. Under multiplication $\pi:E\to K$, the row has value $5$ at $i=j,k=l$ and zero otherwise. On $m$ blocks use the pointwise product of $m$ rows in $E$, with the same allowed positions independently on each block. The price counts simple tensors of four functionals whose sum agrees with $h\pi$ on these products. Branches may be added. Each branch reads each pooled site once. Work over $\mathbb Q$ or integrally and keep $h$ nonzero in the chosen ring. This operation is separate from the [single rational restriction](campaign60_calibrationscells.md).

Restrict $i,j$ to a nonempty label set $X$ and $k,l$ to a nonempty $Y$. Encode sets by binary masks, label zero in the low bit. Four cases each delete one of labels 5,6 on each side.

| Setting | $X$ | $Y$ | Width at one block | Width at two |
|---|---:|---:|---:|---:|
| A | 63 | 63 | 8 | 15 |
| B | 63 | 95 | 10 | 15 |
| C | 95 | 63 | 10 | 15 |
| D | 95 | 95 | 12 | 15 |

If only a set of possible settings is disclosed we require the **same branch sum** in every allowed setting. It suffices to add their row spaces. At one block this gives the following exact prices. The odd and even columns are integral.

| Possibilities | Width | Rational | Odd | Even |
|---|---:|---:|---:|---:|
| A | 8 | 2 | 2 | 2 |
| B, C or D singly | 10 or 12 | 3 | 4 | 3 |
| AB, AC | 11 | 3 | 4 | 3 |
| AD | 13 | 3 | 4 | 3 |
| BC, BD, CD | 13 | 3 | 5 | 3 |
| ABC | 14 | 3 | 5 | 3 if $3\mid h$, 4 otherwise |
| ABD, ACD | 14 | 3 | 5 | 3 |
| BCD | 14 | 4 | 5 | 4 |
| ABCD | 15 | 4 | 6 | 4 |

For **every** $m\ge2$ even a single setting has the last row's prices. The first- and second-block ranks come from actual address positions. All rows live in the 15-space $H=\pi^{-1}(\mathbb Q)$. Each of the four settings contains a row invertible in $E$. Hence once $H$ is attained, multiplying by that row preserves the dimension and gives the same answer forever. The prices at width 15 are [the established ones](campaign59_gocstep.md#upper-and-lower-prices).

## Lower prices from a smaller physical support

On masks $(31,31)$ the two second factors carry only the constant direction. The width is three, which fills $\pi^{-1}(\mathbb Q)$ on the remaining two factors. The functional has matrix
\[
 P=\begin{pmatrix}h&r\\r&h+r\end{pmatrix}
\]
for some $r$. It is invertible over $\mathbb Q$ by the field property, giving a two-branch lower bound everywhere. Restricting one of the masks of B, C or D to 31 and keeping 95 on the other side gives width seven on three factors. Now any solution restricts to $(x,y,z)\mapsto\lambda(xyz)$ with $\lambda(1)=h,\lambda(t)=r$. Every nonzero slice in one leg is an invertible matrix. Two terms could only supply a pencil spanned by two singular matrices. Hence three branches are necessary whenever B, C or D is possible. These reduced problems themselves cost exactly two and three even integrally. Writing $a,b$ for the two coefficient readings, the ternary formula at unit price multiplier is
\[
     aa(a-b)+bba+(a+b)(a+b)b .
\]
Evaluation at weights $0,1,2,3$ gives $1,0,1,1$. Fixing the last input to one gives the binary formula.


## Equal widths, two different obstructions

Index the four slices by legs two and four, each entry a matrix on legs one and three. For every triple of possible settings any successful sum has the form
\[
  \begin{pmatrix}P&Q\\Q&P+Q+uW\end{pmatrix},
  \qquad
  Q=\begin{pmatrix}r&h+r\\h+r&h+2r\end{pmatrix}.
\]
Indeed the generic field reading supplies $P,Q,P+Q$. For each of the four triples the [exact row checks](sixty/calibrationsunions.py) give width 14. They also verify a second independent annihilator supported entirely on slice 11, with the following $W$ in row order.

| Settings | $W$ |
|---|---|
| ABC | $(0,1,0,2)$ |
| ABD | $(1,-1,2,-2)$ |
| ACD | $(0,2,0,3)$ |
| BCD | $(2,0,3,1)$ |

These two free parameters exhaust the solutions. Both are integral in every integral solution. Read $r$ in slice 00, then use primitivity of $W$. In particular reducing these formulas modulo a prime after this step remains justified even if physical row rank were to drop there.

For BCD the determinant of $W$ is two. Since $QP^{-1}Q=P+Q$, the displayed block matrix has rank four whenever $u\ne0$. At zero the generic four-factor lower bound applies. Thus a change in **one** admissible setting, at unchanged width and odd price, can cost an extra rational branch.

For ABC suppose three integral branches suffice and $3\nmid h$. Reduce the **solution** modulo three, scaling $h$ to one. The polynomial $t^2-t-1$ is irreducible there, so every nonzero combination of $P,Q$ is invertible. Let $D_i$ be the three simple matrices on legs one and three. They must be independent. Their span contains the two-dimensional pencil, which itself contains no nonzero rank-one matrix. All three are needed even with one of legs two or four fixed to the constant input. Normalize their other two factors at that input. Equality of the two slices $Q$ forces identical second coordinates in each summand, say $s_i$. Thus with $R=P+Q+uW$,
\[
           P=\sum D_i,\qquad Q=\sum s_iD_i,\qquad R=\sum s_i^2D_i.
\]
Repeated slopes would make $Q-s_iP$ singular, so the slopes must be $0,1,-1$. Now $P-R,R-Q,R+Q$ must **all** be singular. This fails for every $(r,u)$ in the nine-element square, by direct determinants recorded in the archive. Thus prime three incurs a charge separate from the already familiar parity cost.

## How to build the upper prices

For three distinct rational slopes write $D_i=[R-(s_j+s_k)Q+s_js_kP]/[(s_i-s_j)(s_i-s_k)]$ with $j,k$ the other two indices. Rank one suffices. For example setting $h=6$ on ABC, use slopes $-2,-1,0$ and take
\[
  D_{-2}=\begin{pmatrix}1&-2\\3&-6\end{pmatrix},\qquad
  D_{-1}=\begin{pmatrix}0&0\\-10&10\end{pmatrix},\qquad
  D_0=\begin{pmatrix}5&0\\5&0\end{pmatrix}.
\]
The three moments give $r=-2,u=-10$. Use $(1,s_i)$ in each of the two intervening slots. For ABD, ACD and BC, the [three other lists](../artifacts/campaign60/calibrationsunions.json) already achieve $h=2$. These cover every other case priced at three. Each integral matrix of rank one factors integrally by taking a primitive column generator. Generic even-price lists cover the rest except A, whose odd witness scales directly.

For the odd prices take a basis of the rational physical row space, maintaining integral entries. Eliminate a column with odd pivot using integral combinations and remove all common integer content after each elimination. Stop at a new odd pivot. Earlier pivot entries can be even without vanishing. This process terminates for independent incoming rows. A division by two strictly lowers the minimum 2-adic valuation of nonzero maximal minors on the current basis including the incoming row, while an odd elimination preserves it. Without a division by two there are only finitely many old odd pivots to remove by triangularity modulo two. The resulting basis is independent modulo two. It spans the full saturation locally, since it has an odd maximal minor.

The three possible nonzero binary readings in each of four legs yield 81 possible binary responses. Include zero for padding. Pair their responses by XOR, then test reachability with at most five terms by matching a pair against another pair plus one atom. This supplies every odd lower bound in the table. The [witness lists](sixty/calibrationsunions.py) supply the matching integral prices at $h=1$. The first search restricted primitive pairs to $(1,0),(0,1),(1,1),(1,-1)$ with either overall sign. Only AD among the cases below six missed its bound. Lifting a shortest binary solution using coefficients up through two found an exact integral list there too. Its first term uses $(1,2)$ on leg one. Discarding that failure would have left a misleading extra cost on the mixed pair.


## Beyond the four deletions

[All paired masks](sixty/calibrationssupport.py) · [Growth census](../artifacts/campaign60/calibrationssupport.json) · [Parity and witness checks](sixty/calibrationsparity.py) · [Selected supports](../artifacts/campaign60/calibrationsparity.json)

For arbitrary nonempty $X,Y$, let $k=2+\mathbf1_{X\cap\{5,6\}\ne\emptyset}+\mathbf1_{Y\cap\{5,6\}\ne\emptyset}$. The field occupies at most $k$ legs. The direct bound on width is $2^k-1$ after imposing the rationality of the product. If attained, the corresponding generic $k$-factor tariff applies. A smaller width alone does not determine a saving.

Let $H_m$ be the physical span in degree $m$. Every nonempty support has a diagonal address. The checker verifies invertibility of its row $D$ by full rank of multiplication by that row in the sixteen-dimensional algebra. Then $D^{-m}H_m$ are nested, since their generating degree-one space contains one. After the first equality of dimensions these normalized spaces agree forever, by multiplying by the degree-one generators. Before the upper bound is attained it is the **normalized** spaces that stabilize. The original spaces can still translate.

For example, $(96,96)$ retains just two labels on each side yet already fills width fifteen on one block. The masks $(3,64)$ have widths $2,3,4,5,6,7$ before stabilizing at seven. The masks $(32,96)$ give $4,10,14$ and never reach fifteen. This separates the effects of purchase count, block length and the particular physical annihilator.


The [all-mask classification](campaign60_calibrationslimits.md) determines the eventual **rational and integral** prices for every mask and exhibits the unique pair whose rational price keeps alternating. Exactly one other pair alternates its physical spaces. Its odd-length integral price at multiplier one exceeds the binary lower bound, even after saturation. Thus the binary lower method in the preceding table has a concrete point of failure.

The extra [small-support probes](../artifacts/campaign60/calibrationsparity.json) retain the intermediate binary prices and short signed witnesses. On $(32,96)$ the first three binary lower bounds are $2,3,3$. The short alphabet gives upper bounds $3,5$ on the first two lengths, with no price through five found at the third. The broader integer construction gives four at the third and the pairing determinant proves its optimality. On $(3,64)$ the binary lower bounds are $1,1,2,2,2,3$ with short upper bounds $2,3,3,3,3,3$. The exploratory upper searches use the four primitive readings above, one overall sign per branch. Missing witnesses in that alphabet alone give no impossibility result. Exact transient prices at these lengths before stabilization are not required for the eventual argument.


### Return to the transient prices

[Early probes](sixty/calibrationsearly.py) · [Actual witnesses](../artifacts/campaign60/calibrationsearly.json)

After finishing the all-mask argument, return to the two early probes without the short-alphabet restriction. On $(32,96)$ at multiplier one the exact integral prices for the first four lengths are **2, 3, 4, 3**. The first uses
\[
 b a b(2a-b)+(a+2b)(a-2b)(a+b)(a+b).
\]
The second already has its even-line price by containment in the eventual even space, with the binary lower bound three. The first two lengths together give width fourteen and binary lower bound four. The second and third together give width fifteen and cost six. The latter is the first consecutive pair giving the full space.

On $(3,64)$ omit the constant leg. In this order positions one, three and four are the active ones. At multiplier one the rational prices are **1, 1, 2, 2, 2, 3** at lengths one through six. Integrally length one takes $(a-2b)bb$. At length two the two single products
\[
 (a+3b)b(-3a-4b),\qquad (-2a+b)b(-a-b)
\]
give multipliers two and three respectively. Their difference in reverse order gives one. At length three two suffice even at unit multiplier. The explicit expression is
\[
 (a+b)(-35a+399b)(3a+4b)+(a+2b)(115a-167b)(2a+b).
\]
Thus two previously missed savings require different changes of alphabet.

At lengths three, four and five a **rational** one-branch solution is impossible. Scale the three individual factors to primitive integer pairs and absorb the scalars into the right-hand multiplier. This multiplier must be integral at two since each physical diagonal has target an odd power-of-five value before scaling. If the multiplier has zero residue the response must vanish modulo two on the saturated basis. With unit residue it must equal the ordinary coefficient. Neither occurs among the 27 nonzero binary triples, checked separately on all three spaces. The zero response test is essential for allowing rational denominators in the original branch.

For sufficiency let $F_{ij}$ be the two-entry output reading on the final leg when the first two legs have indices $i,j$. Set $F_{00}=0$ and solve the $m+1$ required equations for $F_{01},F_{10},F_{11}$ in this order, setting unused entries to zero. The [witnesses](../artifacts/campaign60/calibrationsearly.json) give $F_{01},F_{10}$ independent. Writing $F_{11}=xF_{01}+yF_{10}$ yields
\[
              (a+xb)b F_{01}+ b(a+yb) F_{10}.
\]
This gives the rational upper bounds. For the unit multiplier, two-term **integral** feasibility at lengths four and five is still open, as is one-term integral feasibility at length two. At length five only one of the three binary pairs survives modulo four. Its factors have eight possible first lifts after fixing the odd pivot of each binary reading to one and retaining one odd scalar per product. The lift test proves restrictions on a candidate, without supplying an integral solution.

Here a single common tensor covering both lengths two and three already has to serve the entire seven-dimensional space, so three suffice and are necessary even rationally. Every pair of different lengths at most six has full width except $(1,2)$ and $(1,3)$. This is a second example where the time of a physical assignment determines which field bound applies.
