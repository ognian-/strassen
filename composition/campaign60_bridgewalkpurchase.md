# LX · One extra CZ copy, until a factorization moves

[Return to support release](campaign60_bridgewalk.md) · [LIX pooled coefficients](campaign59_gocstep.md#how-many-additive-readings-recover-the-golden-output) · [Auxiliary maps](campaign59_descent.md) · [Program](sixty/bridgewalkpurchase.py) · [Evidence](../artifacts/campaign60/bridgewalkpurchase.json) · [Checks](../test_composition60_bridgewalk.py)

Two installed factorizations give **identical matrices** at all sixteen addresses. Each supplies a specified five-by-six demand over $\mathbb Q$ with one extra CZ copy. A fixed reader for both needs **two**. With only one copy the identity of the factorization must be known before buying the reader. A second block can also trigger the increase, even when it asks for scalar coordinates only.

These prices apply to the following operation. Keep the four local golden maps of the [two pentagons](campaign59_pentagon.md) and multiply the entries of all copies at each site in $K=\mathbb Q[\varphi]$. An auxiliary address selects a rational linear functional on the resulting two coefficients at each site, constant across the original addresses and outputs. The auxiliary sign table is the ordinary CZ table on the extra copies. The four physical maps are independent. Require one specified common nonzero target scale, removable by a final rescaling. No external sum of independent submissions is allowed. No lower bound here applies to [arbitrary new maps](campaign60_bridgewalk.md).

## Which coordinates ask for the extra copy?

Use zero-based indices. Let $A$ denote coordinates 0 through 4. In the following table both legs of a pair are restricted to the same indicated list. All readings on the resulting rectangular tensor are required, including its zeros. “Dimension” is the dimension of the span of physical output rows in the tensor product of the four coefficient spaces.

| Row coordinates | Column coordinates | Intervention | Dimension | Minimum extra copies |
|---|---|---|---:|---:|
| $A$ | $A$ | Original | 3 | 1 |
| $A$ | $A,5$ | Original | 5 | 1 |
| $A,5$ | $A,5$ | Original | 8 | 1 |
| $A$ | $A,6$ | Replace 5 by 6 | 7 | 2 |
| $A$ | $A,5$ | Move the whole column frame | 5 | 1 |
| $A$ | $A,5$ | Keep both whole frames possible | 7 | 2 |
| $A$ | $A,5$ | Move the column frame only at the vertices | 7 | 2 |
| $A$ | $A,5$ | Multiply by a second $A$ by $A$ block before reading | 7 | 2 |

The frame move replaces column factors $u,v$ by $\varphi u,(\varphi-1)v$. It leaves the entire column matrix at every address unchanged. With the whole frame moved, every reader transports by precomposing its two column functionals with the inverse changes. A move at just the five column vertices uses the same pointwise equality but there is no such uniform inverse.

For an explicit one-copy reader let the new row bit be $x$ and column bit $y$. On the four sites in order use these coefficient vectors acting on $(a,b)$ for $a+b\varphi$,
\[
      (1,x),\qquad (2,x-1),\qquad (1,-2y),\qquad(1,-2y).
\]
With sign $(-1)^{xy}$ the first six coordinates on each side give $20I_6\otimes I_6$. The [test](../test_composition60_bridgewalk.py) builds the maps on the full 32 addresses per side and checks every output. To move with the whole frame replace the last two vectors by $(-2y-1,1)$ and $(-2y,1-2y)$. Apply the original reader to the moved five-by-six problem and 20 coefficients fail. At position $(0,0,1,1)$ the reported number is 60 instead of 20. In the other direction 19 coefficients fail, with 180 at that same position.

### Why there is no third one-copy reader for both

Keep the four entries in four separate factors of $K^{\otimes4}$ before contracting the original Walsh signs. Each output position gives a row in this sixteen-dimensional vector space. Multiplication $\pi$ of its field factors sends it to the correct rational answer, with the original scale of five per block. A reader must therefore agree with $h\pi$ on the tested span for some fixed $h\ne0$.

When the row coordinates are in $A$, the second factor is the rational unit at every contribution. Work in the three remaining factors. All physical rows belong to $\pi^{-1}(\mathbb Q)$ there, of dimension seven. The [archive](../artifacts/campaign60/bridgewalkpurchase.json) gives independent minors modulo 101. In each dimension-seven case the rows thus span that whole hyperplane. This also handles the joint request by stacking the rows of the two settings. When both sides use only $A$ in the original frame, the fourth factor is the unit too. The span then fills the corresponding three-dimensional hyperplane on two factors. The smaller ranks in the table can be checked by ordinary rational elimination on the same rows.

A linear functional agreeing on a full hyperplane must be $\lambda\circ\pi$ for some $\mathbb Q$-linear $\lambda:K\to\mathbb Q$ with $\lambda(1)=h$, since it kills the kernel of multiplication. In the two-factor case this pairing has rank two because multiplication by any nonzero input is invertible. No zero-copy reader suffices. That exclusion persists on any larger request containing the old scalar readings, and on its whole-frame transform by invertibility.

In the three-factor case, varying the first argument of $\lambda(uvw)$ produces a plane of two-by-two bilinear forms with every nonzero member invertible. A single CZ copy could span this plane only by two rank-one forms. Indeed fix the two possible column bits and sum over the row bit first. For each column bit the two column-site functionals give just one rank-one form. The plane contains no such nonzero form. The [general two-copy construction](campaign59_descent.md#retain-the-two-coefficients-at-each-site) reads the product and works in all settings. This proves the claimed prices and makes one bit of disclosure necessary and sufficient for the two whole frames when the extra CZ budget is one. The two hidden histories have the same rational answer before any coefficient choices.

### Return to a batch

On $A$ by $A$ only, one extra bit on each side can evaluate the constant coefficient of a field product. For coefficient pairs $(a,b),(c,d)$ use row values $(a,b)$ and column values $((c+d)/2,(c-d)/2)$, with the other site in each pair simply carrying the label. This works at every length because the scalar support partition remains disjoint. The zero-copy obstruction also persists. The scalar physical rows span the three-dimensional preimage of $\mathbb Q$ on two factors, which is a unital subalgebra, so multiplying by further scalar blocks preserves that span.

On $A$ by $A,5$, the analogous product with the scalar rows already fills the seven-dimensional space on three factors. All later scalar blocks preserve it by the same unit argument. A choice at one copy has become inadequate at the second, even for an observer who knows the frame. In reverse, replace those additional scalar maps by the [two-release single-block construction](campaign60_bridgewalk.md#attaining-sixteen) before multiplying. The additional factors are now rational and the old one-copy reader works unchanged. The price is in altered supports. As another control, the full original $7$ by $7$ maps have the [LIX dimension fifteen](campaign59_gocstep.md#first-recover-the-exact-space-of-possible-answers) and require two extra copies under this coefficient rule by the original four-factor flattening test.

## Integral transport for the square-root order

Now leave the fixed output restriction and demand the **entire** auxiliary table for a field product on four arguments, over an integral order. On $\mathbb Z[\sqrt5]$ put $t=1+\sqrt5=2\varphi$. Thus $t^2=2t+4$. Use the functional $\lambda(1)=1,\ \lambda(t)=0$. Its four-argument array in the basis $1,t$ has moments $(1,0,4,8,32)$ by total number of $t$ entries.

**Two copies attain multipliers two and three for the same functional.** Thus a unit is possible at every localization, and the ideal of attainable prices is the unit ideal. Whether a *single* integral restriction at two copies attains one is still open. One cannot subtract two physical submissions inside that model.

Use the [LIX multiplier-two table](campaign59_descent.md#the-same-field-a-different-order) with the generator $\sqrt5$ replaced by its negative, so that each old vector $(a,b)$ becomes $(a,a-b)$ in the displayed basis. For three, take the following lists. Write a matrix in order $00,01,10,11$. The column labels are the two-bit addresses.

| Side | 0 | 1 | 2 | 3 |
|---|---|---|---|---|
| $P$ | $(1,1,-4,-4)$ | $(0,-1,0,0)$ | $(0,0,1,2)$ | $(0,0,-5,-10)$ |
| $Q$ | $(3,3,-6,-6)$ | $(2,8,2,8)$ | $(0,-9,0,6)$ | $(-2,-2,4,4)$ |

The determinant of each matrix vanishes. Factoring through a primitive column gives the four integral site maps. Directly, the Walsh contraction with these flattened columns is
\[
 PHQ^\top=
 \begin{pmatrix}3&0&0&12\\0&12&12&24\\0&12&12&24\\12&24&24&96\end{pmatrix}.
\]
The two tables realize the corresponding multiples of **every** functional taking 1 to 1 and $t$ to an even integer. Multiplying one input by $1+kt$ changes the latter reading from zero to $4k$. Starting instead with all four arguments conjugated gives the reading two. Multiplying an input to that table by $1+k(t-2)$ then gives $2+4k$. A unit price for an odd reading is impossible at two, even with arbitrarily many copies, because the mod-two product pairing has rank two while the sign table has rank one. The replay verifies nine different functionals in both tables.

Returning each displayed matrix to the golden basis divides its two off-diagonals by two and its last entry by four. Clearing with one factor per **address pair of sites**, the multiplier-two construction needs factors $1,2$ and the multiplier-three construction $2,2$. Refactor after clearing. Actual composition with all four LIX maps gives $20I_7\otimes I_7$ and $60I_7\otimes I_7$ on the 64 addresses, respectively. The second local price does not improve the [golden integral minimum](campaign59_descent.md#why-a-multiplier-of-two-fails-at-two-copies).

## What a common unit would have to do

There are simultaneous constraints at two and three that neither displayed table needs to meet on its own.

**At two, exactly one pair must have a mixed reduction.** Write $A,B,C,D$ for the four matrix units in row-major order. If $\lambda(1)=1$ and $\lambda(t)=2s$, change to $t'=t-2s$. Put $h=1-2s,\ N=1+s-s^2$, both odd. Then $(t')^2=2ht'+4N$ and the new moments begin $1,0,4N,8hN$. In particular the matrix of the four-argument table satisfies
\[
          W\equiv M M^\top+4N V V^\top\pmod8,\qquad
          M=A+4ND,\quad V=B+C .
\]
Each pair sums to $A$ modulo two since the full sign table reduces to all ones.

If **neither** pair span contains $V$ modulo two, choose an integral linear functional on each that vanishes on all its four columns modulo two and takes odd value on $V$. Adjust its $A$ coefficient by an even amount so it kills $M$ exactly. The two lists of readings on $P,Q$ are even. Pairing either list through the Walsh table with the opposite $00$ readings shows its sum is divisible by four. Indeed the target is zero, the opposite sum is odd and replacing all signs by one changes that contraction by a multiple of four. Thus pairing the two even lists through the table gives zero modulo eight. But $W$ gives four. This is impossible.

Over $\mathbb Q$ each of the two spans has dimension three by the [LIX rank argument](campaign59_descent.md#why-a-multiplier-of-two-fails-at-two-copies). Each contains the two-dimensional image of multiplication, a plane without nonzero rank-one matrices. A primitive equation for the hyperplane of either list annihilates this image. In coordinates $(a,b,c,d)$ its reduction is one of
\[
           b+c=0,\qquad d+b+c=0,\qquad d=0 .
\]
Indeed the image is $b=c,\ d=4Na+2hb$. For either of the first two hyperplanes the three nonzero rank-one points over $\mathbb F_2$ are independent and one is $A$. To span $V$ both other types must occur. Since their counts must be even and $A$ must occur oddly, four slots cannot do it.

In the remaining case $d=0$ the nonzero rank-one points are $A,B,A+B,C,A+C$. Spanning $V$ and summing to $A$ forces exactly two from $\{B,A+B\}$ and two from $\{C,A+C\}$, with an odd number carrying $A$. Call this mixed. In particular at least one pair must be nonsymmetric, even after the common input basis change.

Both lists cannot be mixed. Put $u_x=b_x-c_x$ for the first list, all odd. Then $QHu=0$ since $b-c$ annihilates the image. All entries of $Hu$ agree modulo four. If they were two modulo four, $Q(Hu/2)=0$ would contradict $\sum Q_y=A$ modulo two. Hence $z=Hu/4$ is integral with $\sum z_y=u_0$ odd. If the second list were also mixed its $b-c$ readings would all be odd, contradicting $Qz=0$.

**At three, neither pair may repeat a projective point.** The quadratic remains irreducible modulo three. Every nonzero functional gives a plane of invertible nonzero forms as before, and the sign matrix is invertible. Thus both spans have dimension three. Each hyperplane contains four rank-one projective points, with any three independent. To see this, its defining two-by-two matrix is invertible since a rank-one equation would annihilate the product of two fixed nonzero field elements under every functional. It therefore pairs each of the four possible left lines with a distinct right line. The line through two different points contains no third rank-one point by the two independent factor pairs.

Choose an equation annihilating the image plane but independent of the hyperplane equation. Its values $u$ on $P$ vanish only on zero columns. Again $Hu$ lies in the opposite kernel. A four-column list spanning that hyperplane has its sole relation supported on one, two or four addresses, according as there is a zero, a repetition or four distinct points. If $P$ has one zero, $u$ has three nonzero entries, each a sign. Exactly one Walsh sum of those three signs vanishes modulo three, since the four sign patterns on any three positions are distinct up to simultaneous reversal. So $Hu$ has support three, impossible. With all four entries signs, $Hu$ has support one or four, never two. Hence $Q$ cannot repeat a point. Interchanging sides proves the claim.

The multiplier-three witness deliberately repeats directions. Its reduction at three cannot serve as that of a common unit. The multiplier-two witness passes the four-direction control. The local laws give concrete search conditions, not a local-to-global theorem. The next test is to start with four separate conic directions modulo three and require the unique mixed side simultaneously, then impose all rational rank-one equations and integral column products. A failure only on symmetric or repeated directions would leave exactly this gap.

Use `python -B -m composition.sixty.bridgewalkpurchase --out /tmp/bridgewalkpurchase.json`. [Return to the main study](campaign60_bridgewalk.md).
