# How many closed paths certify the fixed space?

[Meridians](campaign61_meridian.md) · [Prediction](sixtyone/meridian.md) · [Pair code](sixtyone/meridian.py) · [Pair ledger](../artifacts/campaign61/meridian.json) · [Word code](sixtyone/meridian_tariff.py) · [Word ledger](../artifacts/campaign61/meridian_tariff.json) · [Tests](../test_composition61_meridian.py)

## What is paid

In the diagonal pencil there are $b$ blocks of sizes $n_i$. On a character the phase tuple $s$ belongs to
$$
          V=\{s\in(\mathbb Z/d)^b:\sum_i s_i=0\}.
$$
A word with winds $w_i$ tests $\sum w_i s_i=0\bmod d$. It is immaterial which representative of $w$ modulo the all-ones vector is used. Even if a block is at infinity all such words are available by subtracting its coefficient.

We charge one per selected closed path and ask that the common fixed space of the selected paths equal the true fixed space on the specified class of inputs. Equivalently a receiver can ask whether a hidden vector returns under each chosen path, with the zero vector allowed. Distinct characters cannot cancel a failure of vector equality. Adaptive queries cannot improve the worst case, since the path followed by the all-yes answers must already give such a certificate. An oracle that exposes the entire phase support or the full vector in advance would change this task. If the class and its block phases are known, checking the formula costs no transport queries. To exhibit a failure for that particular vector one moving meridian suffices. Here the transported object is a class, with the reference frame held fixed.

For comparison also charge one per individual block meridian, allowing the meridian at infinity. Counting each elementary letter of a word separately can never beat this latter price, since one can test every letter in a proposed word instead.

## Full primitive space

For $d=2$ only the all-ones primitive character occurs. The price is zero for all even blocks and one otherwise. For $d≥3$ a singleton makes one meridian sufficient. It moves every primitive character. When all $n_i≥2$ the price is **$b-1$** even for compound words. Two nonzero residues already realize every sum modulo $d$, so all block sums occur subject only to total zero. Every such primitive character is present by the residue basis. Fewer than $b-1$ additive readings leave a nonzero kernel by cardinality. A missed character also yields a missed rational Betti subspace by taking the sum of its conjugate eigenspaces. It need not be of Hodge type.

## Rational algebraic classes

