# A unique witness on every facet

[The missing test construction](boundary.md) · [Global realization at a finite sample](global_sample.md) · [Full enumeration](../../../artifacts/campaign57_pilot/gln_boundary.json)

For $q=p^r>2$ and $s=t=1$ the construction in [the common witness experiment](boundary.md) is rigid. **After deleting any one test $h$, there is exactly one pair of input lists up to simultaneous inverse rescaling of the slots.** This statement concerns the values on the fixed fibre. The global characters taking these values need not be unique.

Consequently any **additional** test compatible with this witness has a predetermined answer. The omitted observation would have all $(q-1)^2$ roots equal to $1$, in conflict with its specification. Two different facets determine different witnesses. In fact at label $i$ the first entry has to be $u\chi_{-h}(i)$ and the second $u^{-1}\chi_{-h}(i)$ for one scalar $u$. Products on a common label are $\chi_{-2h}(i)$. In characteristic two even those marked products agree across all facets. Off-diagonal products are needed to see the distinction in that case.

## Normalization and the first product test

Twist both inputs by $\chi_h$ to make the deleted index zero. Write $a_x,b_x$ for the single entries at each $x\ne0$, and put $a_0=b_0=0$ as Fourier coefficients for the absent position. All pair products lie in $\mu_p$, since even one of the tested rows has that property and its twists take values there. An inverse rescaling makes every nonzero-position entry a $p$-th root.

Write $Z_j$ for the list of $a_x b_y$ with $x,y\ne0$ and $x+y=j$ in $V$. Put $A_k=\sum_x a_x\chi_k(x)$ and similarly $B_k$. We know $A_k B_k=1$ for every $k\ne0$, so Fourier inversion gives
\[
           p_1(Z_j)=1_{j=0}+c
\]
for a constant $c$. Here $p_1$ is the sum of roots. All the signed lists $Z_j-1_{j=0}\delta$ have size $q-2$. An integral list difference of size and first moment zero on $\mu_p$ is zero by $1+x+\cdots+x^{p-1}$. Thus for a common list $L$ one has $Z_0=L+\delta$ and $Z_j=L$ for $j\ne0$.

Now take **products**. In $Z_0$ all entries of each slot occur once as factors. In $Z_j$ exactly the two factors $a_j,b_j$ are missing. Since the extra entry of $Z_0$ is one, we have
\[
                            a_j b_j=1 \qquad(j\ne0).
\]
This is one reason to retain multiplicative information ahead of averaging or taking logarithms.

For $p=2$, the two transforms are integers at each index, hence $A_k=\pm1$ for $k\ne0$. Parseval gives $|A_0|^2=q(q-1)-(q-1)=(q-1)^2$. Equality in the triangle inequality forces all $a_j$, $j\ne0$, equal. The products give the other slot. In the rest of the proof $p$ is odd.

## A phase independent of the test

For $k\ne0$, form $A_k\overline{B_k}$. Its absolute value and the absolute values obtained by replacing $\zeta$ with $\zeta^t$ for $t\ne0$ are all one. Indeed the prescribed product list has power sum one at each of these exponents. Write this number as $\sum_{u=0}^{p-1} n_u\zeta^u$ by counting the terms in the product. Then
\[
     \sum n_u=(q-1)^2,\qquad
     \sum_{u<v}(n_u-n_v)^2=p\sum n_u^2-(\sum n_u)^2=p-1 .
\]
The last equality is Parseval on the $p$ roots with the trivial frequency removed. The only possible integers $n_u$ are a common value except for one difference of one in absolute value. Indeed separating the $j$ minimal entries from the rest contributes at least $j(p-j)\ge p-1$, with equality only at $j=1,p-1$ and all cross differences one. Since the size is $1\bmod p$ and $p$ is odd the exceptional count is **larger** by one. Thus $A_k\overline{B_k}=\zeta^e$.

The exponent is $\sum u n_u\bmod p$ because $\sum_{u=0}^{p-1}u=0\bmod p$. Computing it instead by multiplying the underlying roots shows it is independent of $k$. Each term uses twist exponent $k\cdot(x-y)$ and these exponents sum to zero. Therefore $A_k/\overline{A_k}=\zeta^e$ for every $k\ne0$. Rescale the first slot by $\zeta^{-e/2}$ and the second inversely, with $2$ inverted modulo $p$.

Now $A_k$ is real for $k\ne0$. It is also real at zero since $\sum_k A_k=q a_0=0$. Hence $a_{-x}=\overline{a_x}=b_x$ for nonzero $x$ by Fourier inversion. Both slots have the same histogram.

## The quadratic return

Let $N$ be this histogram, of size $q-1$, and let $[2]N$ square each entry. By the preceding identity $Z_0=[2]N$. The product of the two histograms therefore obeys
\[
                     N\,N=q[2]N-(q-1)\delta.
\]
Write $R_t=\sum_{x\ne0}a_x^t$. These numbers are real by symmetry. The $t$-th power sum of the identity is
\[
                     R_{2t}=\frac{R_t^2+q-1}{q}.
\]
Doubling permutes the residues modulo $p$. Every value is therefore on a finite cycle and is positive. The displayed real map is strictly increasing on positive inputs, so such a cycle has length one. Its only fixed points are $1$ and $q-1$. The first is impossible. A sum of $q-1$ many $p$-th roots equal to one would give a vanishing integral combination of size $q-2$, which is not divisible by $p$. Hence $R_1=q-1$ and the normalized inputs are identically one. Undoing the transformations proves the claim.

The dynamical step is an exact recurrence on a finite set of arithmetic frequencies. It does not assert a relation between its trajectories and any particular integer spiral.

## Check and provenance

The question arose from [exhausting unit inputs](boundary.py) modulo one scalar at $q=3,4,5,8$. The four runs contained 86,376 assignments. At each deletion there was exactly one passing assignment. The proof here uses no search bound. These are deductions for the review. The only use of the number-field character supply is for [realizing these assignments on finitely many split fibres](global_sample.md).
