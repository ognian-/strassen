# LV · How many prescribed entries force a divided row?

[Allowance two](campaign54_wirecarry.md) · [Least cuts](campaign54_wireprices.md) · [Service contract](campaign54_orders.md#the-cost-of-combining-answers)

## Before the service test

Use the ten-bit physical decoder of LIV. Keep its eight-bit affine relation and its 16-word remainder class. Choose an integral observation basis by scanning the ordinary rows in their existing order, retaining the rank increases modulo seven and then the carry. I expect at least one erasure for which ordinary alternatives need multiple payments, or cannot recover the lost row. Offer as supplements unused ordinary rows and, separately, carries obtained by changing the sign of one indicator with its compensating constant (replace $x_i$ by $1-x_i$ with the corresponding sign on its coefficient, then take least nonnegative residues for the affine coefficients). Count the required number of supplements and known single losses that need two or more of their answers. Preserve the spare answers as actual scaled integer combinations, including every omitted direction.

## Fourteen prescribed entries are necessary even against a forced recolouring

Use the [independent alphabets](campaign54_wirecarry.md#the-exact-effective-rows) of LIV. Ignore singleton positions. Study **minimum-price** decoders at allowance two, with strictly increasing positive label prices and a feasible prescription of nonzero entries. Within one block word the ground set $E$ has $N$ words. Write $b_i$ for the alphabet size minus one, $v=\sum b_i$ and
$$
 r=1+v+\sum_{i<j} b_i b_j,\qquad N=ar+m,\quad 0\le m<r.
$$
Write $r(A)$ for column rank of the constant, unary and pair rows modulo seven on $A$. Symmetry and [least cuts](campaign54_wireprices.md) give the optimal loads $r$ on each of $a$ labels and $m$ on the last if present. There are no duplicate uses. Every word belongs to exactly one label. A prescription forces some of these memberships.

**Theorem.** A prescription of at most fourteen entries forces a carry precisely when it contains fourteen entries on **one last label in one block word**, and their ordinary columns are dependent. Every smaller feasible prescription extends to an ordinary colouring at the same price. Equality is attained in the ten-bit physical decoder. Ordinary infeasibility cannot first arise at this size from the interaction of many independently harmless partial labels.

This is stronger than the least size of a carry-dependent set. A priori prescribing a few ordinary entries might have forced the other classes to absorb a dependence. The proof uses a restricted density estimate.

### A large class with a carry must leave room

Let a decodable class lose rank in the ordinary test. There is a divided row from an affine relation $g$ that increases rank. Such a relation must involve at least five positions by [LIV](campaign54_wirecarry.md#the-alphabet-boundary). If there are $k$ independent affine relations, carries add at most $k$ to ordinary rank. The products of $g$ with the $v$ unary indicators vanish on this class and are independent modulo affine rows on the full product. In fact if the linear coefficients of $g$ on the non-base letters are $u_i$ (vectors), a combination with coefficients $w_i$ would require
$$
 w_i\otimes u_j+u_i\otimes w_j=0
$$
for all distinct positions. At three nonzero positions this forces proportionality and the three ratios must vanish in odd characteristic. The rest vanish by pairing with a nonzero position. Thus the augmented rank is at most $r-v$. Only a final label can require a carry, and necessarily $14\le m\le r-v$.

Also $a\ge4$. Each of the six [minimal alphabet shapes](campaign54_wirecarry.md#the-alphabet-boundary) has this property. Increasing one alphabet or adding a new position cannot lower $N/r$. Indeed in that coordinate $r=r_0+b_i(1+v_0)$ with $r_0\ge1+v_0$ computed on all other coordinates. Finally $r-m\ge12$. This is automatic for $v\ge12$. The [short check](fiftyfive/forced.py) enumerates all integer partitions of $v\le13$, keeping shapes containing a minimal shape and meeting the remainder condition. The boundary 12 occurs.

### A cut gap

Under those conditions put $b=a+1\ge5$ and $f(A)=b\,r(A)-|A|$. Then
$$
              f(A)\ge13\qquad (7\le |A|<N).
$$
Any seven columns are independent. Indeed any nonzero relation annihilating indicators through degree $d$ needs support at least $2^{d+1}$. Restrict to two distinct nonempty letters in one varying position and use induction at degree $d-1$, starting with the constant row.

Suppose the gap fails. Among proper sets of size at least seven choose a minimum of $f$, breaking ties by least cardinality. It has at least $7b-12\ge23$ elements. We may choose a down-set, ordered by erasing non-base letters. To see this, greedily retain independent monomial evaluations on $A$ in graded lexicographic order, one indicator per occupied position. Discarding a monomial forces every enlargement to be discarded. Multiply its earlier representation by the added indicators. Conflicts vanish, repeats lower the degree and disjoint multiplication preserves the order. The selected monomials form a down-set of size $|A|$ since all words can be isolated. Treat their partial assignments as points with unspecified letters set to base. Evaluation on those points is triangular, and every outside monomial vanishes. Thus their quadratic rank is still $r(A)$.

Every different translate by a permutation of letters meets this down-set in at most six words. Otherwise submodularity gives a contradiction. The intersection has strictly higher value by the tie rule, and the union has at least the minimum even if it is the full set since $f(E)=r-m\ge12$.

In any coordinate of size $p$, all non-base slices must therefore be identical. Indeed transposing two such slices fixes at least a third of the words, because the base slice contains each of them. Write $c$ for their common size. If nonempty and different from the base slice, interchanging base with one of them gives overlap $pc\le6$. Delete the non-base slices in this coordinate. This drops at most $(p-1)c\le5$ words and at least one rank, contradicting minimality. Thus each coordinate is fixed at base or fully free.

On the resulting proper subproduct, write $v',r',N'$ for its parameters and $e'=r'-1-v'$. If it has at most two free positions, $r'=N'$ suffices. Otherwise restoring even one binary position gives
$$
 2N'/(r'+1+v')\le N/r<b,
 \qquad f(A)> b e'/2 .
$$
This suffices for $e'\ge5$ since $f$ is integral. With at least three positions and fewer than five edges only three binary positions are possible, giving $r'=7,N'=8$. This proves the gap.

### Extending all partial labels

Take a physical optimum satisfying the pins. If no class needs a carry there is nothing to prove. Otherwise the preceding bounds apply. Suppose the pinned sets $T_i$ are all ordinarily independent, with $t=\sum|T_i|\le14$. The usual [matroid partition test](campaign54_wireprices.md#any-loads-and-one-required-entry) after contracting them needs, for every set $A$ of unpinned words,
$$
          |A|+t\le\sum_i\min(c_i,r(A\cup T_i)),
$$
where $c_i$ are the optimal loads. When $r(A)\ge m$, the actual allocations suffice. Each full label is ordinary and the last contributes capacity $m$. For $|A|\le6$, label $i$ has incremental capacity at least $\min(|A|,(7-|T_i|)_+)$ by seven-column independence. These suffice since $7b-t\ge21$.

Otherwise $|A|\ge7$ and $r(A)<m$. If any pin is outside the ordinary span of $A$, the right side is at least $b\,r(A)+1$. The cut gap gives the claim. If all pins are inside, the same rank applies to $A\cup\bigcup_i T_i$. Its size is at most $(N/r)r(A)$ by averaging its intersection with a uniformly translated basis. This completes the extension. Conversely any ordinarily dependent pinned label in a feasible prescription needs a carry and has at least fourteen pins by restriction of the augmented test. Every proper subset of a minimal fourteen-pin example is ordinary.

For larger prescriptions there is also an exact test without assuming feasibility. For each label enumerate possible spans of the unary columns on that label. Permit only words whose unary column lies in the chosen span. Use the divided rows of its annihilator together with the ordinary rows to define a linear matroid on these words. Forbid other words and prohibit any pin on another label. Truncate at the prescribed load. Apply the partition test once per choice of spans. A success works because every supplied carry is valid on every chosen word. Conversely the actual spans of a feasible assignment occur among the choices. Compare with the ordinary contracted test to decide whether some carry is compulsory. This finite criterion can be large. The fourteen-pin bound avoids this search for the first obstruction.

## One lost reading on the ten-bit physical decoder

[Calculation](fiftyfive/forced.py) · [Data](../artifacts/campaign55/forced.json) · [Independent integer test](../test_composition55_forced.py)

Use the [named ten-bit partition](../artifacts/campaign54/wirebinary.json) with $18\cdot56+16$ directions. The first fourteen named words on the last label form an ordinary circuit. The carry
$$
      (\ x_1+\cdots+x_4+3x_5+3x_6+3x_7+x_8-3\ )/7
$$
gives rank fourteen on those columns and rank sixteen with the ordinary rows on the stated last class. Hence these pins attain the theorem. The verifier rebuilds the one-copy level maps, all eighteen ordinary integral corrections, and the final one with its carry. Level $Z$ remains separate. These checks cover all directions and levels by the [factorwise composition](campaign54_wirecarry.md#four-integer-readbacks).

Strip the common factor 49 for the service calculation. In the fixed greedy basis $B$, the fifteen ordinary rows have indices
$0,1,2,3,4,5,6,9,10,11,12,13,14,15,20$
from constant, bits, lexicographically ordered pairs, indexing from zero. The carry comes last. The determinant has magnitude **six**. Its modular readback needs the high-order indicator correction to give the integral identity. This distinction makes two erasure contracts meaningful.

* **Restore the reading.** Recover any one missing basis answer by an integer linear combination, keeping the original indicator correction. A lost supplement leaves the full basis.
* **Restore every direction directly.** Require the surviving measurements alone to span the integer lattice on all sixteen directions after any loss, including a supplement. For both contracts charge one scenario when restoring that lost *basis answer* requires more than one supplement. Surviving basis rows are available.

All offered extras are preinstalled before the erasure. The 41 unused ordinary readings and nine distinct additional carries yield 27 nonzero offers. For any alternate affine lift $g$ the actual reading is $7g=49(g/7)$. Ordinary rows alone cannot rescue loss of the original carry since their rank modulo seven stays fifteen.

| Extras | Sets restoring the reading | Sets restoring every direction directly | Least charged scenarios in the direct contract |
|---:|---:|---:|---:|
| through 5 | 0 | 0 | infeasible |
| 6 | 4 | 0 | infeasible |
| 7 | 1,037 | 277 | 1 |
| 8 | 13,104 | 5,304 | 0 |

All four six-offer solutions restore every lost answer individually, contrary to the forecast for the enlarged menu. One is $6,26,36,37,45,46$ in the archive's extra-row numbering. For direct restoration buy $2,20,31,36,37,45,46$. Only basis index 13 needs two supplements, using extra 31 minus extra 2 and a combination of the surviving old rows. The [archive](../artifacts/campaign55/forced.json) gives the coefficients and the eight-offer solution with no such surcharge. Requiring **all sixteen directions** to follow from one replacement together with the other fifteen old rows would be tighter still. Only three of the sixteen erased positions have any unit replacement minor.

### Exact service test

Put $C=6VB^{-1}$ for the extra rows $V$. If row $j$ is missing, a single offer $i$ suffices for that reading precisely when $C_{ij}$ divides 6 and every entry of its row, with $C_{ij}\ne0$. Indeed its coefficient must be $6/C_{ij}$, and the other coefficients must be integral. For the direct one-row replacement the determinant must be a unit, i.e. $|C_{ij}|=1$.

For arbitrary combinations, work locally. At primes outside 2 and 3, $B$ is a basis. For every $j$ some chosen $C_{ij}$ must be nonzero modulo the prime. Magnitudes are at most 21, so test through 23. This already forces offers 36 and 37 as the only suppliers for two columns. At $p=2,3$ the basis lattice has index $p$ locally.

* If all supplements are inside this lattice, the reading test needs some $C_{ij}$ nonzero modulo $p^2$ for every $j$. Direct restoration fails.
* Otherwise the combined lattice is full locally. After each loss of an old row require full rank modulo $p$, tested on each nonzero projective covector annihilating the surviving old rows. Each must see at least one supplement. For direct restoration require in addition two distinct suppliers outside the old lattice to survive a lost supplement.

These conditions suffice because lattice containment is local at all primes, equivalently by Smith form. The code enumerates subsets in increasing size under these tests. For both direct witnesses, Euclidean row elimination computes an integral inverse after every loss and checks its product on the full $49I_{16}$. The independent checks use column Hermite forms and explicitly reconstruct individual missing rows. This returns the matching experiment's one-reading obligation to a case where one must first identify the correct integral lattice.
