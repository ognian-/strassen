# Several primes on one word

[Local theorem](campaign59_edge.md) · [Prediction](fiftynine/closures.md) · [Simultaneous construction](fiftynine/boundaries.py) · [Data](../artifacts/campaign59/boundaries.json) · [Short words](../artifacts/campaign59/closures.json) · [A stronger trace tie](campaign59_colourbits.md)

## A full box, with the same letter counts

Fix a unimodular common link and any **finite** collection of primes, one precision $k_p\ge1$ per prime. In [the local notation](campaign59_edge.md#exact-law-at-every-precision), let $n_p=\min(f,(k_p-e-h)_+)$ at the exceptional odd primes and zero elsewhere. The exact set of possible signed gaps $B_{k_p}(P)-B_{k_p}(P^r)$ as the word varies is
\[
                   \prod_p \{-n_p,\ldots,n_p\}.
\]
In fact every point can be implemented with the **same length and letter counts**. The determinant always agrees across reversal. This construction does not freeze it across the whole box.

Here are the needed details about precision. Use the local word $W$ from the commutator proof. Its first defect valuation is at least $e+h+f$, that of its reversal exactly $e+h$. Raising to the power $p$ increases the smaller valuation by exactly one and the larger by at least one. For a positive valuation this is the binomial expansion around $I$. If $X=I+N$ is nontrivial unipotent modulo $p$, then $p\mid N^2$. For $p\ge5$ this gives $X^p=I+pN\bmod p^2$. In either case a further exponent coprime to $p$ preserves the first nonzero place. These arguments apply to matrices invertible over $\mathbb Z_p$, before clearing formal inverses.

To produce gap $i\in[0,n_p]$, raise $W$ to $p^{k_p-e-h-i}$, placing the forward product at the identity modulo $p^{k_p}$ and the reverse at first valuation $k_p-i$. The determinant of the defect, common to both orientations, vanishes through depth $2k_p$. Thus the observed pair is $(2k_p,2k_p-i)$. Reverse this block for negative gaps.

At every other active prime $\ell$ the two letters are simultaneously triangular modulo $\ell$. Each commutator and its reversal is unipotent there. Raise the block for $p$ further to $\prod_{\ell\ne p}\ell^{k_\ell}$ over the active set, making it and its reverse the identity in all the other tests. Products of such unipotents here remain unipotent because they are triangular in the **same** frame at each prime. Concatenate the blocks. At a given prime just one contributes.

Clear inverse letters using a common multiple of the finite general linear group orders. Each commutator has zero signed letter counts. The new positive counts are multiples of that common period, so append powers of each individual letter to attain the two coordinatewise maxima across the finite family. Padding does not change any active residue in either orientation. With no active primes one word suffices.

The [replay](fiftynine/boundaries.py) stores modular products and unpadded counts. It evaluates straight-line expressions without writing out the often enormous words. It uses three independent installations.

| Common link in row order | Paid precisions | Local limits | Distinct vectors |
|---|---|---|---:|
| $5,-17,8,-27$ | $5^3,13^2,17^3$ | $1,1,1$ | 27 |
| $1,-21,2,-41$ | $5^5,17^4$ | $3,1$ | 21 |
| $5,-16,11,-35$ | $5^3,13^2$ | $1,1$ | 9 |

The second uses a one-place delay from a nearly traceless letter at seventeen. The third uses the other delay, a five common to both off-diagonals.

## How much of this fits on a short loop?

At $L=\left(\begin{smallmatrix}1&-7\\1&-6\end{smallmatrix}\right)$ use the first digits at five and seventeen. A nonzero gap at seventeen requires $2^n\equiv1\bmod17$, so eight divides the length. At eight the balanced necklaces give three signed pairs and the others give one each. At sixteen exactly eight signs of each type give **all nine**. With four or twelve plus signs the count is seven. All other counts give one. These are inclusive counts over both orientations. The [enumeration](fiftynine/closures.py) keeps a representative and both Smith pairs for every outcome. This proves sixteen is the shortest simultaneous realization on this link, even when counts could have varied.

## A decision after a hidden prime

Suppose an observer knows the word and link. A second party knows the link, counts, precision menu and the allowed operations. It must choose which orientation gives the larger local group, either if tied. With $r$ active primes, a message **before** the prime is disclosed needs $2^r$ names. Restrict to strictly signed corners of the box for necessity. Opposite signs on any coordinate require different actions on that query. The sign string, with a fixed tie rule, suffices. **After** disclosure two names suffice and are necessary if $r>0$ in the worst case. With no active prime no message is needed. If exact signed differences are requested, the respective prices are $\prod_p(2n_p+1)$ and $\max_p(2n_p+1)$. These are fixed alphabets and the receiver has no other word-dependent reading. They do not charge for evaluating the products.

Keeping only an integer *total* group size over the specified prime powers retains the vector of sizes by uniqueness of prime exponents. A sum of approximate logarithms is a different observer. A common absolute determinant alone never orders a word and its reversal. For a stronger control on the data available even **before** the question, see [equal trace and knot closures](campaign59_colourbits.md).
