# Arbitrary precision and one physical inventory

[Ten observations](campaign62_observations.md) · [Verifier](sixtytwo/observations_digits.py) · [Inventory and shift tests](../artifacts/campaign62/observations_digits.json)

## No first extra physical factor

Let $Z$ be distinct integer zeros with required precisions $n_z\ge0$ at the prime 5, and allow any number of alternative integer marks $T$ outside $Z$. Use the [LXI inventory](campaign61_observations_digits.md). Purchase distinct factors $X-z$ before the mark is known. After disclosure use any subset of them and multiply by a nonnegative power of 5. Minimize the valuation at the selected mark subject to all zero requirements. Define $d_t$ as the fewest factors attaining the best value at $t$ in isolation. Then the optimum **shared** inventory has size
$$
                              \max_{t\in T} d_t .
$$
There is no uniform precision assumption, residue assumption or depth limit. The statement even survives comparison against arbitrary integral polynomials paid by degree. It concerns a single disclosed mark. An entire vector of preset values is another problem.

Use $v=v_5$. Take $P_0=1$, and at stage $j$ append the unused zero $z_j$ minimizing $v(P_j(z))-n_z$, setting $P_{j+1}=(X-z_j)P_j$ and
$$
                 a_j=\max(0,n_{z_j}-v(P_j(z_j))) .
$$
Put $a_{|Z|}=0$. Each $5^{a_j}P_j$ meets every constraint by the choice of the next zero. Expand an arbitrary integral polynomial in the monic Newton basis, with the remaining multiple of $P_{|Z|}$ integral by monic division. At $z_j$ all later terms vanish. Earlier terms individually meet the precision by induction. Hence the coefficient of $P_j$ has valuation at least $a_j$. The valuation at $t$ for degree at most $d$ is at least
$$
             \min_{0\le j\le\min(d,|Z|)}(a_j+v(P_j(t))) .
$$
A single displayed term attains the bound. Taking the longest of the shortest attaining prefixes gives the purchase, and every purchase must serve the most demanding mark. This proof works for arbitrary primes.

### Even one setting on the original strip

Suppose all zeros and marks have the same residue modulo 5 and are pairwise distinct modulo 125. At fixed maximum degree $d$ one *setting* meets every separate optimum under the degree cap. In each class $i$ modulo 25 order the zero precisions from largest to smallest. If $u_i$ factors are used in class $i$, and $b$ is total number used plus scalar exponent, an unselected zero in $i$ sees $b+u_i$. Use the highest precisions first. Let $m_i(b)$ be the smallest number of deletions leaving maximum precision at most $b+m_i(b)$, permitting the empty remainder. Increasing $b$ by one decreases $m_i$ by at most one, since a further deletion at the old price suffices. Thus $b+m_i(b)$ never decreases.

Take the smallest $b$ with $\sum_i m_i(b)\le\min(b,d)$. Using exactly these deletions and the surplus scalar gives no larger valuation on **every** mark than any competing choice of degree at most $d$. Now use $d=\max d_t$ from the preceding proof. This gives one setting on a minimum inventory, although a cheaper setting can suffice for one mark alone.

Across 192 distinct historical subsets and all precision words on 2 and 4, exhaust all subsets against marks 101 and 141. With the original multiplicities there are 47,130 cases where individual minimum lengths differ. Even the shortest sufficient common inventory was usable as one greedy prefix throughout this test. Going deeper, take zeros 226 and 116 of precisions 2 and 1. Using $25$ or $X-226$ gives the separate optima 2 and 1 from just one stocked factor. No one setting attains both. The inclusion of the marks and the depth restriction matter.

## Keeping the selector

The two strict integer receipts are replayed through their original lengths 40 and 5, including both earlier modular tests. For each of the eight signed tails and twenty admissible shifts use every Boolean monomial of degree at most four in the eleven displayed output bits. The columns are full tables on all $2^{10}$ inputs. A joint read from several shifts permits linear combinations of these columns across shifts, with no cross-products between different outputs. The test inserts every column and reduces each of the ten input coordinates. It uses a small compiled C rank routine and checks the first pair against the Python elimination. Masks record the inputs that cannot be read. All 160 individual failures recur. The same two shifts 111 and 263 serve all selector-one tails when the selector is fixed there.

Price a freely chosen menu on the whole input, still with separate polynomials. Of the 190 possible pairs, the counts that work for the eight tails in order are **1, 5, 2, 0, 0, 0, 0, 0**. In the first row the only choice is $1463,1633$. In particular no pair serves every input on every tail, even permitting a different choice on each tail. Yet one common third letter **1633** appended to the old $111,263$ serves all of them. The [independent polynomial test](../test_composition62_observations.py) inserts just those three lists in Python and reduces all ten coordinate columns. Thus the shared minimum is exactly **three**, with individual prices $2,2,2,3,3,3,3,3$. For fixed selector, $111,263$ serve every shifted tail and the [unshifted polynomial](campaign60_observations_digits.md) already handles selector zero. Removing this free disclosure changes a real price. The result does not price monomials mixing the outputs of two different observations, or force the polynomials themselves to be shared between distinct tail words.
