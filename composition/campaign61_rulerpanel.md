# LXI · What 36 quadratic measurements buy

[Overview](campaign61_ruler.md) · [Prediction](sixtyone/ruler.md) · [Code](sixtyone/rulerpanel.py) · [Archive](../artifacts/campaign61/rulerpanel.json) · [Independent checks](../test_composition61_rulerpanel.py)

**On eight variables there is a 37-point binary measurement list that tolerates any one erasure at the best integral multiplier, two.** Keeping the original 36 instead costs 39 positions at this multiplier. Over a field of characteristic zero both arrangements can use 37. The information lost here is specific to the requested reading lattice. It is absent from the reconstruction that already knows the ambient polynomial.

## Information given before the first question

The [sixfold derivative](campaign61_rulerframe.md) produces a nonzero scalar times $q(v)=v^t B v$ with $B$ symmetric and invertible. This section considers an arbitrary such $B$ on eight coordinates. Charge one exact scalar per chosen vector. Unless a calibration is explicitly supplied the goal is the projective form.

* Knowing $F$ and a polynomial basis of $W$ costs **zero** second variations by injectivity of multiplication on $\operatorname{Sym}^2 W$. Knowing a first kernel or all the isolated moments of the displayed rival frames does not give that polynomial.
* For exact values use $e_i$ and $e_i+e_j$ for $i<j$. This costs **36**, sharp even for deterministic adaptive queries over $\mathbb C$. Strip initial zero-vector questions. Choose an invertible form giving a nonzero answer at the first nonzero vector. After at most 35 queries a nonzero symmetric perturbation vanishes on the queried list and cannot be proportional to the chosen form. A sufficiently small multiple preserves invertibility and every answer, hence every decision of the strategy. A promise $q(e_0)=1$ removes one measurement and leaves the same kernel bound in dimension 35. A promise that $q(e_0)\ne0$ alone gives no such discount.
* An unknown **common** nonzero gain permits the same projective reconstruction. The actual scalar of $B$ is unidentifiable without an independent calibration. One known nonzero reference value of $q$ compared against the scaled reading fixes it. In the geometric experiment the nonzero derivative $D\mathcal P(g^2)$ calibrates the Hessian.
* Independently adjustable nonzero gains leave only a zero test. A finite list of such answers cannot specify a general form. Even for a deterministic countable query sequence follow the transcript giving a nonzero for every nonzero vector. The forbidden linear hyperplanes together with the singular locus cannot cover the parameter space over $\mathbb C$, by the Baire category theorem. There remain nonproportional forms. The full complex null locus does determine its irreducible quadratic equation up to scale. Over the reals every positive definite form gives the same real null set.
* One announced erasure requires **37** over $\mathbb C$ by the same dimension argument. Append the all-ones vector to the standard list. Its expansion below has no zero coefficient, so any lost reading is recoverable. For one unannounced arbitrary error, **38** suffice. Choose a second extra vector whose expansion coefficients divided by those of the first are nonzero and pairwise distinct. This avoids finitely many proper polynomial loci since the coefficient polynomials are linearly independent. Then any 36 rows are independent, and two distinct lists of true readings differ on at least three. Decode the unique list within one change. Even adaptively 37 cannot suffice. Arrange for two nonproportional forms to agree on the first 35 questions as above, including the case of only zero-vector questions. Give the first form's answer at question 36 and the second form's at question 37. Both explanations use at most one error.

## The arithmetic price of keeping 36 addresses

Now give $B$ arbitrary integer entries, ask for **all its entries**, and restrict the readings and the linear decoder to integers. The multiplier is the smallest positive $m$ such that the decoder returns $mB$. A lost address is announced before decoding and after installation. Even a perfect reading menu needs an even multiplier because every off-diagonal entry has even coefficient. Statements about arbitrary symmetric matrices remain valid on nonsingular ones by linearity and adding a large diagonal.

Let $u_i=q(e_i)$, $u_{ij}=q(e_i+e_j)$ and $s=\sum v_i$. The expansion is
$$
 q(v)=\sum_i v_i(2v_i-s)u_i+\sum_{i<j}v_i v_j u_{ij}.
$$
If an original reading disappears let $a$ be the gcd of its coefficients in the extra readings. Assume $a\ne0$. All other standard entries are there and Bézout recovers $a$ copies of the missing one. Conversely in this basis the coefficient of the lost position in any integral combination is a multiple of $a$. Some required off-diagonal entry uses that position with coefficient $\pm1/2$. Consequently **$2a$ is exact**. A zero gcd means failure even over the rationals. A lost extra has price two.

| Extras to the 36 | Worst multiplier after any one loss |
|---|---:|
|One all-ones vector|12|
|One balanced vector with four signs of each kind|4|
|Best two integer extras|4|
|Three extras in the archive|2|

