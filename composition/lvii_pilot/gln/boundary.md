# A common witness can first fail at any prime-power number of tests greater than two

[Simultaneous conditions](langlands.md) · [Global characters at a finite sample](global_sample.md) · [Search and common decisions](flags.md) · [A different local obstruction](pencil.md) · [Counting program](boundary.py)

**At unit ranks every proper subset of the prescribed twist observations can come from one pair of actual inputs, while the full family cannot.** The inputs can be chosen as finite-order characters at a split fibre. With ranks allowed to grow, the exact condition for a common integral tensor is that **each slot rank is divisible by the characteristic**. If the tensor requirement is dropped after grouping the labels, the answer changes. In characteristic two even the original unit ranks pass that weaker integral test.

Here is a derivation for this review. It gives a finite-sample analogue of a quantifier in the Langlands arguments. No failure of a Langlands assertion is implied. In particular this question does not have the global system of witnesses and the additional twist hypotheses in the [separation proof](separation.md).

## The experiment

Let $V=\mathbb F_p^r$, $q=p^r>2$, and use $V^*=V\setminus\{0\}$ for the **nonzero labels** in this note. Identify the character group with $V$ by the dot product. Set $\zeta=\exp(2\pi i/p)$, $\chi_k(i)=\zeta^{k\cdot i}$, and write $\delta$ for one copy of $1$, $P$ for the list of all $p$-th roots, $\nu=P/p$ for the uniform rational list. Addition and multiplication below are multiset union and the list of all pairwise products. Thus $P^2=pP$.

Take two lists $X_i,Y_i$ at each label $i\ne0$, of lengths $s,t>0$ respectively. For test $k\in V$ apply the same twist to both slots. Request the following observation at **each** of the $q$ tests.

\[
 \left(\sum_{i\ne0}\chi_k(i)X_i\right)
 \left(\sum_{j\ne0}\chi_k(j)Y_j\right)
      =st\,\{q(q-2)\nu+\delta\} . \tag{1}
\]

Here $\chi_k(i)X_i$ scales every root of $X_i$. The right side has integer multiplicities, length $(q-1)^2st$, and first power sum $st$.

### Deleting any one test

For missing test $h$, take at $i$ exactly $s$ copies of $\chi_{-h}(i)$ and in the second slot $t$ copies of the same root. For $k\ne h$ each normalized slot is $q\nu-\delta$ by the equal fibres of a nonzero linear functional. Its square is $q(q-2)\nu+\delta$. Test $h$ instead sees only roots equal to one. **One choice works simultaneously on all remaining tests.** At unit ranks this [choice is unique up to inverse rescaling](leave_one.md). This is stronger than producing a witness for each test in isolation.

### Rational and integral solutions

Choose $u\ne0$. At every position put $\nu$ in each normalized slot except for $\delta$ at position $u$ on the left and $-u$ on the right. After twisting, the two lists are
\[
  (q-2)\nu+\chi_k(u)\delta,\qquad
  (q-2)\nu+\chi_k(-u)\delta .
\]
Their product is the required normalized output. Multiplication by $s$ and $t$ gives positive rational solutions for all ranks. It gives integral solutions if $p\mid s$ and $p\mid t$.

The following table concerns all $q$ tests together.

| Required witness | Exact condition |
|---|---|
| Nonnegative rational lists in each slot | Always |
| Nonnegative integral lists after grouping pairs by $i+j$, with the prescribed group sizes | $p\mid (q-2)st$ |
| Integral lists in each of the two slots | $p\mid s$ and $p\mid t$ |

For the middle row the desired list sizes at labels $0$ and $w\ne0$ are $(q-1)st$ and $(q-2)st$, respectively. Call the grouped lists $Z_w$. All roots are in $\mu_p$ because of the test $k=0$. Take the first power sum in (1). Orthogonality in the index $k$ forces $p_1(Z_w)=st\,1_{w=0}$. An integral combination of $p$-th roots has zero sum precisely when its coefficients are constant, by the cyclotomic polynomial $1+x+\cdots+x^{p-1}$. Thus the only possible histograms are
\[
     Z_w=(q-2)st\,\nu+st\,1_{w=0}\delta.
\]
They do give all the observations. These lists also arise by adding the products within each group in the rational construction.

## Why enlarging only one slot can never suffice

The roots in the separate inputs need not initially be roots of unity. At $k=0$ every product lies in $\mu_p$. Taking any root from the first slot and transferring a common scalar to the other slot puts **all** the roots in $\mu_p$ without changing any reading. Positivity is used here.

Put $a_i=p_1(X_i)$, $b_i=p_1(Y_i)$ for $i\ne0$, and $a_0=b_0=0$. Use convolution in $\mathbb Z[\zeta][V]$ with unit $e_0$. Fourier inversion of the first power sums now gives

\[
                            a*b=st\,e_0. \tag{2}
\]

Suppose $p\nmid s$. Modulo $\pi=1-\zeta$, the coefficients belong to $\mathbb F_p$. Then $a\equiv s(J-e_0)$ where $J=\sum_{i\in V}e_i$. This is a unit with inverse $-s^{-1}(J+e_0)$ since $J^2=qJ$ vanishes modulo $\pi$. Consequently $a$ is invertible over the localization at $(\pi)$ by the determinant of its multiplication matrix. Its inverse must have **zero** coefficient at the origin by (2), even if $p\mid t$. For odd $p$ the residue $-2/s$ of that coefficient already contradicts this.

