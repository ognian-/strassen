# LXV · An exact unit golden price and the cost of sharing a lost mark

[Predictions](campaign65_calibrations.md) · [Earlier approximation and signed marks](campaign64_calibrationsgold.md) · [Code](sixtyfive/calibrationsgold.py) · [Words, colors and conflict counts](../artifacts/campaign65/calibrationsgold.json)

## Three integral identities at the prescribed normal

Write $a=(1,0),b=(0,1),p=a+b,n=a-b$, with juxtaposition of **letters** denoting the ordered tensor product. Let $A,B$ be the two coefficients of the product of four inputs in the $1,\varphi$ basis, $\varphi^2=1+\varphi$. Set $C_0=aaaa=e_{0000}$, the exact normal used in the approximation test. On $\ker B\cap\ker C_0$, **exactly five integral terms suffice at one and at every positive odd multiplier**. All factor entries for the unit answer belong to $0,\pm1$. In fact
$$
\begin{aligned}
 A-C_0&=-aabn+bban+bppb+pbpb+ppba,\\
 B+C_0&=-aabb-bbaa+bbpp+ppbb+pppp,\\
 A-B-C_0&=-bbba-aabn-aban-baan-pppb.
\end{aligned}
$$
Check the sixteen coordinates by the coefficient lists $(1,0,1,1,2)$ and $(0,1,1,2,3)$ in order of increasing word weight. The last identity uses a different signed choice from the first. The three identities were obtained by matching binary sums with two and three terms, then lifting the signs on individual factors.

The unit lift extends to many **specified simple normals**, with explicit control of the multiplier. Let
$$
 C=\bigotimes_{i=1}^4(s_i,t_i),\qquad \gcd(s_i,t_i)=1,\qquad
 \prod_i(s_i+t_i\varphi)=u+v\varphi .
$$
For **any prescribed odd $h>0$ divisible by at least one of $u,v,u-v$** the price is exactly five. Omit zero divisors from this list of integer multipliers. Indeed feed multiplication by $s_i+t_i\varphi$ to input $i$ of each identity. It sends $a$ to $(s_i,t_i)$, and the two answers to $uA+vB$ and $vA+(u+v)B$. Change sign or multiply a factor as needed. At least one of $u,v$ is odd because the product is nonzero modulo two in the field of four elements.

