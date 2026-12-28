# A precision plateau can conceal the first incompatible lift

[First returns](campaign56_returnlayers.md) · [Registered questions](fiftysix/return_extension.md) · [Panel](fiftysix/chaincost.py) · [Data](../artifacts/campaign56/chaincost.json) · [Tests](../test_composition56_chaincost.py)

At times $1,p,\ldots,p^h$ prescribe the same value $p^{h-1}$ at the origin and zero on every other layer, with $p$ prime and $h\ge2$. Every proper subfamily lifts to one integral polynomial. Any test at precisions 1 through $h-1$ sees the zero tuple. At precision $h$ the tuple is incompatible, by one unit of local length. This delay is unbounded even though every nonidentity pair of layers meets over the same residue characteristic and the integer Bézout fee is $p$ for each pair.

## What is actually being filtered?

Write $f_i=\Phi_{p^i}$, $d_i=\deg f_i$, $D_i=\mathbb Z[t]/f_i$, with $f_0=t-1$. Put $B=\bigoplus D_i$ and let $L$ be the image of the simultaneous reduction map on integral polynomials. Here a reading is one coefficient of the canonical remainder in the power basis. The complete defect group $Q=B/L$ is a classical example of [integral cyclotomic splitting](https://arxiv.org/abs/1401.7696). The following direct diagonalization tracks the projections needed for the loss experiment.

Use the domain basis
\[
 t^r\prod_{j>i}f_j,\qquad 0\le r<d_i .
\]
These monic elements have exactly the degrees $0,\ldots,p^h-1$. In block $k>i$ their image vanishes. For $k\le i$, each factor $f_j$ evaluates to $p$, since $t^{p^{j-1}}=1$ there. Thus the matrix is $U\,\mathrm{diag}(p^{h-i}I_{d_i})$ with $U$ block upper triangular, identity on the diagonal, and above it the maps reducing the chosen representatives from block $i$ to $k$. They need not be ring homomorphisms on the quotients. The inverse of $U$ preserves every initial sequence of blocks.

If the lower blocks $0,\ldots,s-1$ are discarded, this gives the exact base-$p$ length of the defect visible at precision $a$:
\[
  \ell_s(a)=\sum_{i=s}^h d_i\min(a,h-i).
\]
Its increment from $a$ to $a+1$ is the sum of $d_i$ over $s\le i<h-a$. A first equality suffices to stop **for this whole group**. The first plateau starts at $h-s$, one level earlier after deleting the origin. At $s=0$ the increments are $p^{h-1},p^{h-2},\ldots,1$. Pairwise consistency checks only the first of these increments. Indeed modulo $p$ the reductions are restrictions between powers of $t-1$. All smaller blocks have to agree with the largest, and these agreements suffice for every pair because each pair quotient is already killed by $p$.

Now apply exactly the same projections to the prescribed tuple. Its sole diagonal coordinate is $p^{h-1}$ in the first block. The length of **its image** is zero until level $h$, then one. Forgetting the origin annihilates it at all levels. Omitting another layer admits an explicit interpolant, the product of the other positive-index polynomials. For example $h=3,p=2$ gives full defect lengths $0,4,6,7,7$, while the marked subgroup has lengths $0,0,0,1,1$. The distinction is the same one that makes an incoming arrow relevant in the [planar comparison](campaign56_plateaux.md). These are ordinary integral modules.

## Price of a scalar erasure

Fix precision $h$. A legal complete record is in the image of $L$ modulo $N=p^h$. One of its $N$ scalar entries is overwritten by zero, whether or not its previous value was zero. In the first model the date and coefficient index are disclosed. In the second the location itself is lost. Count the largest possible number of **distinct original legal records** giving one observation. This is the minimum alphabet size of side information when repair is bought after the damage is known to the encoder. Reconstructing the damage event itself is a different task.

For a missing position in block $i$, the order in $Q$ of the corresponding coordinate unit is $p^{e_i}$, where $e_0=h$ and $e_i=h-i+1$ for $i>0$. To see this, the rational coefficient vector lifting the unit $t^r$ on layer $i$ is supported at the indices congruent to $r$ modulo $p^{i-1}$ for $i>0$. Its entry at $j$ is
\[
 \frac{p^{i-1}}{N}\left(p\,\mathbf1_{j\equiv r\bmod p^i}
                   -\mathbf1_{j\equiv r\bmod p^{i-1}}\right).
\]
For $i=0$ the entries are all $1/N$. Indeed the uniform sum over the positions in a congruence class, divided by its size, evaluates at a root to $t^r$ when its order divides the class modulus and to zero otherwise. Taking successive differences proves the formula. Its denominator is exact. Consequently a disclosed position has $p^{h-e_i}$ completions for every possible damaged record. The largest disclosed price is $p^{h-1}$.

For undisclosed loss the sharp price is
\[
 \boxed{1+\sum_{i=1}^{h} d_i(p^{i-1}-1).}
\]
A legal observation has only the unchanged possibility and the nonzero choices on each zero entry. The all-zero observation attains the display. To exclude a larger fibre over an illegal observation consider its nonzero syndrome in $Q$, identified by the rational coefficient vector modulo integers. Every candidate correction generates a cyclic group containing that syndrome. Their order-$p$ subgroups must coincide. The supports of those order-$p$ elements in the displayed formula fix $i$ and $r\bmod p^{i-1}$, except for the common full support at $i=0,1$. Thus there are at most $p$ candidate positions in the latter case, each with a unique value, or $p-1$ at any higher layer, each with at most $p^{h-1}$ values. Both bounds are at most the displayed answer already from its last summand and 1. This proves sharpness for every $p,h$ in the contract.

At $p=2,h=2$ direct enumeration gives prices 2 and 3. At $p=2,h=5$ they are 16 and 311. The latter count includes losses in every block. The price comparison changes if the physical observation promises a nonzero deleted value. For example the all-zero observation then loses the unchanged candidate.

The code reconstructs every monomial remainder, the change of basis, all Smith factors, inverse column denominators and the initial-block restrictions on seven boards. It counts every damaged observation on the smallest board. The proof gives the family statements independently. A useful next test erases two positions, where the subgroups need no longer be cyclic and the support argument no longer suffices.