Indeed at multiplier two each pair requires at least one extra odd at both positions. With two extras tag each coordinate by the extras odd there. Pairwise intersecting nonempty subsets of two elements have a common element. One extra is all odd and has even sum, so it contributes only even diagonal coefficients. To handle all the diagonals the other must now be all odd as well, impossible. The lower bound four is attained by keeping the balanced vector. For three extras take entries $0,+1,-1$. Omit positions $0,1,2$ respectively and choose the negative triples $123,456,037$. The other entries are positive. Each total is one, each coordinate is positive somewhere and each pair is covered. This is a covering problem with a separate diagonal obligation.

## A different purchase restores the unit dependencies

A third alternating difference of a quadratic is zero. For any three disjoint binary masks take the seven nonempty unions, with positive coefficients on the singles and triple, negative on the three pairs. This is a unit dependency. Use the following disjoint triples encoded by the ordinary bit mask $\sum_{i\in S}2^i$.

$$
 (1,2,4),\ (4,8,16),\ (16,32,64),\ (64,128,9),\
 (73,34,144),\ (28,33,194),\ (33,10,84).
$$

Each new dependency shares just its first mask with the current one. Choose its sign to cancel that reading. Each step removes one and adds six. The result is a unit dependency on 37 distinct binary vectors. The [archive](../artifacts/campaign61/rulerpanel.json) gives the full signed list. In the coordinates $B_{ii},2B_{ij}$ the evaluation row is $v_i,v_i v_j$. Removing the last mask gives determinant $+1$ by exact elimination. An independent fraction-free check deletes the first. The unit relation therefore gives a unimodular basis after **every** deletion. Returning to integer symmetric entries gives Smith factors $1^{[8]},2^{[28]}$ and multiplier two. Rank plus the erasure proves 37 is the least possible size.

This is a transfer from inclusion and exclusion to arithmetic measurement. Gluing dependencies can leave an index even when all coefficients are units. The final determinant is an essential check. The result improves the fixed-address bill by exactly two positions and uses no negative input coordinates.

## Return to an actual cone lattice

Use the [Fermat coordinate pencil](campaign61_collapse_pencil.md) in degree $d=4$. On its residual fourfold $Y$ take four planes by pairing coordinates in their given order and setting each first member equal to a fourth root of $-1$ times the second. Label the four roots arbitrarily but consistently. Use the triples
$$
 P_0=000,\quad P_1=111,\quad P_2=022,\quad P_3=333 .
$$
The classes $\beta=P_0-P_1$ and $\chi=P_2-P_3$ are primitive for the hyperplane class. Of the four cross-pairs only $P_0,P_2$ share a coordinate ratio, and they share exactly one. Thus they meet in one point with no common tangent direction, transversely in $Y$. Hence $(\beta,\chi)_Y=1$.

Let $C_i$ pull up on the line bundle compactification resolving cone $i$ and push to the sixfold. The four images of either primitive class sum to zero. Their sum is invariant under the fourth roots of unity on the first coordinate, so comes rationally from the finite quotient $\mathbb P^6$ and is primitive. It is zero integrally as well since the smooth hypersurface has torsion-free middle cohomology. For $i\ne j$ the intersection along $Y$ gives unit cross-pairing $(C_i\beta,C_j\chi)=1$, hence the diagonal is $-3$. Therefore on the two generated lattices the measured map has matrix $J-4I$ and the only relation is the common diagonal. Here lattices refer to the indicated generated images, without an assertion of saturation in the entire primitive lattice.

The four channels have a unit relation. A missing reading is restored by summing the other three and changing sign. Nevertheless the quotient by the diagonal has measured matrix $J_3-4I_3$ in the first three generators and probes. Its entries have gcd one, two-row minors have gcd four and its determinant has absolute value sixteen. Thus its Smith factors are $1,4,4$, and the universal multiplier is **four**. For example $C_0\beta+C_2\beta$ gives $(-2,2,-2,2)$, whereas the two lifts with coefficients $1,-1$ at the same two positions give $(-4,0,4,0)$. A particular visible scale two does not give a universal inverse at two.

**Independent product control.** Take three unknown integer symmetric matrices in this quotient basis. Measure them by the cone matrix on the first index and quadratic evaluations on the second. This is a tensor product of the two integer experiments, with no assumption that mixed periods on a single variety supply those readings. Keep three independent cone probes and lose one whole quadratic address. The largest Smith factors multiply, since each factor divides its own last one and the Kronecker product of the two Smith reductions remains unimodular on each side. The retained all-ones repair costs $4\cdot12=48$ in the worst case. The redesigned 37 give $4\cdot2=8$. Alternatively keep all four cone probes and the original 36 quadratic readings. After any one **scalar** loss repair from the cone relation, giving multiplier eight again. This last design spends 144 scalars and does not promise to repair a whole lost quadratic address. Separate the reset of a single sensor from deleting all the responses to one question.
