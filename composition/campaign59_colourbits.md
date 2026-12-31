# Independent choices inside one polynomial measurement

[Forecast](fiftynine/closures.md) · [Short knots and proof of polynomial equality](campaign59_closures.md) · [Link theorem](campaign59_edge.md) · [Generator](fiftynine/colourbits.py) · [Records](../artifacts/campaign59/colourbits.json)

**For every $m\ge1$ there is a family of $2^m$ pairwise distinct knots of braid index exactly three, represented by positive braids of the same length, with common HOMFLY-PT, Alexander and Jones polynomials.** Within the family the number of Fox colourings at each of $m$ specified odd primes reads an independent bit. One common cyclic link reads the same bits from the same words. The map between the two experiments is exact at the specified residues.

Here the family, common polynomial and primes can change with $m$. There is no infinite family with one prescribed polynomial in this assertion. Compare [Stoimenow, Theorem 4.1](https://arxiv.org/pdf/math/0606435#page=16) on finiteness for a fixed nonzero Alexander polynomial among closed three-braids. Large classes of trace-equivalent words have a long history, including Horowitz's construction discussed by [Lawton, Louder and McReynolds](https://arxiv.org/pdf/1312.1261#page=11). There is also earlier work on [three-braids with the same Alexander polynomial](https://livrepository.liverpool.ac.uk/2048781/1/LozanoMortonpreprint.pdf). We make no priority claim. Our question is whether one can **prescribe the local distinctions** while preserving every two-dimensional trace in the original two letters, and read them on both sides of the geometric comparison.

## Substitution preserving every trace

Choose two letters $X,Y$. Throughout, positive in the letters means that we only concatenate them. Use a fixed auxiliary palindrome $Z$ in the two letters and start with $M=X$. At a step choose $a>1$ and positive $u,v$. Make one of these moves:
\[
      M\longleftarrow M^{a-1} Z^u M Z^v
      \qquad\text{or}\qquad
      M\longleftarrow Z^v M Z^u M^{a-1}.                  \tag{3}
\]
They reverse block order in the current alphabet $(M,Z)$. The previous choices **inside** each $M$ stay as made.

For any pair of two-by-two matrices over a commutative ring the trace of every positive word is determined by the two individual traces and determinants and the trace of their product. Rotate a repeated letter into place, apply Cayley–Hamilton and use induction. A cyclically alternating word is covered by the same recurrence for powers of the product. This proof also gives trace equality on reversal. Both moves in (3) have the same counts, determinant and trace. Their traces after appending $Z$ agree by reversal and cyclicity. Induction therefore gives the same trace for **all** choices, even after appending a common power of $Z$. This is an equality of polynomials in the entries. It imposes no local irreducibility condition.

## Placing the letters on a single loop

Choose increasing primes $p_j\equiv17\bmod24$. Require $p_j\equiv-1\bmod p_i$ for all $i<j$ and
\[
             p_j-1>4D_j,\qquad D_j=\prod_{i<j}(p_i-1).
\]
There are such choices by the Chinese remainder theorem and [Dirichlet's theorem](https://math.mit.edu/classes/18.785/2021fa/LectureNotes18.pdf#page=7). We only need $p_i\nmid p_j-1$ and the nonvanishing condition below. Smaller primes can be used if verified directly.

Use $X=L^{-1}D_+$ and $Y=L^{-1}D_-$ from the [uniform loop](campaign59_edge.md). In the eigenframe of $J$ at each $p=p_j$ prescribe
\[
             L^{-1}=\begin{pmatrix} d&1\\0&1/d\end{pmatrix},
 \qquad R_j=(-i d^2)^{D_j}\ne \pm1,\quad i^2=-1\bmod p.
\]
There are at most $4D_j$ excluded nonzero $d$ by degree. Here $R_j$ is the diagonal ratio of $X^{D_j}$. Returning to the original frame gives a specified member of $\mathrm{SL}_2(\mathbb F_p)$ for each prime. They lift to the same $L\in\mathrm{SL}_2(\mathbb Z)$. Indeed elementary upper and lower shears generate over a field by elimination. For example, writing them as $U(t),V(t)$, the product $U(t)V(-1/t)U(t)$ is the anti-diagonal with entries $t,-1/t$. Multiplying by the same expression at $-1$ gives the determinant-one diagonal. Use integer shear parameters with the required residue at one prime and zero at all others, or pad to a common alternating expression and lift each slot simultaneously.

Set $N=\mathrm{lcm}(3,p_1-1,\ldots,p_m-1)$ and
\[
                        Z=(Y X^{N-2} Y)^2 .
\]
This is a palindrome. At every chosen prime $X$ has distinct nonzero diagonal entries, so $X^N=I$. Since $K=X^{-1}Y=J$ and $K^2=-I$, the inner product is $-XKX^{-1}K^{-1}$. The commutator is a nonidentity upper translation. Indeed for $X$ with diagonal $x,w$ and upper entry $y$ the translation parameter is $2y/w\ne0$. Squaring doubles this parameter. Write the resulting $Z$ as $U(c_j)$, $c_j\ne0$.

## Making choices independent

At stage $j$ take $a=p_j-1$, $u=\prod_{\ell\ne j}p_\ell$ and $v>0$ a multiple of $u$ with
\[
                        v\equiv-u/R_j\bmod p_j.
\]
At this prime all earlier inserted powers of $Z$ vanished. Hence the current $M=X^{D_j}$, $M^a=I$ and $M U(c)M^{-1}=U(R_j c)$. The two moves give translations with parameters
\[
                   c_j(u/R_j+v)=0,\qquad
                   c_j(u R_j+v)\ne0.
\]
At all earlier primes $Z^u=Z^v=I$. Each move there raises an existing translation to a power $p_j-1$ prime to its characteristic. Zero stays zero and nonzero stays nonzero. At future primes both moves are ordinary powers until their own stage. This proves independence. Absolute reversal of a final sign word complements every choice because the auxiliary word is palindromic. The previous section's proof of trace equality covers even changes of **some** choices.

The local cokernel of the cycle now has size $p^2$ or $p$. Use the sign word in product order when choosing site order. All $2^m$ histories have identical counts of the original letters, the same signed determinant over the integers and even the same two-letter trace function over every commutative coefficient ring.

## Passing to positive braids

At the chosen primes two is a square since $p\equiv1\bmod8$. For instance if $z$ has order eight, $(z+z^{-1})^2=2$. Such $z$ exists by cyclicity of a finite field's multiplicative group. Choose a root $b_p$. Prescribe two **new** matrices modulo $p$ as $X/b_p,Y/b_p$. Both now have determinant one. At two prescribe $BA$ for both, where $A,B$ are the [Work 65 matrices](campaign26_knots.md#1-which-closures-are-allowed). At three prescribe the identity for both. The same shear lifting works. Each upper shear is a power of $A$ and each lower shear a power of $B$ with opposite exponent. Choose nonnegative exponents simultaneously modulo the product of the primes including two and three. This gives two fixed positive braid blocks. It does not interpret a determinant-two letter as a braid.

After the first stage the common length in **letters** is divisible by every $p_j-1$ processed so far, by (3) and $|Z|=2N$. Hence at the end the normalization $b_p^{-|M|}$ is one at every selected prime. The two products, braid and loop, actually agree there. Modulo two the letter length stays $1\bmod3$, since $3\mid N$ and $p_j-1\equiv1\bmod3$. Thus the endpoint is a three-cycle. Every closure is a knot.

The common counts of the two blocks give equal writhe and equal positive diagram length. Apply the universal trace result over $\mathbb Z[t,t^{-1}]$ to their reduced Burau matrices. The [three-braid calculation](campaign59_closures.md#why-the-polynomials-agree) gives all three polynomial equalities. By the [colour calculation](campaign59_closures.md#what-counts-as-a-knot-reading) the independent readings are $p_j^3$ and $p_j^2$, proving pairwise distinction of knots. At three **all** have $3^3$ colourings. An $r$-strand diagram determines every colour from its $r$ input colours, so no presentation on fewer than three strands exists.

## Price and a finite check

With any or all of these polynomial and length readings free, answering which local count occurs needs $2^m$ names before disclosure of the prime and two names afterwards. No learning assumption is needed. A pair of different bit strings conflicts on at least one request. A protocol sending the choices meets the lower bound. On this promised family, the indexed counts give an inverse map to the choices, even at an unknown cyclic start. No claim is made about recovery of an arbitrary braid from its closure.

The [replay](../artifacts/campaign59/colourbits.json) includes a single prime and a separate eight-knot family at $17,41,113$. These smaller choices meet the actual order tests, with $R_j=13,37,49$. The latter family uses 998,494,548,912 first blocks and 1,190,100,688 second blocks. The supplied positive lifts use 2,099,751,055,216,000,032 crossings. This is a finite construction with a high cost. We evaluate the modular products by repeated squaring, without drawing or expanding those diagrams. Extra substitutions in small rings, including singular matrices, check implementation. The symbolic argument establishes universal trace equality. The [short examples](campaign59_closures.md) use explicit finite diagrams to test the transfer in the opposite direction.
