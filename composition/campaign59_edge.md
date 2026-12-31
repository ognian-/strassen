# When an unmarked loop remembers its direction

[Forecast](fiftynine/edge.md) · [Control](lix_pilot/tetrahedral.md#5-from-a-shift-to-an-ordered-loop) · [Local calculation](fiftynine/_edge.py) · [Survey](fiftynine/edge.py) · [Data](../artifacts/campaign59/edge.json) · [Several primes](campaign59_boundaries.md) · [A paid edge](campaign59_turn.md)

**An eight-site loop is enough.** Take $L=\left(\begin{smallmatrix}1&1\\1&2\end{smallmatrix}\right)$ throughout. Use the signs $++-+-+--$ and the same signs in reverse order. The two determinants agree, even with sign. After fourteen unit factors the Smith lists are
\[
                 (5,700),\qquad (1,3500).
\]
In either order the repeated site operator is $D_s=I-sJ$, $J=\left(\begin{smallmatrix}0&-1\\1&0\end{smallmatrix}\right)$. Its determinant is always two. The interaction removes the tie at the first possible local measurement, **25 versus 5** elements in the cokernel modulo five. No cyclic start needs to be communicated. The price is changing the fixed physical link. With the pilot's common shear, even the entire integral cokernel cannot give this answer at any length.

This is a geometry of context test between directed topology, Euclidean angle and integral measurement. The subject is a signed cycle. A link, local lattice, prime and precision are part of the law. A reading of order, determinant, or local group size implements a different observer. Reversal below reverses the *sign word*, keeping the direction of the links fixed. Physically reversing arrows as well is a separate operation.

## From a loop to two entries of a Smith list

Take $n\ge1$ and the integer map with components $D_{s_j} x_j - L_j x_{j+1}$, $x_{n+1}=x_1$. Require each $L_j$ unimodular. Multiply block rows by $L_j^{-1}$ and eliminate $x_2,\ldots,x_n$ in that order. Each pivot $-I$ is integral and invertible. This leaves $2n-2$ unit factors and
\[
 P-I,\quad P=H_{s_n}\cdots H_{s_1},\quad H_{s_j}=L_j^{-1}D_{s_j}.
\]
The signed determinant is $(\prod\det L_j)\det(P-I)$. In the proof we can choose to name the word in product order. Cyclic rotation preserves the full integral list by choosing a different initial site in the same elimination.

Now $L_j=L$ throughout. A binary product of two fixed two-by-two matrices has the same trace as its reversal by the [pilot's square reduction](lix_pilot/tetrahedral.md#5-from-a-shift-to-an-ordered-loop). So $\det(P-I)$ is unchanged. The only possible change is through the first divisor $g_1(P)=\gcd\{\text{entries of }P-I\}$. This is positive since $|\det P|=2^n$. The other divisor is $|\det(P-I)|/g_1(P)$, including zero in the singular case.

## Exact law at every precision

Write $L=\left(\begin{smallmatrix}a&b\\c&d\end{smallmatrix}\right)$, $g=\gcd(a-d,b+c)$. If $g=0$ the two letters commute and there is no distinction. Otherwise put
\[
 s=\left(\frac{a-d}{g}\right)^2+\left(\frac{b+c}{g}\right)^2,\qquad
 t_\pm=\operatorname{tr} (L^{-1}D_{\pm1}).
\]
For an odd prime $p\mid s$ set
\[
      e=v_p(g),\qquad f=v_p(s),\qquad h=\max(v_p(t_+),v_p(t_-)),
\]
using infinite valuation at zero. These primes are all $1\bmod4$, since a primitive sum of two squares vanishes modulo $p$.

Let $B_k(P)$ denote the base-$p$ logarithm of the number of elements in the cokernel modulo $p^k$. For **any** word and its reversal $P^r$,
\[
   |B_k(P)-B_k(P^r)|\le \min\{f,(k-e-h)_+\}.
   \tag{1}
\]
At two and at primes away from $s$ the bound is zero. At an odd divisor of $s$ every integer in the indicated range, with **either** sign, occurs at the stated precision for a positive word of some finite length. Multiple primes may be prescribed together. This statement takes the supremum over lengths and permits repetition. The shortest length is a different cost.

Here is the arithmetic content of the three parameters. The forced common part of the off-diagonal entries costs $e$ places. A nearly traceless letter costs $h$ more, including total invisibility for a traceless letter. The imbalance $f$ limits the largest possible gain however much more precision is bought.

## Why these are the only primes

Write $u=(a-d)/g,\ v=(b+c)/g$, $F=\left(\begin{smallmatrix}u&v\\v&-u\end{smallmatrix}\right)$ and $S=FL$. The matrix $S$ is symmetric by $u(b+c)=v(a-d)$. Also $S H_\pm=F D_{\pm1}$ is symmetric. Hence
\[
                 P^r=S^{-1}P^t S,\qquad |\det S|=s.
\]
At a prime not dividing $s$ this preserves the local list. At any prime the adjugate bounds the change in the first valuation by $v_p(s)$, in both directions. At two, $P$ is singular modulo two and cannot equal $I$ there. Thus $g_1$ is odd.

Write $\ell=v_p(g_1)$, $b_0=v_p(\det(P-I))$. Then
\[
 B_k=\min(\ell,k)+\min(b_0-\ell,k),
\]
where the second valuation may be infinite. For $0\le 2\ell\le b_0$ this is nondecreasing and one-Lipschitz in $\ell$, constant once $\ell\ge k$. This proves the first bound $f$. It suffices to show equality of the first valuations truncated at $e+h$.

## Delay in a split frame

Work over $\mathbb Z_p$. A root $i^2=-1$ lifts by correcting each digit using the unit $2i$. In the eigenframe of $J$ with columns $(1,-i),(1,i)$ the two off-diagonals of $L$ are $(a-d\pm i(b+c))/2$. Their valuations are $e,e+f$, in some order. This remains true for $H_s$, as inversion swaps the diagonal entries up to units and $1\pm i$ are units. Choose the root's sign to put the smaller valuation above the diagonal. Both diagonal entries are units. Pick the letter with unit trace, writing it as
\[
 A=\begin{pmatrix}x&y\\z&w\end{pmatrix},\qquad
 v_p(y)=e,\quad v_p(z)=e+f.
\]
Such a choice always exists. The other letter is $A K$, $K=\pm J$, diagonal in this frame, with trace $\pm i(x-w)$. The numbers $x+w,x-w$ cannot both vanish modulo $p$. With the chosen $A$, $v_p(x-w)=h$.

Reversal followed by conjugation by $A^{-1}$ fixes $A$ and $K$ and reverses products. It acts on a matrix as
\[
       \begin{pmatrix}l&y b'\\z c'&r\end{pmatrix}
       \longmapsto
       \begin{pmatrix}l&y c'\\z b'&r\end{pmatrix}.             \tag{2}
\]
Indeed the displayed map is an anti-involution by diagonal conjugation of the transpose. Its values on the two generators agree. The outer conjugation is locally invertible. Every product has integral normalized entries $b',c'$.

If $h=0$, both off-diagonals before and after (2) vanish through depth $e$. Otherwise push all $K$'s to the right, replacing some $A$ by $T=K A K^{-1}$, which negates both off-diagonals. An odd number of $K$'s makes the two diagonal entries opposite units modulo $p$ and rules out the identity there. For even parity the last power of $K$ is scalar. Set $x=w$ formally in the remaining product. The matrices $A,T$ then commute, with normalized off-diagonals equal in every product. Thus $b'-c'$ is a multiple of $x-w$ as a polynomial over the local ring. This proves equality through $e+h$, and at every precision for $h=\infty$. The proof uses the *normalized* entries. Simply deleting a small entry would lose the recovery predicted by (1).

## Attainment by positive signs

The argument uses inverses provisionally. All letters are invertible modulo every odd prime power under consideration. Replace inverses at the end by positive powers using a common group order, which also works after reversal.

Assume $h<\infty$ and write $d_0=xw-yz$, $a_0=2e+f$. Take the commutators $U=[A,K]$, $V=[A,T]$ with $[X,Y]=XYX^{-1}Y^{-1}$. Direct multiplication gives
\[
 U=\begin{pmatrix}1+2yz/d_0&2xy/d_0\\2zw/d_0&1+2yz/d_0\end{pmatrix},\qquad
 V-I=(AT-TA)(TA)^{-1}.
\]
The diagonals of $V-I$ vanish modulo $p^{a_0+h}$. Its normalized off-diagonals modulo $p^{h+f}$ are
\[
           2(w-x)x^2/d_0^2,\qquad -2(w-x)w^2/d_0^2.
\]
Choose $m>0$ with $m\equiv (x-w)x/d_0\bmod p^{h+f}$, so $v_p(m)=h$. The diagonals of $U^m-I$ vanish modulo $p^{a_0+h}$. Its normalized off-diagonals are those of $mU$ modulo $p^{a_0+h}$. To check this, write $U=\alpha I+N$ with $N$ off-diagonal, $\alpha\equiv1\bmod p^{a_0}$ and $N^2$ scalar divisible by $p^{a_0}$. In the binomial expansion use $v_p\binom mj\ge h-v_p(j)$. At $p\ge5$ every $j\ge2$ satisfies $\lfloor j/2\rfloor-v_p(j)\ge1$. The constant and linear terms give the asserted residues.

For $W=VU^m$ the upper normalized entry now vanishes modulo $p^{h+f}$, while the lower is
\[
            -2(w-x)w(x+w)/d_0^2\bmod p^{h+f}
\]
of valuation exactly $h$. Both diagonals agree with one modulo $p^{a_0+h}$. Thus $W$ is the identity modulo $p^{e+h+f}$. Its reversal first fails at $e+h+1$ by (2). This saturates (1) at every intermediate precision since the shared determinant of $W-I$ is divisible by $p^{2(e+h+f)}$. The [simultaneous construction](campaign59_boundaries.md) proves the remaining lengths of the precision range.

## Smallest possible physical witness

Binary necklaces of length at most five are cyclically equivalent to their reversal. Indeed the less frequent symbol occurs at most twice, and with two occurrences reversal exchanges their gaps. At length six or seven a distinction would require $P\equiv I\bmod p$ in one orientation, hence $2^n=(\det L)^n\bmod p$. For determinant-one links, $2^6-1=63$ and $2^7-1=127$ have no prime divisor $1\bmod4$. Thus eight is minimal **among all common determinant-one links**, with no bound on entries. At height one all such links have $g=0$ or $s=1$, directly from $ad-bc=1$. The opening example has height two. The minimality statement uses positive determinant. A reflection changes the length test.

## Finite checks and scope

The [survey](fiftynine/edge.py) takes one representative of each chiral pair of binary necklaces through length twelve, 243 pairs in all, and all 372 determinant-one links of entry bound six. At eight there are 64 splits on 64 links. At twelve there are 704 on 96 links. The other lengths give none. The witness at the start of this chapter names signs in **product** order. Writing them in site order interchanges the lists.

After reduction modulo an exceptional prime with $e=0$, a diagonal change sets the nonzero off-diagonal of $L^{-1}$ to one. In the chosen frame its diagonal is $(d',1/d')$. The [breadth-first search](../artifacts/campaign59/edge.json) tracks $(P,P^r)$, appending to the first and prepending to the second. It stops upon reaching the identity in just one coordinate or exhausting the finite graph. At five all four choices give length eight. At thirteen $d'\in\{1,5,8,12\}$ gives 24, all others twelve. At seventeen $d'\in\{2,8,9,15\}$ gives no split and all others sixteen. The blind residues solve $(d')^4=-1$. They may still split later, as the trace delay predicts.

Finally take $a,b,c\in[-16,16]$, $a\ne0$, and $d=(bc+1)/a$ integral, without bounding $d$. Across 5,900 link and exceptional-prime cases there are 72 with a zero trace. For every other case the explicit positive-word construction attains the claimed gap. For instance $(4,3,9,7)$ at seventeen first distinguishes at the second digit, while $(2,1,7,4)$ has a traceless letter. The panel retains representatives at small primes. These checks test the formulas. The commutator proof, including the delay, is independent of enumeration.

The theorem concerns a uniform link, unimodular transport, local group sizes and two-dimensional sites. It does not classify varying links, a marked connection or a general signed permutation of blocks. An identity at every prime for a *single* common link is a statement about one installation. It is not a theorem that the two histories are equivalent under a later change of installation.
