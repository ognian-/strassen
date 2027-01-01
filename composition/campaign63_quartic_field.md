# The field of a linear measurement and the exact price of changing it

[Study](campaign63_quartic.md) · [Classification of every linear reading](campaign62_quartic_linear.md) · [Vertex names](campaign63_quartic_glue.md#ordered-vertices-over-the-original-constants)

The common-boundary calculation predicts a second place where adjoining $\sqrt i$ matters. Let $k\subset\mathbf C$ be any field. Allow **every** hyperplane defined over $k$, charging only the field of the equation. Let $W_k$ be the sum of their rational Hodge support spaces on the fixed Fermat quartic sixfold.

| Constants for the equations | $\dim W_k$ | Missing | Least extra cones over $\mathbf Q(\zeta_8)$ if this whole stock is installed |
|---|---:|---:|---:|
| $i\notin k$ | 910 | 197 | 6 |
| $i\in k$, $\zeta_8\notin k$ | 1036 | 71 | 5 |
| $\zeta_8\in k$ | 1107 | 0 | 0 |

These are field and marginal purchase prices. They leave the cost of the initial stock out of the last column. The dimensions are also over any complexification of the rational Betti test. The normalization of individual generators in primitive residues can still involve other constants.

## Which words remain invisible

Use balanced words on eight sites, with entries $-,0,+$ denoting exponents $0,1,2$. On the dual side write $a(v)$ for the value on a word. When $\zeta_8$ is absent, opposite fourth powers within a coefficient block are impossible. Their ratio would give an eighth root of order eight. The only possible generators are products of the Vandermonde triples of LXII. Each already belongs to the space supplied by one of its triple blocks, since the remaining factor has the required degree on the other five variables. We may therefore take all hyperplanes active on just three sites.

If $i\in k$, the phases of each variable in the triple can be chosen independently among fourth roots. Their Fourier projections resolve all six permutations of the exponents $0,1,2$. A word is detected exactly when it has all three symbols. This misses precisely the all-zero word and the seventy balanced all-sign words. If $i\notin k$ only the signs of the coefficients can vary. The middle exponent of a triple can still be isolated by signed sums. The two remaining terms have opposite signs and give a difference of words under the exchange of $+$ and $-$. Thus for every nonempty proper zero set $T$ of even size the values must be constant on the words with that zero set. Indeed using just one chosen zero allows all transpositions of unlike signs on its complement. Conversely such constancy annihilates all triples. Denote the common value by $a_T$ and put $a_{\{0,\ldots,7\}}$ equal to the all-zero value. There are $127$ nonempty even zero sets and seventy independent all-sign entries. This proves the first two ranks. The third follows from the actual [twelve cones](campaign62_quartic_linear.md#a-twelve-cone-certificate). In fact adjoining $\zeta_8$ permits every complex hyperplane reading up to equality of support spaces. Assign each block a different positive rational magnitude, then use its eighth-root ratios.

## Five further purchases when $i$ is present

On the 71 remaining entries, any cone gives the all-zero value by using zero on the six other sites. On all-sign entries its equation is
$$
                      a_{+,-}+\lambda^2 a_{-,+}=0,\qquad \lambda^4=-1.
$$
Buy a five-cycle on five of the eight sites. Every balanced all-sign word has both signs on that cycle. Direct its edges cyclically. There is a legal sequence of swaps, one per directed edge, moving a positive sign into a negative one at each step and returning the word to itself. For every initially positive site require the outgoing edge before the incoming, and at every initially negative site reverse that order. This orders the edges by an acyclic relation, since the only possible cycle would require all the signs the same. In the product of the five relations each gain is $\pm i$, so the total cannot be one. Every entry therefore vanishes.

Here is a lower bound also useful in the first field case. Draw the purchased edges as a multigraph. Give every component containing a cycle a constant sign. On each tree choose any desired number of positives, and weight their placements proportionally to $\prod_{j:\,+}\gamma_j$ for nonzero weights solving $\gamma_i=-\lambda^2\gamma_j$ along the oriented edges. These exist recursively. The resulting array on the all-sign words, zero elsewhere, solves every cone equation provided the numbers can add to four positives.

With at most five edges this balancing fails only if a cyclic component has at least five vertices. Indeed when cyclic components occupy at most four sites make all those sites positive. With more than four, five edges require exactly five cyclic sites and their component sizes must be $2,3$ or just $5$. In the first case give the two components opposite signs and finish on the remaining three sites. Thus at least five purchases are necessary, and any successful five must be a connected unicyclic graph on five sites.

## Six when even $i$ is absent

Whenever $T$ is a nonempty even zero set outside the purchased edge $e=\{j,k\}$, the old triple equations turn the cone test into
$$
             a_{T\cup e}=c_e\sqrt2\,a_T,\qquad
                   c_e=-(\lambda+\lambda^{-1})/\sqrt2\in\{1,-1\}.
$$
Every such assignment on the other sites is realizable by a balanced word. This is a different relation from the all-sign exchange.

Consider the only remaining possibility with five edges. If the unique cycle is even, including a parallel two-cycle, the graph is bipartite. Take a nonempty even zero set of size at least four meeting each edge in exactly one endpoint. A larger color class has three or four sites, and the isolated sites supply the required adjustment. A common value on this zero set escapes every test. If the cycle is odd, choose $\epsilon\in\{\pm1\}$ with $\epsilon=\prod_{e\ \text{on cycle}} c_e$. There exist signs $\sigma_j$ at the vertices with $\epsilon\sigma_j\sigma_k=c_e$ on every edge, by propagating along a tree and checking the last edge. Set all all-sign values equal to one, and use
$$
            a_T=(\epsilon\sqrt2)^{|T|/2}\prod_{j\in T}\sigma_j .
$$
This satisfies even the cone equations with no other zeros. Thus five always fail.

For six use the five-cycle $01,12,23,34,40$ and a second phase on $01$ with opposite $c_e$, for instance $\lambda=\zeta_8$ and $i\zeta_8$. All nonempty even sets omitting the two endpoints have value zero. Transfer this zero along the five cycle edges by toggling their two membership bits when equal. With the three outside bits fixed this reaches every allowed pattern of the required parity.

| Outside zero set | Five-bit patterns | Initial patterns avoiding $01$ | Rounds of toggles needed |
|---|---:|---:|---:|
| Empty | 15 | 3 | 2 |
| Even nonempty | 16 | 4 | 2 |
| Odd | 16 | 4 | 3 |

The [short check](sixtythree/quartic.py) closes precisely these three sets, excluding the empty total set. Once every $a_T$ vanishes the all-sign argument on the odd cycle applies unchanged. This proves the exact supplementary costs. In reverse, disclosing just which of the two vertices was chosen extends the original constants from $\mathbf Q(i)$ to $\mathbf Q(\zeta_8)$ for that naming task. It makes the required binary measurements available algebraically. Their incidence and their individual phases still have to be installed.
