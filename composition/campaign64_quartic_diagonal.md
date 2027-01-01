# Arbitrary diagonal quadrics on the Fermat quartic sixfold

[Study](campaign64_quartic.md) · [Earlier positive branches](campaign62_quartic_rows.md) · [Local calculation](campaign61_collapse_weights.md) · [Other quadrics](campaign64_quartic_quadric.md)

The positivity and the two privileged coordinates of the old inverse test can both be removed. This includes arbitrary nonzero complex coefficients, zero coefficients, a node set meeting every coordinate hyperplane, and simultaneous omissions of different cardinalities. The largest primitive rational Hodge rank of a single **irreducible diagonal quadric** is 183. The split diagonal section can reach 282.

## A matching rule

Take the proper section $Q=\sum_{i\in A}a_i x_i^2$ on $X:\sum x_i^4=0$, where $A$ consists precisely of the $t$ nonzero coefficients. Write $b_i=a_i^2$. Group the indices by $b_i$ **up to sign**. For a subset $T\subset A$ retain it exactly when

1. each group meets $T$ in an even number $2n_g$ of sites, and
2. the following *signed complex equality* holds.
$$
                     2\sum_{i\in A\setminus T} b_i+\sum_{i\in T}b_i=0.       \tag{1}
$$

Match the $2n_g$ sites within each group by any noncrossing perfect matching in that group's own order. A basis of the complexified primitive rational Hodge support consists of
$$
     \prod_{i\in A\setminus T} x_i
       \prod_{(j,k)\ \mathrm{matched}}(a_j x_j^2-a_k x_k^2)
       \ \cdot M,
$$
where $M$ ranges over every truncated monomial of degree $8-t$ in the other $8-t$ variables, with each exponent at most two. Thus the rank is
$$
             C(8-t,0)\sum_{\text{retained }T}
                        \prod_g \frac{\binom{2n_g}{n_g}}{n_g+1},
              \qquad C(s,d)=[x^d]\,(x^{-1}+1+x)^s.
$$
These are coordinates on the complexification. They need no rationality of the individual $a_i$. Even the support directions on a pair with opposite $b$'s can be made from actual binary planes.

## A quick obstruction before counting any nodes

