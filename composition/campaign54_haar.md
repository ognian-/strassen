# Campaign LIV · When the address arrives after installation

[Mean on a segment](campaign54_traceprice.md) · [Centre disclosure](campaign54_shells.md) · [Harmonic installations](campaign54_harmonics.md) · [Calculations](fiftyfour/haarprices.py) · [Archive](../artifacts/campaign54/haarprices.json)

**The best hints need not be common prefixes.** In a critical dyadic model we can characterize *every* grouping of addresses that allows optimal uniform linear recovery. Requiring the guarantee on each individual cell is crucial. On sixteen cells with one advance bit and seven measurements, **12,614** of the 12,870 possible half-boards attain the best average. Only **70** attain the best worst case. The optimal fractional gain also gives the exact power of two required to implement the readback with integers.

## The measurement

Consider cells at depth $m$ in the binary interval tree. Use the orthonormal Haar expansion, with squared price one on the constant and $2^\ell$ on each squared coefficient at depth $\ell<m$. Higher levels integrate to zero on every such cell. Multiply each coefficient by the square root of its price to give the Euclidean vector $z$. The mean on cell $x$ is $a_x^Tz$. Its row has a one on the constant, then one sign per ancestor, positive for the left child and negative for the right. Thus $\|a_x\|^2=m+1$. This model reproduces logarithmic growth of squared norm with inverse cell size. It uses its own Haar cost. No identification of spaces at the critical Sobolev endpoint is assumed.

An address holder sends up to $b$ fixed binary digits in advance, $0\le b\le m$. The hint depends only on the address and partitions the cells into at most $2^b$ classes. The installation can depend on that class. All measurements are taken before learning the remaining address. Then the reader learns $x$ and estimates its mean. Charge the worst installation over the classes. The preliminary bits and the later address have separate accounts. For a required gain $d$ the squared error must be at most $m+1-d$ for every $\|z\|\le1$ and every cell.

For a span $W$ of measured vectors the gain at $x$ is $\|P_W a_x\|^2$. Projection attains it and opposite vectors along the unmeasured residual prove necessity, even allowing nonlinear reconstruction. The zero-response path gives the same lower bound for deterministic data-dependent linear measurements before the address arrives. The erasure tests below use preinstalled lists, with erased positions disclosed.

## Individual Haar coefficients

For $t=\lceil d\rceil$ take the sum $F_b(t)$ of the cheapest $t$ entries of
$$
                 1,\quad \max(1,2^{\ell-b})\quad(0\le\ell<m).
$$
The first entry is for the constant. The minimum installation is exactly $F_b(t)$. With one erased reading it is
$$
                \min(2F_b(t),F_b(t+1)),
$$
where an unavailable level has infinite price and gain zero costs zero throughout.

Indeed, choose the largest hint class and a uniform path in it. There are at least $2^{m-b}$ leaves, so an individual depth-$\ell$ node occurs with probability at most $\min(1,2^{b-\ell})$. Weight a path's readings by the displayed charges. Expected weighted cost cannot exceed the number installed. Every path needs $t$ distinct hits. For one erasure it needs either $t$ duplicated hits or at least $t+1$ distinct hits. Conversely send the first $b$ address bits and provide the indicated earliest levels everywhere in the resulting subtree, with the corresponding multiplicities. This attains each upper bound.

For $e$ erased readings and $t>0$ the exact price is
$$
 \min\left\{\sum_j F_b(k_j):\quad
 t\le k_j\le m+1,\quad \sum_j(k_j-t+1)\ge e+1\right\}.
$$
Along a path let $k_j$ count positions with at least $j$ copies. To reduce the retained positions to $t-1$ keep the $t-1$ largest multiplicities and erase all others. This costs $\sum_j(k_j-t+1)_+$. Apply the same weighted bound to each layer of copies. Conversely sort any winning list of layer sizes and install the first $k_j$ positions at layer $j$ as above. With no advance information $F_0(t)=2^{t-1}$. Since $2^{k-t}\ge k-t+1$, the exact price is $(e+1)2^{t-1}$.

At depth ten, for seven units of guaranteed gain, the physical prices are as follows.

| Advance bits | No erasure | One | Two | Five |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 64 | 128 | 192 | 384 |
| 1 | 33 | 65 | 98 | 195 |
| 3 | 11 | 19 | 30 | 57 |
| 7 | 7 | 8 | 9 | 18 |
| 10 | 7 | 8 | 9 | 18 |

## Linear observations and equality

Put $q=2^{m-b}$. Rank zero has gain zero. For $1\le r\le q$ write $r=2^h+s$, $0\le s<2^h$. Then the largest possible worst-case gain is
$$
            \boxed{g_b(r)=b+1+h+s/2^h.}
$$
This reaches $m+1$ at rank $q$. An erased measurement raises the rank purchase by exactly one for any positive requirement. Delete one measurement for the lower bound. For the upper bound install the sum as an additional measurement. The lost measurement is the sum less the others, unless it was the sum itself.

### Upper bound

Take the largest class $A$ of leaves. Let $K$ be the Gram matrix of their mean rows. For distinct leaves the inner product equals the length of the common prefix. The opposite signs at the first differing child cancel the constant. Thus
$$
 K=I+\sum_{\ell=1}^m B_\ell,\qquad
 (B_\ell)_{xy}=[x,y\text{ share their first }\ell\text{ bits}].