For $p=2$ work over $\mathbb Z_{(2)}$ and put $c=a^{-1}$. Every nonzero-index coefficient of $a$ and $c$ is odd. If $c_0=0$, then for each $x\ne0$
\[
                  (a*a)_x\equiv 2\pmod4.
\]
Indeed the summands split into $(q-2)/2$ identical pairs of odd products after removing the two terms involving zero. This number of pairs is odd since $4\mid q$. The coefficient at zero in $(a*a)*c$ is therefore $2\bmod4$, whereas that product is $a$ and $a_0=0$. This gives the missing contradiction. Interchanging the slots proves the two divisibilities.

The binary obstruction has a short independent check for unit ranks. Each Walsh coefficient of $a$ would be an integer dividing one. Parseval would give total squared mass $q$, although the $q-1$ nonzero entries of $a$ give $q(q-1)$.

## Four consequences for the project

* **Search and incidence.** At ranks failing the last condition the simplicial complex of compatible test sets is exactly the boundary of the $(q-1)$-simplex. Its reduced integral homology is one copy of $\mathbb Z$ in degree $q-2$. In particular the minimum certificate of failure really has $q$ observations. For any proposed uniform bound on the arity of a compatibility check, even fixing $p=2$ gives a larger obstruction by increasing the label set. This statement concerns this family with growing label sets.
* **Directions and folds.** At $q=4$, one entry per position and three nonzero positions, every test asks for five plus signs and four minus signs. Grouping by $i+j$ gives the four integral histograms $(2,1),(1,1),(1,1),(1,1)$. Their separate validity loses the common tensor constraint. At $q=3$ each test asks for multiplicities $(2,1,1)$. Even the grouped integral test fails until one rank is a multiple of three. Both ranks must reach multiples of three to realize a product.
* **Arithmetic release.** From $s=t=1$, scaling both ranks by $p$ is the least common multiplier on the two slots. This multiplies the observed tensor by $p^2$. Scaling only one slot by $p^2$ has the **same output size** and still fails. This is a slot constraint. It does not compute a wire dimension. In a one-slot companion take **all** $q$ labels and require $sq\nu$ at each test. The omitted-test construction works verbatim. Fourier inversion forces each label to be uniform in a common solution, so the exact rank condition is $p\mid s$.
* **The actual Langlands input model.** Label the $q-1$ siblings of a completely split place by the nonzero vectors, without imposing a group law on the labels. For each $k$ prescribe the values $\chi_k(i)$ at the siblings for a global twist. For a given deletion use the construction above to prescribe the inputs. The [global character prescription](global_sample.md) realizes each row and each input slot by finite-order characters or their isobaric sums, at any fixed finite set of such samples. The twists remain fixed across deletions. The witnesses vary with the omitted test. Already one fibre forbids a common integral pair. This works whenever the indicated degree and split fibres are available. No assertion identifies all their Satake systems outside the protected places. The degree $q-1$ here need not be prime. A separate construction below accommodates the prime cyclic degree of the source.

At $q=2$ the only nonzero label is twisted twice and those twists cancel. All-one inputs satisfy the full prescription at every rank. The excluded endpoint is essential.

The contrast with [one marked summand](one_variable.md) is informative. A handful of tests can identify a chosen summand under strong hypotheses. The number of tests needed to refute simultaneous realization of a proposed family can be arbitrarily large.

[Checks](../../../artifacts/campaign57_pilot/gln_boundary.json) include full histograms, explicit simultaneous solutions after the rank changes, residue checks and direct enumeration of all unit-rank pairs up to a common scalar for $q=3,4,5,8$. The proofs above are independent of these finite tests.

## Unbounded arity even at prime cyclic degree

The [induction step](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Functoriality/SmallRank/AutomorphicForms/SolubleTransfers/HeckeCharacterAction.lean#L360-L405) has prime degree. Taking $d=q-1$ alone would give no unbounded family in that setting. We can retain **unit ranks, prime cyclic degree and all $q$ tests** for every *odd* prime power $q$. This is a separate finite-sample construction.

Choose a prime $d=nq-1$ with $n\equiv1\bmod p$. Such primes exist by [Dirichlet's theorem, Theorem 18.1](https://math.mit.edu/classes/18.785/2021fa/LectureNotes18.pdf#page=1) on the progression $q-1\bmod pq$. For example $(q,d)=(9,89),(27,107)$. To realize a cyclic extension of this degree take $k=\mathbb Q(\zeta_d)$ and $K=\mathbb Q(\zeta_{d^2})$. The relative Galois group has prime order $d$. Rational primes congruent to one modulo $d^2$ supply completely split fibres by [the cyclotomic Frobenius calculation](https://math.mit.edu/classes/18.785/2021fa/LectureNotes21.pdf#page=2).

Label the $d$ siblings by $n$ copies of $V$ with **one** zero removed. The positions are still distinct. Give repeated labels equal twist values. At each test ask for
\[
                     nq(nq-2)\nu+\delta .
\]
Deleting test $h$, prescribe $\chi_{-h}$ at all positions in each slot. Each remaining test sees $nq\nu-\delta$ in a single slot and hence the specified product. The coefficients are integers. The all-test obstruction survives. The size at grouped label $w\ne0$ is now $q n^2-2n$, since two batches of $n$ pairs have been removed from the original $q n^2$. The full tests would force its first moment to vanish. The size is $-2\bmod p$, contradicting the vanishing criterion. The argument allows the putative joint witness to use *different* inputs at every repeated label.

Thus the arity is unbounded already on the prime-degree split-fibre input geometry. The proof does not claim that these observations fulfill the additional transfer hypotheses. Neither the per-slot divisibility theorem nor facet uniqueness for the original labeling is being assumed for the repeated labeling.