Let $P$ denote the middle residue polynomial in the Jacobian box. The first period test in $F+QG$ with arbitrary quadratic $G$ gives $QP=0$ in the box. Indeed $G$ times the degree-four pole-three numerators spans the entire complementary degree six. By the [Betti conjugation rule](campaign62_quartic_linear.md#two-period-tests) also $\sum \bar a_i L_i^2 P=0$, with $L_i$ lowering a positive exponent by one. On an active site $E_i^2$ and $L_i^2$ pair the exponents 0 and 2, killing exponent 1. Commuting the two tests gives the sum of the diagonal weights $e_i-1$ with coefficients $|a_i|^2$. Repeated brackets separate the different nonzero magnitudes by Vandermonde inversion, first on the raising operators and then on the diagonals. In particular every term of $P$ has total active degree $t$. Write $T$ for the active sites with exponents 0 or 2. They split evenly between those exponents. The other active exponents equal one.

There is a direct period explanation of (1). In the second variation test use a degree-eight monomial $W=x^{2\mathbf1-e}$, obtained by polarizing the two quadratic multipliers and varying the pole-three numerator. Reduce $Q^2W$ at pole five. A fourth power $x_j^4$ added to $W$ reduces with coefficient proportional to $3-e_j$. The cross term $2x_i^2 x_j^2$ can contribute at pole four only when $e_i=0,e_j=2$ or vice versa. A third power kills the term, two overflows reduce beyond the middle type, and with no overflow the character is of the wrong type. These are the same [one-step pole reductions](campaign62_quartic_linear.md#two-period-tests) as before. Hence
$$
          0=\sum_j (3-e_j)a_j^2P_e+
             2\sum_{e_i=0,e_j=2}a_i a_jP_{e^{ij}},
$$
where the second index vector swaps the two powers. For each active $i$ with $e_i=0$, the first test at the exponent raised there by two gives $\sum_{e_j=2}a_jP_{e^{ij}}=-a_i P_e$. Substitution gives (1) on every nonzero coefficient.

## Why inactive variables may be removed

Here and below the key use of support is that **all** loops of the family through a fixed base must fix the given marking. We detail this reduction because a count of the isolated singularities alone would omit the whole inactive coordinate stratum. For $t=8$ simply use the full sixfold. At $t=1$ the coordinate section is smooth and sees no primitive vector. At $t=2$ the equation is binary. Its two linear factors can contribute only if $b_1+b_2=0$ on those two sites, by the hyperplane classification. In that case the two opposite cone phases give precisely the unmatched product and the single paired difference, as claimed.

Suppose $3\le t\le7$. Vary the active quartic $F_A$ through $F_A+QG$ with $G$ a quadratic in active variables alone. Put $B=A^c$, write $Y_A,Y_B$ for the projective quartics in the two separate sets, and put
$$
             \widehat Y_A:\ F_A(u)+z^4=0,\qquad
             \widehat Y_B:\ F_B(v)-w^4=0 .
$$
Use the smooth parameter open containing the Fermat point. The smoothness tests on $F_A$ and on its suspension coincide by the gradient, including for the total sixfold with fixed remaining terms. The two covers give a generically finite map to $X$ by $[wu:zv]$. Blowing up $(z=w=0)$ in the product resolves it. Indeed $u,v$ are nonzero and the ratio of the two vanishing coordinates specifies the limiting point. At a general point of $X$ the fourth root of the common nonzero value determines the preimages, so pullback is injective rationally by the degree formula. This is the [Shioda–Katsura comparison](https://projecteuclid.org/journals/tohoku-mathematical-journal/volume-31/issue-1/On-Fermat-varieties/10.2748/tmj/1178229881.pdf) in these coordinates.

Use the product and blowup cohomology decompositions, natural over this parameter open. At the Fermat point keep the individual fourth-root characters on the inactive sites and the common fourth-root rotation on the active sites. The latter acts on the marking by $i^{2t}$ by the first test, and on the source by the inverse rotation of $z$. The following describes the only contributing slots.

* If $t$ is even, the rotation is trivial on the marking. On the cover product the invariant part for both deck groups is the cohomology of a product of projective spaces, ambient only. The simultaneous rotation of both covering coordinates fixes the map, so both invariances are required. The inactive characters are nonzero at every site, excluding the ambient terms. Thus only the exceptional summand, $H^4(Y_A\times Y_B)(-1)$, can contribute. It uses the two middle primitive groups by the individual nonzero characters at the Fermat point. The inactive exponents have sum $8-t$ in residue notation, giving one line for each of the $C(8-t,0)$ possible assignments. For a zero-dimensional quartic take the reduced part.
* If $t$ is odd, the rotation acts by $-1$ and the exceptional summand cannot contribute. Both cover factors have covering-coordinate character 2 modulo four. Thus they use their middle primitive groups by weak Lefschetz. Again there is one inactive line per indicated monomial. If $|B|=1$, the covering set consists of four points, the blowup center is empty and one uses its order-two character. This is equivalently the original one-inactive-variable equation.

By invariance on the entire parameter open each active coefficient in this injection is fixed by all the active monodromy. It must therefore be supported on the active section $Q=0$ in $Y_A$ for even $t$ and in $\widehat Y_A$ for odd $t$. For even $t$ this is [support as the fixed part](campaign61_invariant.md#support-is-the-fixed-part). For odd $t$ use that proof with multipliers in the active variables only. On the complement of $Q=0$ at least one active variable is nonzero, so the evaluation is still surjective and the incidence is still an affine bundle there. The same compactification and lowest-weight argument therefore applies. We only use this step for an upper bound. In all cases the active variety now has even dimension $n$, with $n=t-2$ for even $t$ and $n=t-1$ for odd $t$. In the latter case the only extra variable is $z$ with character two.

## Local rows without a privileged active coordinate

The active quadric ambient $Q=0$ is smooth at the entire active section. In the odd case its sole vertex is off the quartic. In this ambient, the section has isolated singular points. The gradient equations give nonempty active sets $I$ with $\sum_{i\in I} b_i=0$, and coordinates
$$
                        x_i^2=a_i\ (i\in I),\qquad x_j=0\ (j\notin I).
$$
The extra coordinate, when present, is zero. At each point the local expression has $n$ ordinary squares in the even case. In the odd case it has $n-1$ squares and one fourth power. Indeed on the nonzero coordinates the square map is étale and the tangent quadric comparison is Morse on the projective chart. Missing active variables have nonzero quadratic coefficients from the Lagrange multiplier, and the extra fourth power is separated. Perturb the quartic by $\delta\sum_i c_i x_i^4$ on the active sites, choosing $c_i$ with nonzero evaluation on every singular point. This gives a common transverse smoothing preserving the individual signs and the extra fourth-root action. The section lies in the smooth part of the quadric ambient, and the perturbed quartic stays smooth. Specialization to the original quartic therefore respects the marked image of the section there. Ambient primitive support is bounded by the local relation space by [the specialization sequence](campaign61_collapse_weights.md#the-exact-sequence-and-the-local-characters). The same proof applies to this dimension with middle index $n$, where a smooth section supplies only ambient image.

Take the active sign character $T$ and let $J=A\setminus I$. A local slot occurs precisely when $J\subseteq T$. Indeed a reflection of a missing ordinary square reverses the local sphere, and the other signs act freely up to simultaneous reflection. On the extra quartic variable retain the character two, with multiplicity one and trivial action of the half turn. The sum of the local normalized exponents is $n/2$, also when that quartic variable is present. Use the [leading tube test](campaign61_collapse_weights.md#a-residue-obstruction-for-each-level) with pole $n/2$ along the quartic on the quadric ambient. Removing its vertex in the odd case does not change any tube around this compact section. The numerator degree by adjunction is $n$. Use one variable on each active site outside $T$, and one $z$ when present. This leaves degree $|T|-2$ for active squares. The simple-pole leading power is $n/2-1$, so differentiation leaves the required evaluation with nonzero column factors. Thus relations annihilate the homogeneous degree $|T|/2-1$ moments in the active bits $\mathbf1_I$ after dividing the squares by their nonzero $a_i$.

When $T\ne A$ one bit outside $T$ is always one, so all lower moments are included. When $T=A$, allow the **virtual empty active set** and impose all moments including the constant. This does not change the dimension of the kernel for $|T|\ge4$. Each nonconstant square-free moment of degree at most the budget can be made homogeneous by repeating one of its factors. Its value at the virtual point is zero. The new coefficient is then uniquely determined by the constant equation. This supplies the missing homogenization at the all-site character. At $T=\varnothing$ there is no moment budget and only $J=\varnothing$ can occur, giving exactly the upper bound in (1).

## Turning complex cancellations into an antichain

Choose a real linear functional on $\mathbf C$ nonzero on every $b_i$. On the variable sites $T$ complement the indicator of membership in $I$ exactly where this functional is negative on $b_i$. In the resulting bits the sum condition is one complex weighted sum with all weights having strictly positive image under the functional. Its solutions are an antichain. The set of tested polynomials of degree at most $|T|/2-1$ is unchanged by these complements, including the treatment of the virtual point. Any solution with fewer than half the bits set is isolated by its containment indicator. If more than half are set use the complementary avoidance indicator. These sites therefore carry no relation coefficient.

The remaining relation is killed by deletion at the halfway layer. In each row of that matrix the possible one-site completions have **exactly the same complex weight**. We may impose deletion separately for each equal oriented weight, that is, each group of $b_i$ up to sign. By the [up-down identity](campaign61_collapse_weights.md#a-residue-obstruction-for-each-level) only the equal half split in every group survives. Its dimension is the product of the Catalan numbers. Untoggling the half split gives $\sum_{i\in I\cap T}b_i=\tfrac12\sum_{i\in T}b_i$, hence (1). This proves the claimed upper bound.

## Physical attainment

For equal $b_j,b_k$ in a pair, their coefficients satisfy $a_k/a_j=\pm1$. Use $x_j^2+(a_k/a_j)x_k^2$ and a multiple of $x_jx_k$ whose square coefficient is $-2a_k/a_j$ as the two new quadratic coordinates. Their squares sum to $x_j^4+x_k^4$. On unmatched active sites use $x_i^2$. Keep inactive variables unchanged. For opposite $b$'s first set the corresponding pairs aside. They contribute zero to (1). On the remaining active sites (1) makes the coefficient normal null after this quadratic change. The target has the squares of all new quadratic variables and the original inactive fourth powers. Its complement of the tangent hyperplane is an affine space modulo a finite scaling group by solving for the conjugate null coordinate. The map is finite and is the quotient by independent changes of signs or signed interchanges on the pairs, as in [the weighted construction](campaign61_collapse_weights.md#geometric-lower-bound-by-a-change-of-coordinates). Pullback of invariant residue classes gives precisely the displayed numerators from the Jacobian on the new coordinates. In particular all inactive monomials of the required degree occur. Equivalently take invariants under the finite deck actions, retaining the volume sign in each interchange.

Reinsert an opposite pair $j,k$ using the two roots of $\lambda^2=-a_k/a_j$, for which $\lambda^4=-1$. Both give cones on the transverse smaller Fermat variety. Their sum in the binary residue coordinates gives $x_j^2+\lambda^2 x_k^2$ up to a nonzero scalar. Join to the already supported classes in the other variables. The section equation vanishes on the whole join since each summand vanishes separately. The binary residue formula follows directly by applying the [plane formula](campaign62_quartic.md#why-the-whole-hodge-space-is-available-to-the-tests) on a spanning set of matching planes of the smaller Fermat variety, or the degree-zero differences of points at the last binary factor. The join is induced by a projective line bundle and proper pushforward, so it preserves support also for homology classes. The ambient part maps to the ambient part. If no active sites remain, use any required inactive monomial by the same plane span. If there are no remaining sites at all, the matching plane formula itself implements the product.

Different choices of $T$ have disjoint monomials. Within each group the noncrossing products are independent by ordering monomials by their first endpoints, exactly as for [the earlier deletion kernels](campaign62_quartic_rows.md). This completes the proof.

## A sharp extremum

For $t\ge3$ let $M_j=\sum_k\binom j{2k}\mathrm{Cat}_k$. These are the Motzkin numbers. Ignoring (1) gives at most $\prod_g M_{|g|}$ on the active sites. With several groups this is at most $M_{t-1}$, since the finite list for sizes one through eight is $1,2,4,9,21,51,127,323$ and the adjacent ratios are nondecreasing. With one group set the common value to one up to sign, and let $p$ of the $b_i$ be positive. If $T$ contains $l$ positives and $m$ negatives then require $l-m=2(2p-t)$. Thus the exact one-group maximum is given by the finite sum
$$
     C(8-t,0)\max_p\ \sum_{l-m=2(2p-t)}
         \binom p l\binom{t-p}m\mathrm{Cat}_{(l+m)/2}.
$$
The maximum over all $t\ge3$ is **183**, attained only at eight sites with four signs of each kind up to the common scaling. Its five terms are $1,16,72,80,14$. For example take $\sum_{j<4} x_j^2+i\sum_{j\ge4}x_j^2$. The rank is reached with several different sizes of simultaneous omission. A count of nodes on one layer would not give this answer. Each irreducible diagonal purchase therefore supplies at most 183 directions. Six supply at most 1098. Seven are necessary even if all equations are bought after their coefficients may be optimized jointly.

## Seven would force a Hadamard matrix

In fact seven irreducible diagonal equations **cannot** suffice. Consider only the words with six nonzero letters. For each of the 28 choices of the two zero sites there are twenty words. A single irreducible diagonal equation contributes at most 80 dimensions to the resulting 560. Equality requires the four-plus four-minus case at full activity.

Here are bounds verifying the last statement. If $|T|=j$ active exponents are different from one, the number of six-letter completions for every active matching is
$$
       \binom{8-t}{6-j}\binom{6-j}{(6-j)/2},
$$
using zero outside the binomial range. Multiply this by at most $\binom t j\mathrm{Cat}_{j/2}$ and sum. For $t=4,5,6,7$ these bounds are respectively $60,60,65,35$. For $t=3$ only one pair can contribute. Its two $b$'s must be equal, and the third their common negative. The bound is 30. For $t=8$ with several groups merge the groups into two of sizes $a,8-a$ to obtain an upper bound, since this only enlarges the span of matchings. The four bounds for $a=1,2,3,4$ are obtained by summing the products of the two binomial Catalan counts over the even selections totaling six. They are $35,35,30,24$. For one group use (1). Unless $p=4$, at most fifteen matching directions occur. At $p=4$ the two zero sites must have **opposite signs**. This gives five contributions for each of sixteen separated pairs.

Suppose seven suffice. Encode their signs $\operatorname{sgn}(b_i)$ after normalizing each common magnitude to one, so $b_i=\pm1$. Each pair of sites must be separated in at least four rows to see all twenty directions. The total is $7\cdot16=4\cdot28$, forcing equality everywhere. Adjoin the constant positive row. The columns now have squared length eight and pairwise product zero. Thus this is a Hadamard matrix, including orthogonality of its rows.

Up to naming rows and columns and negating rows we can label the sites by $\mathbf F_2^3$ and the seven rows by its distinct nonzero linear forms. For a proof, normalize one column positive. The seven triples of remaining positive sites in the seven rows meet pairwise in a single site and exhaust all pairs on seven sites. They form the Fano plane. To see the labels directly, select three noncollinear sites $u,v,w$ as coordinate vectors. Name the third sites on their three joining lines by the pair sums. The last site is the triple sum. Uniqueness of the line on each pair forces all other triples to sum to zero. The classes in any row are then the kernel of a nonzero form and its complement.

## The additional coefficient test has no solution

Write the actual coefficients of row $a$ as $(-1)^{s_a(x)} i^{a(x)}$ after row scaling. Here $x$ is one of the eight sites, and the signs $s_a$ are arbitrary binary functions. For any two different rows $a,b$ partition the sites into the four cells $00,01,10,11$ of $(a(x),b(x))$, two sites per cell. Write $r_x$ for the ratio of their actual coefficients. In cells $00,11$ it is $\pm1$ and in $01,10$ it is $\pm i$.

For a sector on sites $T$ any common pairing of those sites by equal ratios supplies the **same** nonzero matching product to both rows up to a scalar, provided that each row is balanced on $T$. Crossing products are allowed in this argument. They lie in the same span by the determinant identity on four letters, or by the direct construction. The overlap is impossible in every six-letter sector where both rows contribute, since all four contributors are needed at full rank. It is also impossible on a four-site sector $T$ which is balanced for both rows and is not an affine plane. Indeed on a nonplane four-set exactly three of the seven forms are balanced. Translate one site to zero, then the other three are a basis and exactly three forms take value one on precisely two of them. The three contributors of dimension two are all needed in this six-dimensional sector.

Call a ratio group the four real sites or the four imaginary sites. Say the group is odd when each of its two values occurs oddly often. Otherwise both counts are even.

* If the imaginary group is even, no value at a site of $00$ can coincide with a value at a site of $11$. Otherwise leave that pair and the four imaginary sites, omitting the other $00$ and $11$ sites. The six remaining sites pair with equal ratios. Thus both real cells are constant with opposite values. The converse with real and imaginary exchanged follows by the same argument.
* If both groups are odd, exactly one cell in each group is constant and the other contains both signs. Choose one site in each cell so that the ratios agree within each group. There is free choice in each constant cell. Switching the choice in just one changes the sum in $\mathbf F_2^3$ by the nonzero common kernel vector of $a,b$, so one choice has nonzero sum and is not an affine plane. This gives the forbidden four-site overlap.

It follows that both pairs of cells must be constant with opposite values. For the real cells this makes $s_a+s_b$ take different values. In the imaginary cells the powers of $i$ in the ratios were already opposite, so $s_a+s_b$ takes the same value there. As a function on the two bits its square-free expansion over $\mathbf F_2$ therefore has the form
$$
                s_a+s_b=c+d\,a+e\,b+ab .
$$
Choose three independent forms $a,b,c'$ and sum the identities on their three pairs. The left side vanishes. The right side contains $ab+ac'+bc'$ with no other quadratic terms, impossible on a full Boolean cube. This excludes every seven.

The [quadratic ledger](../artifacts/campaign64/quartic_quadric.json) certifies an upper bound **twelve**. In [CODES](sixtyfour/quartic_quadric.py) replace $4$ by $i$ and $-4$ by $-i$ in each coefficient vector. On each of the 128 even subsets the matching rows have full rank at $i=4$ modulo seventeen. The independent sector dimensions sum to 1107. Thus the current installation price in this irreducible diagonal family lies in **8–12**. The first possible dimension equality fails by a simultaneous sign condition on just three rows. Forgetting the signs would have admitted the underlying Hadamard design.

For discovery, deletion from a first fifteen-row solution followed by local changes of signs and cuts gave the twelve used here. Both that procedure and a separate trial seeded by the seven Hadamard cuts stopped with residual deficiencies at eleven. These searches provide no further lower bound.
