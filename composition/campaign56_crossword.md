# LVI · Which degree-fifteen reversals can come from the same cubic program?

[Forecast](fiftysix/changing.md) · [LV restrictions](campaign55_coflags.md#the-cubic-gap) · [Support test](fiftysix/crossword.py) · [Results](../artifacts/campaign56/crossword.json) · [Checks](../test_composition56_crossword.py)

Of 44 paired installation flags surviving LV, **six are impossible**, including two of the three with different degree-fifteen leaders at the two ends. This leaves 38 necessary candidates and all four leading words represented. The last unequal pair passes these particular common-minor tests.

## The common basis

Assume a four-coordinate cubic lift of the five signed readings on the LV seven-axis projection. Keep the two total-degree priorities $A,B$ with letter order $udylera$ and $yudlera$. In each [surviving pair](../artifacts/campaign55/coflags.json) the ordinary degrees introduced at successive steps coincide across the two orders and are all distinct. Thus the same four polynomial rows can be used. To see it, on introducing a row subtract earlier ones of strictly higher degree in descending order whenever they can eliminate that homogeneous component. Greedy pivoting for either order adds the same, new degree. Hence each earlier component to be removed is proportional to the corresponding earlier one, with a unique multiplier. A first failure would introduce an additional pivot at an old degree. Lower earlier rows cannot change the new top part. Subtract affine parts as well. This common triangular substitution preserves the cubic cap.

Except for three final rows all leaders agree. At a reversal the degree-fifteen row has to contain *both* leading words with nonzero coefficients. Equivalently, on reducing on the $A$ columns, the determinant of the minor using the $B$ columns is the common diagonal times the nonzero replacement coefficient. This matters when lower rows are multiplied. Their occurrence coefficients in the new definition are shared by both tests.

## Four exclusions by support

The first leader in both orders is $u^j y$ with $j=1$ or 2. The highest power of $u$ in that first row has coefficient a nonzero scalar times $y$ plus an affine form in **later** letters under both orders. Replace $y$ by the affine shear absorbing those letters and the constant. This is allowed in a necessary test of the definitions. It is unit triangular on monomials under both orders, so preserves **all** the recorded pivots. The $u^j$ coefficient now consists of the $y$ term alone. The normalization is needed for two exclusions. This step uses no change to the original input problem or claim about preserving its nonnegative domain.

Each new row is a linear combination of unordered pair and triple products of inputs and older rows. Expand linear terms in earlier rows recursively, stripping affine parts. At each step and in each order compute the largest of the desired leader and the repeated product leaders. Discard products above this limit. The largest participating product above the desired leader must have a second copy, so none discarded can occur. Iterate in both orders on the same formal product list until stable. Additive integer scores use radix 64, larger than every exponent through degree 45.

For the surviving products propagate only triples of total degree and exponents of $u,y$ via coordinatewise addition. At degree equal to the new row degree, the $u$ exponent cannot exceed the first priority leader's, nor the $y$ exponent the second's. Lower degrees stay unrestricted. The deliberate overestimate ignores other coefficients. If either leader is missing the transition fails. This excludes zero-based LV rows 8, 9 (last definition) and 36, 42 (third definition). In each case even the requisite degree and $u$ exponent together are absent. The unnormalized support calculation fails to exclude 8 and 9.

## A coefficient exclusion

Rows 38 and 39 have earlier degrees $2,4,8$ and leaders $uy,u^3y,u^6y^2$. Call the actual rows $P,Q,R$. For a degree-fifteen definition there is no formal product of degree exactly fifteen. The only repeated larger leader comes from $R^2,Q^2R$ at degree sixteen. Both products must occur and their degree-sixteen terms must cancel. Thus $R_8=\beta Q_4^2$ for some nonzero rational $\beta$. Every higher product and every other degree-sixteen product has zero coefficient. For the latter assertion note that the only other degree-sixteen products would need two earlier partners summing to eight or another eight, precisely the displayed possibilities.

The formal degree-eight products defining $R$ are $Q^2,P^2 Q$. Their leading words differ, so the coefficient of $P^2 Q$ must vanish. No higher product can enter $R$, since with $P,Q$ the products above eight have distinct leaders. Consequently $R-\beta Q^2$ has its degree-seven part supplied only by $PQ$ times a single input. The possible degree-fifteen part of the final row is proportional to
$$
 R_8 P_2 Q_4 I,
$$
where $I$ is linear. Its leader has at most eleven $u$ factors. Both rows require twelve under $A$, which is impossible. This is stricter than checking the available spare products or the two endpoint pivot counts separately.

The converse control uses the actual cubic identities in the [LV program test](../test_composition55_coflags.py). They admit common prefix reduction. A local control here realizes the surviving neighbouring flag $uy,u^3y,u^6y^2,u^{11}y^4$ by $P=uy$, $Q=P u^2$, $R=Q^2+P Q u$, $V=R^2-Q^2 R$. It certifies the degree and shared-coefficient step only. No claim follows that these four rows supply the readings. Further information should come from carrying the actual lower homogeneous residual through the *use* of the final row. Removing the last unequal candidate would settle a change-of-order question. It would leave the cubic minimum open.
