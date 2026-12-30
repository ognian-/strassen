# How much does taking real parts cost in the Hecke experiment?

[Automorphic measurement](automorphic.md) · [Complex two-axis case](global_twists.md) · [Explicit tests](real_traces.py) · [Data](../../../artifacts/campaign57_pilot/gln_real_traces.json)

There is an exact answer in **every arity** for rank-one inputs. The comparison extends the split-place operation behind [the GLₙ tensor product argument](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Functoriality/SmallRank/AutomorphicForms/SolubleTransfers/HeckeCharacterAction.lean#L360-L404). The allowed data here are local. This does not require the inputs at distinct places to be parts of a common global form.

## Contract and price

There are $k\ge1$ independent labelled inputs, each with two nonzero complex entries $a_{i,\pm}$. Recover all $N=2^k$ labelled products
\[
        x_\sigma=\prod_i a_{i,\sigma_i},\qquad \sigma\in\{\pm1\}^k.
\]
At a split rational prime $p$ of $\mathbb Q(i)$ a test twists each pair by the two conjugate-place values of one unitary Hecke character, forms the products $z_\sigma$, and returns all positive power sums $\sum_\sigma z_\sigma^j$, or just their real parts. One test is one such sequence. The first $N$ complex readings suffice for the complex result, the first $2N$ real ones for the real result. Required recovery is independent at every split place using the same fixed global twists. We allow unrestricted archimedean types.

| test | fixed list | fixed list tolerating $e$ erased tests | adaptive at one place |
|---|---:|---:|---:|
| complex | $k+1$ | $k+1+e$ | 2 |
| real | $k+2$ | $k+2+e$ | 2 |

The fixed prices already apply when every unknown is unitary. In that case $N$ real moments per test suffice because $\Re z^j$ is a polynomial of degree $j$ in $\Re z$ with nonzero leading coefficient. Taking the real part before forming a polynomial means real parts of its **power sums** here. Taking real parts of elementary coefficients is a different experiment.

### One independent obstruction per input

For any $k$ tests, mark a different axis in each. Fix its two phases so the two entries on that axis in its assigned test are opposite. Then that whole multiset agrees with its negative. Negating the first input negates the entire labelled answer. This proves the complex lower bound, even for freely chosen paired unit phases.

Use turns modulo one. The phase vectors of the unknowns and of any admissible twists have the form $E u$ where the row of $E$ at $\sigma$ is $(1,\sigma_1,\ldots,\sigma_k)$. Indeed take half the sum and half the difference of the phases of each pair. The common coordinate is the sum of all the half sums. Denote the twist parameters by $t_j$. In the preceding obstruction force $u_i+(t_i)_i=1/4$ for each assigned axis. There remains the common coordinate. Set $u_0+(t_{k+1})_0=1/4$. In this last test opposite vertices carry values $z,-\bar z$ for unitary unknowns. Thus negating all the products is invisible to every **real** power sum, including at the extra test. The answer has changed at every label. This works for any $k+1$ tests. Deleting any prescribed $e$ tests gives the corresponding erasure lower bounds.

## Why one more test always suffices

Let $d=k+1$. The complex data give the unordered multiset by Newton identities. The doubled real data give the union of the multiset and its conjugate, with multiplicity, again by Newton identities. In the latter case each conjugation orbit gives a matching up to independent conjugations, even when some entries are real or repeated.

Consider two different labelled answers with identical data. In each test choose a matching, represented by a permutation matrix $g_j$, or a signed permutation matrix in the real case. A minus sign acts on the phase, hence conjugates the underlying complex number. Each $g_j$ is nonidentity, since the identity matching in even one test gives exact agreement of all complex labels. For phases $E u,E(u+v)$ the matching equations imply
\[
             Ev-S_j u=S_jt_j\pmod1,\qquad S_j=(g_j-I)E . \tag{1}
\]
They remain **necessary** if the magnitudes are arbitrary. We will exclude this system for all possible nonidentity matchings simultaneously.

Use ordinary real ranks for the next argument. Put $R_j=\operatorname{im} S_j$, $Q_j=\operatorname{im} S_j^\top$, $r_j=\dim R_j$, $a=\dim\bigcap R_j$ and $D=\dim\sum Q_j$. Every $r_j>0$, since the rows of $E$ are distinct and no two are negatives. Orthogonality gives
\[
 \langle Ew,(g_j-I)Ew\rangle=-\|S_j w\|^2/2,
 \quad\text{so}\quad \ker(E^\top S_j)=\ker S_j .
\]
In particular $E^\top$ is injective on $R_j$ and $E^\top R_j=Q_j$. For the latter equality, $S_j^\top E$ has rank $r_j$ and image $Q_j$, while $\ker (S_j^\top E)=\ker S_j$ by the same quadratic identity. Thus $\dim\bigcap Q_j\ge a$.

Let $W$ be the stacked matrix with block rows $(E,-S_j)$ and $V$ the block diagonal matrix with blocks $S_j$. The part of $\operatorname{im}W$ in $\operatorname{im}V$ has dimension at most $D+a$. Indeed the common $u$ gives $D$ degrees, and the common $Ev$ has to be in every $R_j$. We claim $\sum r_j>D+a$ at the asserted prices, except in the two-test case handled below.

* If $a>0$, the common subspace of the $Q_j$ gives $\sum r_j-D\ge(s-1)a>a$ for $s\ge3$ tests.
* If $a=0$, then $D\le d$ in the real case and $D\le d-1$ in the complex case, since permutations fix the constant vector. Taking respectively $s=d+1$ and $s=d$ gives the strict inequality.
* For one axis and two complex tests the only nonidentity permutation is the same swap both times. Subtract (1) at the two tests. Distinct relative twists exclude the swap.

It follows that in all other cases there is a row of integers $y$ with $yW=0$ and $yV\ne0$. Indeed one column of $V$ increases the rank of $W$. Choose independent columns of $W$, adjoin that column, take an invertible square minor and use the signed cofactors in its last column, extending by zeros. Each entry of $yV$ is a determinant of size at most $2d+1$ with entries of size at most two. In particular all these integers have absolute value at most
\[
               B=(2d+1)!\,2^{2d+1}.
\]
Thus (1) imposes a **nonzero bounded integer relation** among the $t_j$, modulo one. This argument handles torsion phases because the row is integral.

### One explicit choice for all split places

Set $b=B+1$. Use distinct powers of $b$ as exponents, one for each pair (test, coordinate), including the common coordinate. If the exponent at $(j,i)$ is $b^{\ell_{ji}}$, the twist on axis $i>0$ is that power of
$\chi((\pi))=(\pi/\bar\pi)^2$ from [Rudnick and Waxman, §4.1](https://arxiv.org/pdf/1705.07498#page=13). Include the common factor $p^{i b^{\ell_{j0}}}$ on the first input by the corresponding unitary norm character. Here the $i$ in the exponent is the imaginary unit. Reversing the choice of reciprocity convention simply inverts the characters. In particular this is a physical shift of the readings. One cannot divide out a complex scalar from real parts alone.

At every split place the angular value $\chi$ is algebraic of infinite order, as its two prime ideals are distinct. A relation $yVt=0\bmod1$ would give
\[
                  p^{iM}\chi^L=1
\]
with integers $M,L$. For $M\ne0$ this contradicts [Gelfond–Schneider](https://people.math.harvard.edu/~siu/math113/20_gelfond_scheider_theorem_on_transcendental_numbers.pdf#page=1). For $M=0$ we need $L=0$. Each integer is a sum of distinct powers of $b$ with coefficients of absolute value less than $b$. Reduction modulo $b$, followed by division and iteration, forces every coefficient to vanish. This contradicts $yV\ne0$. The one-axis swap case is excluded by infinite angular order alone.

The construction applies unchanged to any surviving sublist of the required size. It minimizes the number of fixed character tests. It makes no claim of small exponents, bounded analytic conductor or numerical stability. The [realization through zeros and local jumps](automorphic.md) has further hypotheses.

### Adaptive choice

One untwisted test leaves finitely many assignments, including possible individual conjugations. Use a norm twist with exponent one and angular power $2^{i-1}$ on axis $i$. The multiplier at vertex $\sigma$ is $v_\sigma=p^i\chi^{\sum 2^{j-1}\sigma_j}$. Both the ratios for distinct labels and the products for **all** pairs have infinite order, by binary uniqueness and the same transcendence argument. For two distinct candidate answers pick a label where they differ. Matching its entry in one answer against any entry in the other, with or without conjugation, excludes at most one power of this test per possible partner and sign. Identity at that label cannot work. Avoid the finite union of exponents for all distinct candidates. Thus a second test suffices at the specified place. The lower bound at one test follows from the antipodal construction.

The result gives an arity-dependent price in the search model, a sharp real-versus-complex comparison for the Hecke line, and a caution for the harmonic line. Norm phases cancel in a relative alphabet at a place when complex traces are available. They are essential to this construction with real traces. Nothing here gives independent control of ramified data by unramified characters.

## On two axes the bad complex lists are exactly three shapes

The general proof uses high angular powers. On two axes the optimal fixed list can use just **$-1,0,1$**. In fact there is an exact geometric criterion for every finite list with repetitions. Take integer exponent pairs $(A,B)$ for $\zeta^{\pm A},\zeta^{\pm B}$ with a common infinite-order unit $\zeta$. A known common scalar may be divided out of a complex reading. A list fails to recover all labels exactly when its support is contained in at least one of the following.

1. A cross $\{A=a\}\cup\{B=b\}$.
2. A diagonal $A+B=c$ or $A-B=c$.
3. Three terms of an arithmetic progression $P-V,P,P+V$.

Thus if $l$ is the list length, the smallest number of deletions causing failure is $l$ minus the largest number of entries on any one of these sets. Count original multiplicities.

**Proof.** In order $++,--,+-,-+$ any nonzero labelled product array has the form $s(x,x^{-1},y,y^{-1})$. Take a square root of the common opposite product. Conversely a nonzero array of this form has rank one. The total product determines $s^4$. If an alternative array has opposite product $-s^2$, each observed multiset is invariant under both $z\mapsto s^2/z$ and $z\mapsto-s^2/z$, hence under negation. Its sum vanishes. The sum is the product of the two twisted pair sums, each vanishing at most at one exponent. This puts all rows in a cross. Otherwise take a common $s$ for both candidates.

Write the multiplicative group additively, with $t$ representing $\zeta$, and compare $(x,y)$ with $(X,Y)$. The unordered inversion pairs at a row have representatives
\[
                       x+(A+B)t,\qquad y+(A-B)t.
\]
Even self-inverse representatives have the prescribed multiplicities. If $X=x$, cancel the first pair and the second must agree or $A-B$ must be constant. The same argument applies to $Y=y$. Suppose both labels have changed.

Every unswapped matching must invert both entries. It fixes $(A+B)t$ and $(A-B)t$ up to doubling, so all such rows coincide by infinite order. If every matching swaps, the first equation alone reads $X=y-2Bt$ or $X=-y-2At$. This puts the list on a cross. Otherwise translate the aligned row to zero by retwisting the inputs. Then $X=-x,\ Y=-y$. At a swapped row both conditions hold
\[
 \big(x+y=2Bt\ \text{or}\ x-y=2At\big),\qquad
 \big(x+y=-2Bt\ \text{or}\ x-y=-2At\big).
\]
If $x+y=0$, then $x-y\ne0$ because both labels changed. Every swapped row must have $B=0$. Likewise $x-y=0$ forces $A=0$. In the remaining case only the two mixed choices are possible. Each determines at most one row, and if both occur they are opposite. We used infinite order of $t$ only and made no division by two on an unknown group element.

Conversely, on a cross use the antipodal construction. On a diagonal invert just the corresponding shifted coordinate, choosing a value distinct from its inverse. On a progression translated to $0,\pm(a,b)$ take $x=(b-a)t$ and $y=(a+b)t$ and negate both. The positive endpoint sees representatives $(2bt,2at)$ and $(2at,-2bt)$. Negation gives the other endpoint. At least one coordinate changes for a nonzero step. All obstructions can occur on the unit circle.

The three rows $(-1,0),(0,1),(1,-1)$ therefore suffice. Requiring $(0,0)$ in a three-row list raises the minimum maximum absolute exponent to two, attained by $(0,0),(1,2),(2,1)$. Indeed coordinate injectivity inside the smaller box would force the other two rows to be opposite. For $e$ losses use $(j,j^2)$ for $0\le j\le e+2$. Every surviving triple has both projections injective and is noncollinear. The same three points at $j=0,1,2$ on the straight line through $(1,2)$ instead fail. The [common list question](../../campaign57_commonlist.md) can thus be asked either as a quantitative conditioning problem or as an exact obstruction problem. The supports here decide the latter.

Keeping only real power sums changes the test. Without common norm shifts the replacement $x_\sigma\mapsto\overline{x_{-\sigma}}$ preserves rank one and every reading under **any** angular list. In the adaptive construction above, if the first test leaves $M$ distinct candidates, at most $2N\binom M2$ powers can be excluded by the pairwise tests. This gives a finite bound on the search for the second probe.

## Checks and transfer to the search line

The [calculation](real_traces.py) generates obstructions for the 511 nonempty simple lists inside $[-1,1]^2$. Of 84 triples, 78 fail by a cross and two on a diagonal. The other four work. All nine tests together tolerate any three losses. We also test the two antipodal bounds through eight axes and the integer annihilators of sample matching problems through four axes. [Independent tests](../../../test_composition57_gln_real_traces.py) include every length-four multiset in the box and all $7^3$ nontrivial signed matching choices with one axis. These are controls on the general proof.

A failed control led to [an exact change of criterion on odd cycles](odd_twists.md). The cross $(1,0),(1,-1),(0,-1)$ separates all $17^3$ inputs at period 17. On the period-18 circle the same experiment has only 5,823 distinct outputs on $18^3=5,832$ labelled arrays. For [shared lists](../../campaign57_commonlist.md) and [input reuse](../../campaign57_wirebills.md), a valid loss certificate has to record the phase group along with the support of the measurements.
