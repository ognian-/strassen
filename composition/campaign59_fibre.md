# LIX · What can vary at one shared exterior direction?

[Question and shapes](campaign59_directions.md) · [Local geometry](context/harmonics/metrics.md#2-why-eleven-products-give-four-exceptional-directions) · [Tests on physical products](campaign59_polar.md)

The local rotation space $K$ contains all first angular coordinates $D$ and has a real three-space $L_E$ on the second coordinate $E$. Use the coordinates in the [four-point argument](context/harmonics/metrics.md). They are independent complex basis changes on the two local input forms. Then $L_E$ lies in the symmetric two-by-two complex matrices and is totally real, meaning $L_E\cap iL_E=0$. Fixing a nonzero right input, the left forms that make a product in $K$ have real dimension at most one. The same holds with left and right exchanged. This follows either from the four lines or from symmetry and total reality.

Assume $d=1$. Rescale the exterior products to have **the same nonzero exterior image** $B$. As a function of outer inputs $a,b$ a single slot now gives two real-linear maps $U(a),V(b)\in\mathbb C^2$ of the outer four-spaces into the inner angular coordinates. In particular
\[
          B(a,b)=[U(a)V(b)^T]\pmod {L_E}.
\]
Denote by $l,r$ the left and right flattening ranks of $B$ over the reals. Write $P,Q$ for the corresponding fixed outer support spaces. The real supports of every slot contain $P,Q$ and have dimension at most $l+1,r+1$. The first support is exactly $P$ if the second has dimension at least two. Indeed when $a$ annihilates $P$, the product of $U(a)$ with **every** $V(b)$ has zero exterior image. If $U(a)$ is nonzero this restricts $V$ to a single real line. The one-dimensional error bound follows by fixing a nonzero $V(b)$ in the same argument. Interchange the sides for the other statements.

## Excluding four participants

Use the [single missing mark](campaign59_directions.md#one-direction-four-participants) $\tau$. Order the four-by-four outer bilinear matrix by output row and column, with two contraction positions in each block. Every required off-corner block is a scalar times $I_2$. The upper left block is unrestricted in the test since all projected interior products occupy that corner.

If both $l,r$ are at least two, all the other contributions are supported in $P\otimes Q$. Looking at the last two columns, the top-right and bottom-right blocks can be prescribed independently. Their possible columns span all four left coordinates. Thus $l=4$. Transpose the argument to obtain $r=4$. If just one rank is at least two, the support on the other side is fixed of dimension one, already impossible by the same test. If both are one, each slot lies in $P\otimes\text{all}+\text{all}\otimes Q$ on the outer inputs because extension on either side requires a single line on the other. Any sum there has matrix rank at most two. Prescribe both off-diagonal blocks equal to $I_2$ and the bottom-right block zero. Every completion of the remaining corner has rank four.

It remains to consider full supports. Here all $U,V$ are real isomorphisms. Two slots have the same complex wedge
\[
            \det(U(a),V(b))=\det(U'(a),V'(b))
\]
since their difference in $E$ is symmetric. Nondegeneracy forces $U'=G U$ and $V'=G V/\det G$ with a common complex invertible $G$ for that pair. For example take two values of $V$ forming a complex basis. The corresponding wedge functions are independent, hence the primed pair is also a basis. Solving for $U'$ and using the other values gives both formulas.

The difference $Gx(Gy)^T/\det G-xy^T$ lies in $L_E$ for all complex $x,y$. Replacing $x$ by $ix$ forces this difference to be zero. Thus $G$ is scalar, $\alpha I$. The actual $E$ coordinates agree even before quotient and the $D$ coordinates change by $\alpha/\bar\alpha$. The differences from one fixed slot consequently have **real span at most two**, even in the full 256 coefficients. The necessary three independent directions cannot be supplied. This completes the exclusion at four.

## Which smaller supports remain at higher participation?

In the $d=1$ case with any number of participants a saving at $q=27$ requires at least three projected directions beyond the interior products. Otherwise $r_F\ge14$ in the [partial output test](campaign59_directions.md), requiring 25 interior slots on top of at least four participants. Here $r_F$ denotes the dimension of $F$, distinct from the present right support rank.

* If just one of $l,r$ is one, with the other at least two, a whole input side separates on every slot. The [one-sided bound](context/harmonics/recursive.md#a-stronger-restriction-that-survives-arbitrary-mixing-of-outer-addresses) already excludes a saving.
* If $l,r\ge2$ and at least one is at least three, the same phase obstruction holds. Say $l\ge3$. Then the image of $U$ contains a complex line, by intersection with its multiple by $i$. If $V$ spans two complex dimensions, use the wedge argument above on complex spans. On that line the difference in $E$ vanishes by total reality. Holding a nonzero $x$ on the line fixed, the identity for every $y$ in a spanning set forces $G$ scalar. If $V$ spans one complex dimension, it fills that line over the reals. The wedge has complex rank one and every $V'$ also spans just one complex dimension, since $U'$ has full complex span. Write $V(b)=w f(b)$. The same complex linear functional of the real coordinates $f$ works in the primed expression after absorbing a scalar into $w'$. This follows by fixing any nonzero left wedge reading. As $f(b)$ ranges over $\mathbb C$, total reality again forces the full $E$ difference to vanish. Equality of simple tensors for all $a,b$ leaves only the same scalar rescaling. This last argument also applies if $l=r=2$ and exactly one of the two images spans a complex line **in both slots on the same side**, with the other image of full complex span.

Thus a surviving one-direction candidate must have $(l,r)=(1,1)$ or $(2,2)$. These statements are exclusions of specified configurations. A small support passing a dimension test is not a decoder.