Use complementary-pair characters throughout the lower bounds. Given $N/2$ coordinate pairs and exponents opposite on each pair, the corresponding component occurs in the primitive projection of an actual linear cycle $x_i=\exp(\pi\mathrm i/d)x_j$ on the Fermat hypersurface. Pair with the complementary residue using [Villaflor Loyola, Corollary 8.4](https://arxiv.org/pdf/1812.03964#page=20). Summing the diagonal character projectors over the unit orbit gives a rational group-algebra element, since the coefficients are Galois-invariant sums of roots of unity. Applying it to the plane gives a nonzero rational algebraic vector. If the chosen readings kill $s$, they kill every unit multiple. If $s\ne0$, some meridian still moves the vector. This passes from a finite character obstruction to an actual rational test, without requiring the plane to descend to the rationals.

For $d≥3$ with no singleton the **individual-meridian** price remains $b-1$. Any two untested blocks allow a paired character with nonzero sums only there. Make each even block from opposite pairs and pair odd blocks together. In each odd pair put $1,1,-2$ in one and the opposite triple in the other, filling any remaining slots by opposite pairs. If both untested blocks are odd, pair them with each other. Exchange two unequal entries between the two untested blocks. Such entries exist even at $d=3$ under this choice. This produces the claimed obstruction. A singleton still permits one test. If the only singleton is the block at infinity and one bans its meridian while allowing **only single finite** ones, the price rises to $b-1$. To hide the motion at that singleton and one untested odd block, use an opposite pair across them and fill the rest as before. If the other untested block is even, there is a further odd block. Put $1,1,-2$ in that block, $-1$ in the singleton and $-1,2$ in the untested even block. Fill the rest as before. This explains the role of the path menu.

### Composite degrees and large primes

For the rest assume all sizes at least two. For composite $d$ pick any prime $p\mid d$, $p<d$. **Every** $p$-torsion tuple in $V$ is realized by complementary pairs. First assign one extra position in each odd block by pairing odd blocks, using $\pm d/p$. Fill all but two remaining positions per block by internal opposite pairs. The residual tuple still has total zero in the subgroup of order $p$.

Partition the residual list into minimal nonempty zero-sum sublists. Each has length at most $p$, since its partial sums before returning are distinct. Order a sublist on a circle. Choose successive edge labels with consecutive differences equal to the prescribed residues, and shift every label by one common residue so that none is zero. This is possible since the circle has fewer than $d$ edges. At each vertex use the outgoing label and the negative incoming label. The block has the right sum and every edge pairs complementary entries. A length-one circle gives an internal opposite pair.

On this $p$-torsion space any $b-2$ words leave a nonzero kernel. Thus $b-1$ is sharp even for rational algebraic inputs and arbitrary compound tests. The same proof works for prime $d=p>b$, since all circles then have length less than $p$. At $d=4$ on four two-coordinate blocks only 62 of the 64 primitive tuples occur by complementary pairs. Yet all eight two-torsion tuples occur. The exact reading price is still three. This illustrates why having every tuple and needing the full price are distinct assertions.

### The first prime exception

At odd prime $d=p=b$, first suppose all blocks have size two. Every nonconstant zero-total tuple is realized. Indeed a minimal zero-sum list of length $p$ would have its $p$ pre-return partial sums taking every value. Interchanging any adjacent two entries changes just one partial sum. Minimality is a property of the multiset, so after the exchange these sums must again cover every value. Thus the two entries agreed. The only possible length-$p$ exception is constant.

Conversely no nonzero constant tuple can occur on a rational Hodge input. Some unit conjugate has all sums equal to 1. In two nonzero slots the ordinary sum must then be $p+1$. The sum over all coordinates is too large for middle type, which requires $p^2$. The one-dimensional constant subspace can therefore be left in the kernel. Differences $s_i-s_1$ for $2≤i≤p-1$ suffice because the final entry follows by total zero. Fewer leave at least a two-dimensional kernel and miss a realizable nonconstant tuple. The sharp price is **$p-2$**.

With more slots at the same $b=p$, every tuple returns. If odd blocks occur, pair their extra slots as before, varying the two opposite nonzero entries on one such pair. At most one choice makes the residual tuple constant, by holding any third block fixed. If all sizes are even, use internal pairs as before. For a nonzero constant residual $a$, split one block of size at least four into two with sums $2a,-a$. Use the circles $(-a,a)$ and $(2a,a,\ldots,a)$ with $p-2$ copies of $a$. Both are short. This proves sharp price $p-1$ in the larger ambient dimension.

At arbitrary prime degree there is a finite exact procedure. For prime degree the rational Hodge characters are generated by complementary pairs, by the Ran–Shioda result on Fermat varieties, see [Notes on the Hodge conjecture for Fermat varieties, §2](https://www.cambridge.org/core/journals/experimental-results/article/notes-on-the-hodge-conjecture-for-fermat-varieties/214625A5A650A760059F9C06D92A196D). Form the paired tuples by removing two slots and assigning opposite nonzero residues to them recursively. Let $L$ be their set. Compute
$$
     h=\max\{\dim H:H≤V,\ H\cap L\subseteq\{0\}\}.
$$
The exact answer is $b-1-h$ by taking the annihilator of $H$ and applying the converse kernel argument. Zero may be omitted from $L$ without affecting the formula. This finite subspace optimization is not a closed formula for every block pattern. For the cubic comparison below the pairing description follows directly from the middle degree, so no general generation theorem is needed.

## Cubic loop words are measurements of equal-size subsets

Take $d=3$ and $b$ two-coordinate blocks. Identify the residues with $0,1,-1$. A rational Hodge character has equally many coordinate entries 1 and $-1$ by the middle degree. Conversely it can then be paired. A block with two equal entries has sum the negative of that entry. A mixed pair has sum zero. Thus $L$ consists exactly of the **balanced** signed vectors, with as many $1$ as $-1$. Any such vector is the difference of two equal-size Boolean subsets. Every such difference is balanced.

This gives an exact two-way transfer. Put the word winds in the rows of a matrix $W$. Their common fixed space is correct on rational algebraic classes precisely if the map $A\mapsto W\mathbf1_A$ is injective **within every cardinality layer**. A collision gives a missed character and therefore a rational sum of plane translates. Conversely every missed rational vector has a moving character, giving two colliding sets. In particular with $r$ words,
$$
            3^r≥\binom b{\lfloor b/2\rfloor}.
$$
The price does not require distinguishing arbitrary histories across layers. The formula uses labelled positions and componentwise addition modulo three.

| Blocks | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Full primitive or individual meridians | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 |
| Rational algebraic, compound words | 1 | 1 | 2 | 3 | 3 | 4 | 5 | 6 | 6 | 7 | 8 | 9 | 10 | 10 | 11 |

For the cubic fourfold on three pairs, just $s_1-s_2$ suffices. For the cubic sixfold on four pairs use $s_1-s_2$ and $s_2-s_3$. The [full archive](../artifacts/campaign61/meridian_tariff.json) records the loop coefficients, cardinality-layer checks and a pair colliding on deletion of **each** loop. In contrast the sixfold partitions $(2,2,4)$ and $(2,3,3)$ both realize every one of the nine primitive phase tuples by paired characters. The block capacities matter.

### Derivation of the tariff table

Let $h$ be the dimension left unmeasured inside $V$. A basis for that subspace gives an $h\times b$ matrix $G$ of row generators. The requirements are that every row sums to zero modulo three, and every nonzero linear combination, lifted entrywise to $0,\pm1$, has **nonzero ordinary sum**. The first possible lengths for $h=1,2,3$ are exactly $3,6,10$. Witnesses, with each successive group a fresh matrix, are
$$
 \begin{pmatrix}1&1&1\end{pmatrix},
 \qquad
 \begin{pmatrix}
 1&1&1&0&1&-1\\0&0&0&1&1&1
 \end{pmatrix},
 \qquad
 \begin{pmatrix}
 0&0&0&0&0&1&1&-1&1&1\\
 0&0&1&1&1&0&1&1&-1&-1\\
 1&1&0&1&1&0&0&0&1&1
 \end{pmatrix}.
$$
Check all $3^h-1$ nonzero combinations, then append zero columns for longer lengths. The first bound follows from divisibility by three. To exclude $h≥4$ through length ten it suffices to pad to ten and apply $3^5<252$.

Here is a short lower proof for the other two thresholds. Work at the shortest possible length for $h$. There is no zero column and no pair of opposite columns. Their deletion leaves every signed sum unchanged and cannot reduce rank, since any resulting zero combination would have had ordinary sum zero before deletion.

Index the $(3^h-1)/2$ projective directions in $\mathbb F_3^h$ by representatives $u$ with first nonzero entry one. Let $m_u$ be signed multiplicity of the columns on that line and
$$
     A_{v,u}=\operatorname{lift}(v\cdot u),\qquad A m=3w .
$$
Each $w_v$ is a nonzero integer. Orthogonality gives $AA^\top=3^{h-1}I$, because over the full space two independent dot products are uniform and the signed lift changes sign on opposite representatives. Consequently
$$
      \sum m_u^2=3^{3-h}\sum w_v^2 .
$$
Shorten at one column direction by restricting to linear combinations vanishing on that direction and deleting all its occurrences. This leaves an admissible space of dimension $h-1$.

At $h=2$, the sum of squares is at least 12 and every multiplicity is at most $b-3$. For $b≤5$ this is impossible. At $b=6$, each is at most three. The partition $(3,3)$ gives $\sum w_v^2=6$, impossible for four nonzero squares. The partition $(3,2,1)$ has square sum indivisible by three. The partition $(2,2,2)$ fails by shortening, since the four remaining nonzero entries can have no signed sum both nonzero and divisible by three. The only possible pattern is $(3,1,1,1)$. Choose the repeated column as $(1,0)$. Orient the other coefficient axis so the second row has three positive signs, forced by its ordinary sum. The final three columns then have first entries $0,1,-1$ in some order. This proves uniqueness up to row basis and column permutation.

At $h=3$, suppose $b≤9$. Shortening gives multiplicities at most three. If every multiplicity is at most two, the sum of squares is at most 17, and equals a sum of thirteen nonzero squares. Only 13 and 16 are possible. At 13, $m=A^\top w/3$ has no zero position, because each numerator is a sum of nine odd signs. This would require at least thirteen columns. At 16 there must be four double columns and no singles, since the total length is at most nine. Every $w_v$ would then be even, impossible.

A triple column therefore occurs and shortening leaves exactly the unique length-six matrix above. Choose the last coordinate of the repeated direction to be one and its first two coordinates zero. The six other columns have third coordinates $a,b,c,d,e,f$ with sum zero modulo three. On rows $(x,y,1)$ the ordinary sum is
$$
      3 + \sum_{u=a,b,c}\operatorname{lift}(u+x)
        + \operatorname{lift}(d+y)+\operatorname{lift}(e+x+y)
        + \operatorname{lift}(f-x+y),
$$
where the first sum counts multiplicity. There are exactly $3^5=243$ possible lifts. The number of $(x,y)$ making this zero is one, two, three or four, for respectively 63, 162, 9 and 9 lifts. Every lift fails.

For a direct proof call the first sum $P(x)$ and the last three terms $Q(x,y)$. If $d+e+f=0$ modulo three then for one $x$ the three unshifted entries of $Q$ are all equal and for the other two $x$ they are all distinct. Thus at that first $x$, $Q$ takes $-3,0,3$. Avoiding zero in the full expression requires $P=3$ there. This forces $P=-3$ at some other $x$ where $Q=0$. Otherwise $d+e+f$ is nonzero modulo three and $a+b+c$ has the opposite residue. In a triple of nonzero sum modulo three, two entries agree and one differs. As the common shift varies, the ordinary signed sums are either $-2,1,1$ or $-1,-1,2$, according to the residue. Choose $x$ minimizing $P$, then $y$ minimizing $Q$ at that $x$. Their minima sum to $-3$. This completes the exclusion and proves the table through ten.

### The fourth threshold

The [four-dimensional replay](sixtyone/meridian_four.py) and [signed multiplicity ledger](../artifacts/campaign61/meridian_four.json) give **fifteen** as the first length admitting four independent unmeasured directions. Append five zero slots to the three rows displayed at length ten. Adjoin the row
$$
          (0,0,0,1,-1,0,1,-1,0,1,1,1,1,1,1).
$$
The 80 nonzero combinations give absolute signed sums 3, 6, 9 with multiplicities 46, 26, 8. This yields ten closed words for fifteen blocks. The word ledger verifies all 32,768 Boolean subsets by layer. The fifth dimension cannot occur at or below fifteen by shortening.

To prove minimality, suppose the first length were at most fourteen and use its matrix with no zero or opposite columns. If there are no repeated directions, the signed-square formula at $h=4$ gives $\sum w_v^2=3b$ for 40 nonzero integer squares. This is impossible through $b=14$, since the first possible sums are 40 and 43. Hence some direction repeats $r≥2$ times. Put it at $(0,0,0,1)$, shorten there and remove those $r$ columns. The three-dimensional matrix left has $10≤n=b-r≤12$ columns. No column is zero, but opposite pairs are now possible. Remove opposite pairs temporarily. At least ten positions must remain, so at most one pair was removed.

For the resulting length $l$ record signed multiplicities on the thirteen projective directions. Choose three independent directions successively, each with greatest multiplicity outside the span of those already chosen. Transform their **actual signed columns** to the three coordinate vectors. Thus the first three multiplicities are positive $a≥b'≥c$, with $a≤l-6$ by shortening. The two other directions on the first two axes' plane have absolute multiplicity at most $b'$, the remaining eight at most $c$. Enumerate every integer list satisfying those bounds with absolute sum $l$. Keep exactly those where all thirteen projective signed sums are nonzero and divisible by three.

| $l$ | Lists | Retained |
|---:|---:|---:|
| 10 | 65,434 | 11 |
| 11 | 129,032 | 21 |
| 12 | 262,822 | 67 |

These are lists with possible symmetry duplicates. If one opposite pair was removed, reinsert it on any of the thirteen directions at $l=10$. This restores every possible shortened matrix up to basis and coordinate permutation. In particular no equality of the two restored heights is assumed.

Lift by assigning a fourth coordinate to each of the $n$ columns. By subtracting a linear combination of the first three rows from the fourth, normalize one entry over each coordinate vector to height zero. The final height is determined by the row sum including the $r$ ones. This gives $3^{n-4}$ trials per candidate. For every $10≤n≤12$, every $2≤r≤14-n$, include the restored-pair cases when $n=12$. Each trial must pass the 27 combinations with last coefficient one. This exhausts the remaining directions up to sign. **All 1,493,721 trials fail**, including 938,223 with a restored pair. This proves the claimed threshold.

### An open fifth threshold

A first test at the next dimension is positive. Fix the displayed fifteen-column witness. Append $r$ zeros to each row and choose a fifth row ending in $r$ ones. Normalize the four heights on zero-based columns $0,2,5,10$ to zero and enforce the total sum. Of the $3^{10}$ height choices none works at $1≤r≤5$, then 360 work at $r=6$, 6,300 at seven and 22,030 at eight. The [ledger](../artifacts/campaign61/meridian_four.json) gives a length-21 matrix. Thus $b_{\min}(5)≤21$. The progression $3,6,10,15$ is proved for the first four dimensions. The fifth value 21 is only an upper bound.

The lower side benefits from a return to the digits experiment. **The first possible length is at least seventeen.** If length sixteen worked, shortening would force every column direction to occur at most once by the proved fifteen-column threshold. Thus $\sum m_u^2=16$ and $\sum w_v^2=9\cdot16=144$ for 121 nonzero integer squares. The excess over 121 is 23. Modulo three it is twice the number of $w_v$ divisible by three, and each such term costs at least eight excess units. Hence precisely one projective direction has signed sum divisible by nine.

But that next digit is a homogeneous cubic over $\mathbb F_3$. Write the sixteen columns as integral linear forms $L_j$ with coefficients $0,\pm1$. Their sum is coefficientwise divisible by three, so $P=\sum L_j^3/3$ has integer coefficients by the multinomial theorem. Since $z^3\equiv\operatorname{lift}(z)\bmod9$, $P$ records the ordinary signed sum divided by three, modulo three. On **every** four-dimensional linear subspace there must be a nonzero zero of $P$. Indeed $\sum_x(1-P(x)^2)$ over that subspace vanishes modulo three. Each monomial has degree at most six, too low for positive even exponents in all four variables, so its sum vanishes. The zero vector alone cannot account for this. A four-dimensional subspace avoiding the sole proposed projective zero gives a contradiction. This proves $17≤b_{\min}(5)≤21$ and the entry for sixteen blocks.

For the next test shorten the fifth dimension at a maximal repeated direction, retaining the zero-free lower-dimensional projection and every opposite pair that can reappear with distinct heights. In reverse start from proposed compressed readings of equal-size subsets, build their loop words and test the hyperplane-section problem on actual orbit sums. A perturbation to a block with three slots changes the realizable tuples and should be tested separately.