In particular, choose the first three factors with primitive product $j+k\varphi$. Every solution of $js_4+kt_4=1$ gives an exact unit request. For a balanced sequence take two factors each with multipliers $\varphi^m$ and $\varphi^{-m}$. Their product is one, although **each of the four factors grows** at order $\varphi^m$ for $m$ positive tending to infinity. The maximum factor entry needed for a unit five-term solution has this same order. For the lower bound divide $C$ by $\varphi^{4m}$, using field multiplication only to define its separate integer factor coordinates. The normalized factors converge up to sign to nonzero directions by the Fibonacci recurrence, so the resulting simple tensor stays a positive distance from the line of $B$ of flattening rank two. Every solution has form $A+xB+yC$, with $y$ a nonzero integer as proved below. Its largest entry is therefore $\Omega(\varphi^{4m})$. This is an exact realization of the [earlier height law](campaign64_calibrationsgold.md#approximate-a-direction-and-enforce-the-primitive-lattice) with specified, primitive normals.

**Lower bound.** At every prime $C$ is nonzero simple and $B$ has flattening rank two, already on a two-by-two slice with determinant $-1$. Thus the pair spans a saturated lattice, and equality of integral readings on the common kernel is equivalent to an integral correction by $B,C$. Modulo two the four multiplier substitutions are individually invertible. Apply their inverses. A putative four-term solution now gives one of $A,B,A+B$ with or without $C_0$ added. None is a sum of four simple tensors. For an explicit small check use the 81 products from $a,b,p$ and zero. Form every sum of two, then check whether its translate by each target ever meets this same set. The six target masks, with the first site least significant within a word, are in the [receipt](../artifacts/campaign65/calibrationsgold.json). The same test extended by one dyad, or [the full-space obstruction](campaign61_calibrationswords.md#when-six-returns), excludes $y=0$ at five terms.

This returns a limitation to the idea of interpolating the identities. Five summands linear in the two requested coefficients cannot realize **both** $A$ and $B$ modulo $C_0$ as simple sums on the whole pencil. The two necessary odd correction coefficients would add to an even one, forcing a five-term full-space solution of $A+B$ modulo two. The three formulas must allow a change of representation. We have no general answer at one when none of the three integer multipliers is a unit.

## One advance bit on physically separated or shared registers

Use [the signed pentagon experiment](campaign64_calibrationsgold.md#the-first-ordered-difference-survives-a-lost-register), with independent placements and the same calibrated embedding. Each first variation reads one of the twenty response matrices on one actual placement. Exterior signs and the ten physical lifts within a matrix remain unqueried. Preselect four addresses per copy. Supply a message about the placements **before** the loss, read after one row or column register has gone missing. Require the full first-order matrix for each copy. The panels themselves are fixed independently of the message. An announced missing answer identifies its attempted address. This is the [preferred-braid conflict test](campaign64_guards.md#a-single-bit-for-the-preferred-braid-in-arbitrary-surroundings) on another observation language.

* For any number $m\ge1$ of physically separate placements with **one loss in all**, exactly one advance bit suffices.
* For $m$ placements on the **same five row and five column labels**, one shared loss, the minimum number of advance bits is exactly $\lceil4m/5\rceil$. In particular two placements require two bits. Four purchases per copy plus one bit fail even if the two fixed panels can differ.
* At two placements, permitting a fifth purchase on just one restores the one-bit service. With no bit both need five. These last statements use the fixed-panel requirement. If addresses can depend on previous responses, four per placement suffice without advance information by LXIV.

For one copy omit the last diagonal address and read $00,11,22,33$. The intact panel determines the matrix. Join two histories if they agree at every position surviving some single register loss. This graph is bipartite. The [calculation](sixtyfive/calibrationsgold.py) evaluates the actual 200 placements, keeps all twenty response matrices and stores a binary color for each, with every conflict edge. No knowledge of the erased symbol is used. Thus one color bit resolves every loss. With physically disjoint copies send the XOR of all colors. All intact panels determine their matrices and colors, giving the missing color by subtraction. This is a genuine reuse of one bit, independent of which copy is lost. No bit fails already on any single copy by LXIV.

For shared labels divide the copies into fives. In each five use the diagonal except for a different omitted index in each copy. Index translations preserve the coloring rule by transporting the response matrix. One copy always stays intact. Four XORs of the five colors against the first determine all colors from any single known one. In the last incomplete group send each color directly. This spends $m-\lfloor m/5\rfloor$ bits.

For a matching lower bound let $L_{iv}$ be the largest number of matrices on copy $i$ indistinguishable after the loss of register $v$, for each of the ten row or column losses. A fixed panel of four always satisfies
$$
                      \prod_v L_{iv}\ \ge\ 256 .
$$
To verify this finite inequality translate one address to zero. Test the $\binom{24}3$ remaining choices on the twenty cyclic words of LXIV. Group by surviving strings separately for each loss and multiply the ten maximum multiplicities. Repeated addresses can only make the product larger since replacing a repetition by a fresh address refines every partition. For each fixed $v$ take independently a largest fiber on every copy. The advance message must distinguish their entire product. Some $v$ has product at least $256^{m/10}$, giving the claimed bit lower bound. Giving the whole identity of that loss beforehand to the **reader** would not weaken it.

In reverse, the operation on the [gallery](campaign64_guards.md) is not determined by the number of observable classes. What matters for composing two one-bit tests is the co-occurrence of ambiguities under the **same** future. Here the separated conflict graph permits parity because the two ambiguities cannot occur together. On shared labels the product-fiber bound excludes that transfer, and rotating the omitted address gives a smaller bill than storing every separate bit once there are five copies.