$$
The maximum sum of projected squared row norms over all rank-$r$ observations is the sum of the $r$ largest eigenvalues of $K$. Indeed in a singular-vector basis the squared singular values are weighted by diagonal projection entries between zero and one with sum at most $r$. Put weight on the largest first. Equivalently optimize the trace on an $r$-space of leaf functions.

Each $B_\ell$ is a union of all-ones blocks of size at most $2^{m-\ell}$, with trace $|A|$. The mean gain therefore bounds the worst gain above by
$$
              r/q+\sum_{\ell=1}^m\min(1,r2^{b-\ell})=g_b(r).
$$
If $|A|>q$, even the contribution of the identity is strictly smaller. Every optimum therefore uses equal classes.

### All optimal advice classes

For $r<q$ the optimal partitions are **exactly** arbitrary groupings of the complete subtrees with roots at depth $b+h$, with $2^h$ such subtrees per class. These full trees can be scattered in the original order. At $r=q$ every balanced partition works.

To prove necessity at smaller rank, work in one class of size $q$. At equality an optimal dimension-$r$ space of leaf functions must achieve the bound for every term separately. For $\ell\le b+h$ it contains all the restricted block indicators. For $\ell=b+h+1$ it must lie in the span of indicators of complete child blocks of size $q/2^{h+1}$, the only eigenvectors attaining the operator bound at this level. In particular every represented parent consists of one or two such children. There are $2^{h+1}$ children. These conditions suffice for the **mean** whenever the number of represented parents is at most $r$. Take their indicators and complete the space from the child indicators. Every deeper block matrix acts on this space by its largest eigenvalue.

For the worst case, no parent may occur with only one child. Its child indicator would already be retained. To see the pointwise consequence let $Q$ be projection onto the optimal leaf space. The captured Gram matrix equals $QKQ$ by the same singular-vector argument at equality. All terms up to level $b+h$ contribute exactly one to every diagonal entry. Put $L=q/2^{h+1}$. The deeper terms together with the identity act by the scalar $2L$ on the space, since $L+L/2+\cdots+1+1=2L$. At a single-child parent the corresponding diagonal of $Q$ equals $1/L$. Thus that cell gets gain $b+h+2>g_b(r)$, forcing another below the mean. Every parent must be complete.

Conversely measure one sum per chosen parent, including the constant and every sign up to the parent. This reconstructs the contribution of the first $b+h+1$ path positions on its entire subtree. For the next level take $s$ distinct Walsh characters on the $2^h$ selected parent coordinates. The characters are orthogonal with entries $\pm1$, so projection retains exactly $s/2^h$ at every parent. This attains the stated gain uniformly.

There are $\binom{2^{b+h}}{2^h}$ individually optimal classes. For the average-price test put $N=2^h$. Choosing $u$ represented parents and then the $2N-u$ parents with two children gives
$$
         \sum_{u=N}^r\binom{2^{b+h}}u\binom{u}{2N-u}2^{2u-2N}.
$$
For $m=4,b=1,r=3$ this gives 54 mean winners and six uniform winners. At $r=7$ one gets the 12,614 against 70 reported above. The [enumeration](fiftyfour/haarprices.py) checks complete classes by block counts, and also compares the numerical eigenvalue sums through depth four. The proof does not rely on a numerical rank decision.

## Exact arithmetic price of the optimal readback

Work on the normalized $z$ coordinates. Require integer linear maps at both stages and permit the entire estimated mean to be multiplied by $2^a$. The price refers to **the optimal rank-$r$ estimator**, so measure its error after undoing this scaling. Then the minimum $2^a$ is the reduced denominator of $g_b(r)$. It is one for $s=0$ and $2^h/\gcd(s,2^h)$ otherwise. The result holds also for maps integral at two.

For necessity take a largest class. Equality in the mean bound forces the exact orthogonal projection estimator at every leaf. Any further linear error in the measured space adds its squared norm to the unmeasured residual. Evaluate the projected row on the integral vector $a_x$. The result is $g_b(r)$ itself, forcing the denominator on the composed map. This argument uses linearity, even though the cost is tested on the unit ball.

For attainment partition the $2^h$ frontier positions into $g=\gcd(s,2^h)$ groups of size $L=2^h/g$. In each use $s/g$ Walsh rows of length $L$. This preserves the same diagonal gain. The transpose implements the projected contribution multiplied by $L$. Multiply the earlier parent contribution by $L$ too. A single additional sum handles an erasure with integer maps. For a reader already committed to $s>0$ separate unnormalized Walsh readings of length $2^h$, the unique linear decoder on those independent rows has coefficients $\pm1/2^h$ before scaling. Freedom to change the installed basis matters.

At $m=5,b=1,r=11$ the example in the [archive](../artifacts/campaign54/haarprices.json) uses eight scattered parents, gain $43/8$ and scale eight. The maps have 64 nonzero entries each. The erasure sum has 17. The [builder](fiftyfour/_haar.py) checks integer projections and the [replay](fiftyfour/haarprices.py) deletes every measurement in turn through depth six. These operation and scaling costs are specific to two stages with a later disclosed cell. They give a test for the [integral readback line](campaign54_wireprices.md) without assigning a tensor conversion cost to a mere dimension count.
