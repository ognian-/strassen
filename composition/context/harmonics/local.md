# Matched deletion and the labelled rectangles of Campaign XLIX

[Original formula and argument](../../../composition/campaign49_proofs.md#an-explicit-family-over-a-sufficiently-large-field) · [Original implementation](../../../composition/fortynine/families.py) · [Our replay](verify.py)

## What is held fixed?

Each of $n$ ordered sites supplies one two-component row and one two-component column. Give sites distinct real labels $t_i$. A product is assigned a single site or an unordered pair. Both factors are supported on its assigned sites. Deleting any sites simply discards products carrying a deleted name and leaves the other products unchanged. We require correct readout for every remaining subset. A readout may depend on the subset. The angular question is $A R_\theta B$ for all angles disclosed after products are formed.

**Exact price in this local model**
\[
        3n+5\binom n2=\frac{5n^2+n}{2}.
\]
In fact the lower bound still holds with larger product supports, provided the same discard rule applies. A singleton must retain at least three products. On any pair, the two ordered off-diagonal entries of $AB$ and $AJB$ require four independent forms. Project all bilinear products onto the two off-diagonal blocks of their coefficient matrices. Singleton products vanish there. At least one pair product must have a nonzero off-diagonal $E$ component in the [two-harmonic coordinates](rotations.md), because $u_i\bar w_j\ne0$ implies $u_i w_j\ne0$. All four demanded coordinates have $E=0$. Hence each pair needs at least five products of its own. Summing the disjoint obligations proves the bound. The same projection for ordinary $AB$ alone gives two singleton and three pair products, also sharp.

## A local completion of the actual XLIX family

Write rows as $(a_i,b_i)$ and columns as $(c_i,d_i)^T$. For $s=t_i,t=t_j$ put
\[
 u_i=a_i+t_i b_i,\quad v_i=d_i-t_i c_i,\quad
 P_i=b_i v_i,\quad Q_i=u_i c_i,
\]
\[
 S_{ij}=\frac{(u_i-u_j)(v_i+v_j)}{s-t},\qquad
 L_{ij}=\frac{(u_j-a_i-t b_i)(d_i-s c_i+d_j-s c_j)}{s-t}.
\]
Here $u_i,v_i$ are the historical real forms. The ordinary answer is $P_i+Q_i$ on the diagonal and $S_{ij}+L_{ij}-P_i+Q_j$ off it. Keep $P_i,Q_i$ per site and $S_{ij},L_{ij},L_{ji}$ for $i<j$.

Use the phase variant of a product with sign $\epsilon=\pm1$ given by $(1+\epsilon i,1-\epsilon i)$ acting on the two complex coefficient vectors, and rescale the product by $1/2$ in readout. In the $(D,E)$ coordinates, subtracting its original supplies $((\epsilon i-1)D,0)$. Real $D$ is already available. Track the coefficient of its imaginary part, $\epsilon\operatorname{Re}D-\operatorname{Im}D$.

* On site $i$ add the variant of $P_i$ with sign $+1$ unless $t_i=1$, when use $-1$. Its original $D_{ii}=1+i t_i$ gives a nonzero new imaginary coordinate.
* On pair $i<j$ put $m=(1+st)/(s-t)$. Add the positive variant of $S_{ij}$ and the variant of $L_{ij}$ with sign $\epsilon=+1$ unless $m=-1$, when use $-1$.

Indeed in positions $(ij,ji)$ the original $D$ pairs of $S,L$ are respectively
\[
             (1+i m,1-i m),\qquad (1-i m,-1+i m).
\]
The two new imaginary pairs are $(1-m,1+m)$ and $(\epsilon+m,-\epsilon-m)$. Their determinant is $-2(\epsilon+m)\ne0$. Remove diagonal contributions with the singleton decoders. This recovers every imaginary coordinate, hence every angular output. The sign choices depend only on surviving labels and the inherited order. The proof and construction work over the rationals for rational labels and the two named outputs $AB,AJB$.

## What changes at six sites?

| Sites | Installed XLIX | Extra for angles | Total with deletion | Unrestricted real construction, upper bound |
|---:|---:|---:|---:|---:|
| 2 | 7 | 4 | 11 | 11 |
| 3 | 15 | 9 | 24 | 24 |
| 4 | 26 | 16 | 42 | 42 |
| 5 | 40 | 25 | 65 | 65 |
| 6 | 57 | 36 | 93 | 91 |
| 8 | 100 | 64 | 164 | 155 |

The last column takes the better of this construction and [two pencils of lines](larger.md). At $n=6$ the second gives $72+20-1=91$. Thus the freedom to mix more sites and to redesign after deletion is worth at least two products by six sites. This is the first strict comparison supplied by these two bounds. It does not settle the first possible gap, or whether the unrestricted optimum at six is even smaller.

In fact retaining the original XLIX products alone already forces the full extension price even without imposing future deletion. Their $E$ span has dimension at least $n+\binom n2$ by considering one $P$ per site and one $S$ per pair, whose off-diagonal supports distinguish them. Its dimension is at most that by the ordinary output space and the number of slots. The completion theorem therefore forces $n^2$ additions. The 91-product construction requires redesigning the original installation.

The [replay](checks.txt) checks rational coefficient identities and every single deletion on six lists, including both exceptional sign cases. No timing conclusion about executing the circuits follows from counting scalar products.
