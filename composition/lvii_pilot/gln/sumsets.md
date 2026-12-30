# One Hecke character, many powers, and a small sumset problem

[Several characters](siblings.md) · [Integral inverse](clock_ring.md) · [Finite proof and checks](sumsets.py) · [Certificates](../../../artifacts/campaign57_pilot/gln_sumsets.json)

The split-place comparison leads to two different prices. One can buy more characters and save packet readings, or ask for powers of one character. Here is a precise one-character version. It gives a role to the digits and incidence lines of the project.

## One simultaneous mark on a finite sample

On each relevant completely split fibre of size $d$ pick an assignment $A=\{a_1,\ldots,a_d\}\subset\mathbb F_p$, where $p$ is an odd prime. Let $z$ be a primitive $p$th root of unity. Use **one global character**, in both slots, with unramified uniformizer values $z^{a_i}$ at the $d$ places. The [finite component prescription](siblings.md#6-the-number-field-interpretation) makes this possible on the entire finite sample simultaneously. Choose $p$ above all total size bounds. Exponents need not be homomorphic in the cyclic Galois group.

After twisting by its $\ell$th power, label $(i,j)$ has scale $z^{\ell(a_i+a_j)}$. For arbitrary arrays the diagonal $i$ needs its sum $2a_i$ to be unique. For **all** the diagonals this amounts exactly to distinct exponents and the absence of a nonconstant three-term arithmetic progression in $A$. Repeated nondiagonal sums are welcome. They reduce the required number of distinct phases to
\[
           M=|A+A|=d+|\{a_i+a_j:i<j\}|.
\]
For moment $r$ from one through the total size bound, the numbers $z^{rs}$ for these $M$ sums $s$ are distinct. Read $\ell=0,\ldots,M-1$. Apply the filter $\prod_{s\ne 2a_i}(T-z^{rs})$ in the reading index to isolate the $r$th power sum of the desired list. The multiplier on that list is the nonzero value of the filter at $z^{2r a_i}$. Recover the list by Newton identities, padding by zeros as needed. This also recovers the aggregates in every other phase class.

The prime $p$ is the **order of the primitive phase $z$**. A local value with $a_i=0$ has order one. It is independent of the extension degree. Over composite order one can sometimes exploit a further quotient. For example $A=\{0,1,3,4+23,9\}$ has 15 sums modulo 69. Cubing the local value reduces to order 23 and just 14 sums, still with isolated diagonals. This illustrates a sum collision. Even $5^2$ exceeds 23. For the total-mass interpolation guarantee replace 23 by a sufficiently large prime $q$ and 69 by $3q$.

## Sharpness for a fixed assignment

For arbitrary sparse powers of this character, $M$ is necessary for **linear filters** of the first power moment. With $L<M$ distinct powers modulo $p$ any $L$ rival columns have independent restrictions to those rows. This uses the [prime Fourier minor theorem](https://arxiv.org/abs/math/0308286). To see it, divide $\det(x_i^{b_j})$ for distinct exponents $0\le b_j<p$ by the Vandermonde in the $x_i$ over the integers. At all $x_i=1$ the quotient equals, up to sign,
\[
   \det\left(\binom{b_j}{i-1}\right)
   =\frac{\prod_{j<k}(b_k-b_j)}{\prod_{i=0}^{L-1} i!}
\]
by expansion about one and the leading coefficients. This is nonzero modulo $p$. At distinct $p$th roots $x_i$ the quotient stays nonzero since reduction modulo $1-z$ gives the same value in $\mathbb F_p$. The Vandermonde at the distinct roots is nonzero over $\mathbb C$.

There is also a lower bound against **arbitrary decoders on unrestricted local lists** of sufficiently large common length. Take $L+1$ sum columns including the target. Form the matrix $(T^{\ell s})$ over $\mathbb Z[C_p]$. Signed maximal minors give a kernel vector by determinant expansion. Its target coordinate is nonzero by specializing at $z$. For $L\ge2$ every coordinate has total zero by specialization at one and at most $L!/2$ positive and negative terms by permutation parity. For $L=1$ multiply the vector by $1-T$. Split each entry into its positive and negative parts. Place these lists at one ordered label for each chosen sum and pad identically to any common length at least $\max(1,L!/2)$. The resulting observations agree as entire multisets while the target differs. For example the [data](../../../artifacts/campaign57_pilot/gln_sumsets.json) give dense and sparse five-reading failures at $d=3,p=547$, with $3^2\cdot60<547$.

This lower bound concerns freely assigned lists. The [two-slot theorem](siblings.md) gives a different lower bound that respects actual local product inputs. When $M>2d$ the two results leave an interval for the exact cost with a single character and product inputs. Neither lower bound addresses adaptive measurements on global isobaric data.

## Exact small assignments

For every prime $p>26$ the following are the minimum possible sizes of $A+A$ for progression-free $A$. The lower bounds hold for smaller odd primes as well when the sets exist.

| $d$ | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Minimum $M$ | 1 | 3 | 6 | 9 | 14 | 18 | 23 | 27 |
| All unordered pairs kept distinct | 1 | 3 | 6 | 10 | 15 | 21 | 28 | 36 |

Take the first $d$ entries of
\[
                   0,1,3,4,9,10,12,13 .
\]
They are the three-bit words in order, read in base three. There is no carry in a pair sum. The digits of a double are all zero or two, forcing equal inputs. Counting the sums gives the table. The construction extends to $2^h$ words with $3^h$ sums under the corresponding no-wrap condition. We make no general extremality claim.

### Lower bound by incidence

For each nondiagonal sum let $r_s$ count its unordered pairs. Its pairs are disjoint. The saving relative to all unordered pairs is $\sum_s(r_s-1)$ over occupied nondiagonal sums. Each equality of two distinct pairs gives a block of four entries. There is only one possible equal pairing within a given block in odd characteristic. Two blocks cannot contain the same triple. Two distinct completions of $x,y,z$, for example $x+y-z$ and $x+z-y$, have midpoint $x$. Thus the number of blocks
\[
         Q=\sum_s \binom{r_s}{2}
\]
is the size of a packing of triples. It bounds the saving above. Each pair belongs to at most $\lfloor(d-2)/2\rfloor$ blocks. There is no block below four points and at most one on four. On five points two four-blocks would share a triple. On six points their complementary pairs must be disjoint, giving $Q\le3$.

### Seven points

Pair counting gives $Q\le7$. Equality would require every pair to be in exactly two blocks. For a pair $\{x,y\}$ let $r$ be its sum multiplicity and $t$ the multiplicity of its difference up to sign. Then the number of blocks on that pair is $r-1+t-1$. The first term pairs $x,y$ together, and the second puts them on opposite sides. A difference repetition also uses four distinct entries by progression-freeness. Thus equality forces $r+t=4$ on every pair. Let $n_i$ count pairs with $r=i$. Then $n_2+2n_3=14$, $n_1+n_2+n_3=21$, so $n_1=7+n_3$. But $n_3$ and $n_1$ both have to be multiples of three, the latter by the difference classes. Thus $Q\le6$.

One finite incidence calculation finishes the argument. **If no sum has three pairs, at most four blocks occur.** The accompanying [checker](sumsets.py) and [list of signed certificates](../../../artifacts/campaign57_pilot/gln_sumsets.json) give a short exhaustive proof.

1. Choose five distinct four-subsets of seven points, forbidding every shared triple. There are 1,050 such packings, partitioned by all permutations into two orbits of sizes 630 and 420.
2. On each representative take one of the three pairings per block. A repeated pair would give a sum with three pairs, so discard that case. The two representatives leave 50 and 78 choices.
3. Read each chosen pairing as a row $e_i+e_j-e_k-e_l$. For every surviving choice the recorded signed sum of rows forces either $c(x-y)=0$, $1\le c\le4$, or $2x=y+z$ for distinct entries. The characteristic is at least seven. Both conclusions are impossible. [The test](../../../test_composition57_gln_sumsets.py) reconstructs each relation from the blocks.

If a sum has three pairs the saving is at least one below $Q$, hence at most five. Otherwise the calculation gives at most four. Thus seven points need at least 23 sums. **Every seven-point example attaining 23 has a sum with three pairs.**

### Eight points

Let $J$ count nondiagonal pairs whose sums occur exactly once and write $M=|A+A|$. The 28 pairs occupy $M-8$ sums, so $J\ge 2M-44$. Deleting a point removes its double and precisely the singleton pair sums incident to it. Summing the losses over all eight deletions gives $8+2J\le8(M-23)$. Therefore $M\ge26$. Equality would force every deletion to attain 23 while every nondiagonal sum before deletion has multiplicity at most two. This contradicts the seven-point result. Hence $M\ge27$.

The geometry here uses the pair-sum incidences **before** aggregation to a total. A collision of two nondiagonal labels can help the observer, while a collision touching a diagonal destroys the desired isolation. This distinction is directly useful when allocating arithmetic labels to the slots of a gadget.
