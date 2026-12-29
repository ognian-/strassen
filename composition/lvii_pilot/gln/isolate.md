# The smallest coefficient selecting an arithmetic extension

[Cover and inner classes](descent.md) · [Realization arguments](realization.md) · [Pascal](pascal.md) · [Trace calculations](isolate.py) · [Recorded matrices and minors](../../../artifacts/campaign57_pilot/gln_isolate.json)

**Nonvanishing and isolation are different tasks.** A trace can be nonzero while summing contributions from many extensions of one geometric local system. [Hu II, Lemma 11.6 and Remark 11.7](https://hexagonmath.org/pdf/2611.00399v1#page=75) use a regular representation of the component group with a prescribed Frobenius operator to isolate a twisted conjugacy class. Here is a measurement problem on exactly that finite group. We solve it before any transport to automorphic functions. No claim is made that every smaller coefficient preserves the other geometric requirements in that preprint.

## Contract and answers

Let $P$ be a finite group and let $a$ be the automorphism acting on its basis in the regular coefficient. For the geometric convention in [Hu II, §11](https://hexagonmath.org/pdf/2611.00399v1#page=74) this is inverse to the arithmetic action. For the two covers here both actions agree. On an arbitrary finite-dimensional characteristic-zero representation $R$ over an algebraically closed field, choose one invertible $L$ with $L R(x) L^{-1}=R(a x)$.

The regular comparisons at return $d\ge1$ are
\[
  f_d(x)=\operatorname{tr}(R(x)L^d),\qquad
  b_d(x)=\#\{y\in P:x\,a^d(y)=y\}.
\]
Demand $f_d=b_d$ through a stated horizon. Call this **normalized**. For **relative** recovery allow one nonzero scalar per $d$, common across all $x$. Charge $\dim R$, counting repetitions. Distinguish testing every $x$ from testing only $x=N_d(c)=c\,a(c)\cdots a^{d-1}(c)$ arising by return from the original field. Indeed $(R(c)L)^d=R(N_d(c))L^d$.

For [the cover with nontrivial transport](descent.md) take $P=C$ and $a=\alpha$. The minimum dimensions are

| requested returns | 1 | 1–2 | 1–3 | 1–4 | 1–5 | 1–6 and every longer horizon |
|---|---:|---:|---:|---:|---:|---:|
| all possible twists, normalized | 4 | 16 | 16 | 16 | 16 | 16 |
| only twists from the base field, normalized | 4 | 10 | 10 | 12 | 12 | 16 |
| only twists from the base field, relative | 4 | 10 | 10 | 10 | 10 | 12 |

For [the untwisted cover](excursion.md) $a=1$ on $C$. Even one return costs 16 in all three contracts. These are costs for a prescribed trace formula. One scalar with a different measurement contract can distinguish several states.

## 1. Arbitrary component groups and all twists

Decompose $\operatorname{Irr}(P)$ into orbits under $a$. In an orbit of length $\ell$ choose an irreducible $\sigma$ of dimension $n$ and an intertwiner $T$ for $a^\ell$ on it. Put
\[
 D_\sigma(z)=\det(1-zT^{-t}),\qquad
 r_\sigma=\max\{j\le\lfloor H/\ell\rfloor:[z^j]D_\sigma\ne0\}.
\]
The superscript $-t$ is inverse transpose. The constant term is included. Scaling $T$ by a nonzero constant cannot change $r_\sigma$.

**The normalized minimum through $H$ is $\sum_{\rm orbits}\ell n r_\sigma$.** To see this, $L$ permutes isotypic summands. Only multiples of $\ell$ have a trace on the orbit. On the chosen summand $L^\ell=T\otimes M$ by Schur's lemma. The regular representation has the matrix space for this summand, with $a^\ell$ acting by $A\mapsto TAT^{-1}$, so its multiplicity matrix is $T^{-t}$. The summand's contribution at $\ell j$ is
$\operatorname{tr}(\sigma(x)T^j)\operatorname{tr}(M^j)$.
Matrix coefficient spaces of distinct irreducibles are independent, and the displayed first factor is not the zero function since $T$ is invertible. Hence the required power sums of $M$ are exactly those of $T^{-t}$ through $\lfloor H/\ell\rfloor$. Newton identities force the displayed initial determinant coefficients. Conversely truncate at $r_\sigma$. The resulting polynomial is a determinant of an invertible matrix of size $r_\sigma$ by splitting into linear factors. Use identity transport of multiplicity spaces around the orbit except on the closing step, where this $M$ is installed. The other summands are then transported copies, with the same trace comparison after changing variables. This proves equality.

For $a=1$ the result is $\sum_\sigma n\min(H,n)$. For an involution acting by conjugation by a transposition of $S_3$, the standard two-dimensional summand has determinant polynomial $1-z^2$. The costs are two and six at $H=1,2$, respectively. For abelian $P$, the answer simply counts characters in orbits of length at most $H$. This gives the first row of the table. The other rows require a different calculation because summing on the norm image can identify distinct characters.

## 2. The exact four-step pattern

Write $B=\operatorname{im}(1+a)=\ker(1+a)$, of size four in the new cover. With additive notation the norm images for $d\equiv1,2,3,0\bmod4$ are respectively $C,B,C,\{0\}$. In particular the four arithmetic choices above the given geometric parameter remain four distinct classes over the quadratic field among **sixteen** possible extensions there. All four become one over the quartic field. The character group has four fixed characters, those trivial on $B$, and six orbits of length two. For every nontrivial character $\eta$ of $B$ there are two such orbits restricting to $\eta$.

* At $d=1$ each fixed character needs trace one, or the same nonzero scalar for relative recovery. Four one-dimensional summands with closing scalar one work.
* At $d=2$, Fourier coefficients on $B$ must all equal four in the normalized test. The four fixed summands contribute to the trivial character only. At least one length-two orbit is needed for each other character, giving the lower bound ten for both contracts. Use one orbit for each, with $L$ interchanging its two spaces and returning with scalar $y=2$. This gives coefficient $2y=4$. At $d=3$ these orbits do not contribute, while the four fixed characters still work.
* At $d=4$ the sole normalized target is 16. The ten-dimensional construction is forced up to spectra by the first two readings, and gives $4+6\cdot 2^2=28$. In dimension eleven an extra copy would have to be on a fixed character. The two eigenvalues there would have sum and sum of cubes both one, forcing a zero eigenvalue. In dimension twelve, on just one of the three interchanged pairs replace $y$ by a two-dimensional return matrix of trace two and determinant three. Its trace of the square is $-2$, reducing 28 to 16. At five the odd-return equation is unchanged.
* At $d=6$ each nontrivial $\eta$ requires the return eigenvalues above it to have sum two and sum of cubes two. One eigenvalue is impossible. This forces at least four dimensions per nontrivial $\eta$ in addition to the four fixed characters. The regular representation realizes 16 through every return.

For relative recovery the ten-dimensional system has nonzero trace 28 at four and still works at five. At six it fails. Indeed if it has dimension ten, divide $L$ by the common eigenvalue on the four fixed characters to force those eigenvalues to one. The second test then forces $y=2$ for all three other restrictions. The sixth gives coefficient 16 on them and four at the trivial character. At dimension eleven the other three fixed characters still force the same contradiction between the sum and sum of cubes on the doubled character. A twelve-dimensional construction works **forever**. Keep the four fixed characters with closing scalar one, add a quarter turn on two copies of the trivial character, and take one interchanged orbit per nontrivial $\eta$ with return scalar one. The trace at zero cycles through $4,8,4,12$. Odd powers of the quarter turn have trace zero. At $d\equiv2\bmod4$ its trace is $-2$, equalizing the four Fourier coefficients at two. There is only one possible input at multiples of four.

The choice of coefficient field matters. The dimension-ten example has an invertible return with eigenvalue two. Requiring all eigenvalues of $L$ to have complex modulus one would exclude it. Under that additional requirement the normalized second test alone forces dimension sixteen by its trace at zero.

## 3. A general family, including the Pascal calculation

Take an elementary abelian two-group $C$ of size $b^2$ with $B=\operatorname{im}(1+a)=\ker(1+a)$ of size $b\ge2$. Again there are $b$ fixed characters and the other restriction classes consist of pairs. For example $a$ can swap the factors of $C=B_0\oplus B_0$. Write $m=b/2$.

### Exact normalized price when only distinctions are requested

Request the first test, any further odd powers and the first $s$ powers $d=2,6,10,\ldots,4s-2$. Test only returns of the original twists. This time omit all $d$ divisible by four, when every input returns to zero. The minimum is
\[
                  b+2(b-1)\min(s,m).
\]
For each nontrivial restriction $\eta$ on $B$, divide its required Fourier coefficient by two. We need the least number of nonzero return eigenvalues $y_j$ such that
\[
              \sum_j y_j^{2i+1}=m,\qquad 0\le i<s .
\]
This least number is $\min(s,m)$. Give the fixed characters operator one. The other eigenvalues can all be installed in the multiplicity space of a single interchanged pair above each $\eta$, proving the formula once the moment claim holds.

**Proof of the moment claim.** It suffices to treat $1\le s\le m$. Put $F(z)=\prod_j(1-y_j z)$. Taking the odd part of the formal logarithm shows that the equations are equivalent to
\[
            F(z)(1+z)^m-F(-z)(1-z)^m=0\bmod z^{2s+1}.
\]
In degrees through $s$ the linear system on the coefficients of $F$ has matrix
\[
                A_{ij}=\binom m{2i+1-j},\qquad 0\le i<s,\quad 0\le j\le s,
\]
with zero outside the binomial range. The first and last $s$ columns each have positive determinant. Indeed an entry counts paths from height $j$ to $2i+1$ with $m$ unit horizontal steps allowing rise zero or one at each step. In the determinant, reversing the tails at the first intersection cancels the intersecting families in pairs. The surviving disjoint families preserve order. Pair the ordered starting and ending heights and take all necessary rises first. The rise counts are $1,\ldots,s$ or $0,\ldots,s-1$, giving a disjoint family in each case.

The first determinant excludes every nonzero polynomial of degree less than $s$. The second gives a unique polynomial with constant one and degree at most $s$, necessarily of degree $s$. Its linear factors give the nonzero eigenvalues. For $s\ge m$ retain the first $m$ constraints and use $m$ copies of one. This is a direct use of Pascal path geometry to bound an operational trace cost. The [full matrix calculation](pascal.md) is a different binomial problem with a related minors argument.

### Exact relative price over all returns

On the norm images, the relative price for all positive returns including the multiples of four is
\[
                           4b-4.
\]
At each fixed character install a single one. Add $(b-2)/2$ quarter turns on the trivial character and one unit interchange over each nontrivial restriction. The odd readings have the required Fourier coefficients. At $d\equiv2\bmod4$ the trivial restriction receives $b-(b-2)=2$, matching all the others. At multiples of four the matrix is the identity and the input is zero.

For minimality, identify two eigenvalue multisets when all their odd power sums agree. Equivalently they have the same signed multiplicities with the relation $[-x]=-[x]$. This follows by the Vandermonde matrix on their distinct nonzero squares, grouping $x,-x$ together. Use the sum of absolute signed multiplicities as norm. At odd powers the spectra on the $b$ fixed characters must all have the same nonzero signed multiplicities. If their common norm is at least two, these blocks cost at least $2b$, and each of the $b-1$ remaining restrictions costs at least two more dimensions. Otherwise the fixed blocks have one common eigenvalue each plus $r$ opposite pairs in total. Their dimension is $b+2r$.

For returns twice an odd integer, apply the same argument to the squared operator, now grouped by restriction to $B$. The trivial restriction has signed norm at least $b-2r$, since squaring each opposite pair creates two equal entries. Every other restriction must match that signed norm, and must have dimension at least two. The total dimension is therefore at least
\[
             b+2r+(b-1)\max(2,b-2r)\ge4b-4 .
\]
This proof allows arbitrary invertible closing maps, including nondiagonalizable ones. The explicit minimum has order dividing four.

The [tests](../../../test_composition57_gln_isolate.py) multiply the representation matrices directly, compare powers of $R(c)L$ with norm returns, recompute the two Pascal determinants and check odd moments using companion matrices. These calculations are independent of any proposed equivalence of categories.
