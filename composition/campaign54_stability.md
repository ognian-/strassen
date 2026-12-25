# Campaign LIV assessment · Exact recovery can amplify small errors

[Common experiment](campaign54_bridge.md) · [Plan](campaign54_plan.md) · [Incidence inverse](liv_pilot/inverse.py) · [Independent check](liv_pilot/ballot.cpp) · [Tables](../artifacts/campaign54_pilot/bridge.json)

The [paid routes](campaign54_bridge.md#three-exact-prices-for-a-sequence-of-orders) attain three lower bounds together. They need a fourth test. How accurately must an aggregate reading be measured? For the standard Dyck selection, the sharp error factor is exactly the number of alternating permutations on one more letter than the number of pairs. Two arguments meet here. A continuous integral computes a signed sum. A change of projective coordinates proves there is no cancellation inside the row.

## The measurement contract

Keep all lower marginals exact. Subtract the known reference and divide the signed offset by $4^{p-1}$. Each reading now gives one coordinate of $g\in\ker D$ on $p$-subsets of $2p$ labels. Fix a square invertible selection of $C_p$ readings. Write $R$ for the matrix recovering **all** $\binom{2p}p$ coordinates from these normalized inputs. Use independent bounded errors of at most $\varepsilon$ per input. The sharp worst output error of this linear inverse is
\[
             \varepsilon\max_S\sum_T |R_{ST}|.
\]
For equality take the entry signs of the largest row. If the bound applies to raw offset errors, first divide by the common multiplier. Any other input error geometry, integer rounding, known probability bounds, sampling correlations or adaptive decision rule needs its own analysis.

Compare the displayed routes to a fixed address set. Regard a subset as a word of up steps on selected labels and down steps elsewhere. The **Dyck** addresses are the words with no negative prefix height. They are the leading monomials of the [primitive matching products](campaign54_hodge.md#correcting-the-primitive-identification). Their unit minor gives an integral inverse. This comparison fixes a second set of scalar measurements without optimizing its cost of access.

| Pairs | Largest absolute entry, paid route | Worst error factor, paid route | Largest absolute entry, Dyck | Worst error factor, Dyck |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 1 | 1 | 1 | 1 |
| 2 | 1 | 2 | 1 | 2 |
| 3 | 1 | 3 | 1 | 5 |
| 4 | 1 | 11 | 2 | 16 |
| 5 | 2 | 25 | 4 | 61 |
| 6 | 32 | **1114** | 9 | **272** |
| 7 | — | — | 24 | 1385 |
| 8 | — | — | 70 | 7936 |
| 9 | — | — | 236 | 50521 |

At six pairs, mask 1191 attains 1114 and mask 1638 attains 272. The ordering between the two panels reverses. This concerns the routes exhibited so far. It leaves open how well a schedule attaining all three lower bounds can be conditioned.

**Independent checks.** Through six pairs the [incidence calculation](liv_pilot/inverse.py) folds complements with their signs, eliminates the remaining unknowns from the marginal equations and divides homogeneous rows by their contents. Unit pivots suffice in the displayed order of elimination. Substituting all columns back checks the original equations and identity on the selected slots. This verifies integral recovery independently of the determinants. Through nine pairs the [second calculation](liv_pilot/ballot.cpp) constructs each Dyck inverse column by triangular expansion of the signed matching products. It enumerates permutation descent sets separately. Both calculations operate on the full integer rows.

## A signed error identity at every size

Put $n=p+1$. For any word $S$ let $J(S)$ consist of those $i\in\{1,\ldots,p\}$ where its height after $2i-1$ letters is negative. Write $a(J)$ for the number of permutations of $1,\ldots,n$ with descent set **exactly** $J$. Then for the Dyck selection
\[
          \boxed{\quad\sum_T R_{ST}=(-1)^{|J(S)|} a(J(S)).\quad}
\]
All Dyck readings perturbed by the same unit already produce this error. The largest absolute signed sum is the number of alternating permutations on $p+1$ letters.

### Proof by an integral

It suffices to show that the proposed column of signed counts lies in $\ker D$. Its Dyck values are all one, and the restriction to those coordinates is an isomorphism. Divide by $n!$. Independent uniform samples $x_1,\ldots,x_n$ from the unit interval have uniformly random relative order. Define
\[
  K_+(x,y)=\mathbf1_{x<y},\qquad K_-(x,y)=-\mathbf1_{x>y}.
\]
The product of kernels on consecutive samples, with a minus choice precisely at descents, integrates to the signed count divided by $n!$.

Fix a $(p-1)$-subset $A$. List the $n$ unused positions in order. For the extension by the $r$-th of them consider the sign at comparison $i$. Let $H_i$ denote the height of $A$ after $2i-1$ positions. When $H_i\ge1$ the sign stays plus. When $H_i\le-3$ it stays minus. At $H_i=-1$ there are exactly $i$ unused positions in that prefix, so the sign is minus precisely for $i<r$. Thus the left chain $i<r$ uses signs $\alpha_i$ negative when $H_i\le-1$. The right chain $i\ge r$ uses signs $\beta_i$ negative when $H_i\le-3$.

Set $L_1=W_n=1$ and define
\[
 L_{i+1}(y)=\int_0^1 L_i(x)K_{\alpha_i}(x,y)\,dx,\qquad
 W_i(x)=\int_0^1 K_{\beta_i}(x,y)W_{i+1}(y)\,dy .
\]
The contribution of extension $r$ is $\int L_r(x)W_r(x)\,dx$. Regardless of signs, $L'_{i+1}=L_i$ and $W'_i=-W_{i+1}$. Hence $\sum_r L_r W_r$ has derivative zero by telescoping. Its value at one vanishes term by term.

* $H_1\ge-1$ gives $W_1(1)=0$, and $H_p\le-1$ gives $L_n(1)=0$.
* For $1<r<n$, either $H_{r-1}\le-1$, giving $L_r(1)=0$, or $H_{r-1}\ge1$. In the second case $H_r\ge-1$ since two letters decrease height by at most two, giving $W_r(1)=0$.

This proves the required zero marginal. Every comparison pattern occurs, by concatenating up-down or down-up pairs. To see the maximum, use unsigned probabilities at a junction of two equal comparison signs. As a function of the shared sample the two chain probabilities are monotone in opposite directions. Reversing every comparison on the left reflects its argument $x\mapsto 1-x$. Pairing $x$ with $1-x$ shows that this increases the integral, since the reflected factors now vary together. The flip removes just that equal adjacency. Iteration leaves alternating signs. Even assigning the largest $\lfloor n/2\rfloor$ values to all peaks and the rest to the remaining positions gives at least $\lfloor n/2\rfloor!\lceil n/2\rceil!$ such permutations, taking the orientation with peaks at even positions.

## Why a common perturbation is worst even for independent errors

**Theorem.** For the Dyck selection, $(-1)^{|J(S)|}R_{ST}$ is a nonnegative integer for every output word $S$ and every Dyck input $T$. Thus the exact absolute row sum is $a(J(S))$ at every size. The sharp sup norm is the alternating-permutation count on $p+1$ letters. This statement concerns the map to all labelled subsets. For related inversion in a matching basis see [Kim on Dyck tilings](https://dmtcs.episciences.org/en/articles/3046).

Here is an explicit coefficient formula. Split the odd prefix signs of $S$ into maximal constant runs of lengths $a_1,\ldots,a_k$. Run $i$ occupies $2a_i$ original letters. Indeed the height is zero between opposite odd signs, as well as at the ends. Within the run call the positions stepping **away in the indicated direction** $U_i$ and the others $V_i$. Thus $U_i$ is the selected half on a positive run and the unselected half on a negative run. Every prefix within that run has at least as many $U_i$ as $V_i$. Make groups
\[
 P_0=U_1,\quad P_j=V_j\cup U_{j+1}\quad(1\le j< k),\quad P_k=V_k .
\]
The word $S$ selects alternate whole groups. For any proposed input $T$ put
\[
 q_i=\left|T\cap\bigcup_{j<i}P_j\right|-\sum_{j=1}^{i}a_j
        \qquad(1\le i\le k).
\]
The coefficient vanishes unless $q_1=q_k=0$ and all $q_i\ge0$. Otherwise it is
\[
 (-1)^{|J(S)|}R_{ST}=
 [z_2^{q_2}\cdots z_{k-1}^{q_{k-1}}]\,
 \prod_{i=2}^{k-1}(1-z_i)^{-a_i}
 \prod_{i=2}^{k-2}(1-z_i z_{i+1})^{-1}.
\]
Empty products give one. For example $S=$ `01100110` has four runs of length one. Its unsigned weights come from $1/((1-z_2)(1-z_3)(1-z_2z_3))$. It reads all fourteen Dyck inputs with weight one, twice counting the two with $(q_2,q_3)=(1,1)$. The norm at this output is sixteen.

**Why only Dyck inputs occur.** If $b$ positions of $U_i$ are omitted from $T$, the height of $T$ entering run $i$ is $2(q_i+b)$. In a local prefix with $x$ positions of $U_i$ and $y$ of $V_i$, at least $x-b$ steps are selected. Thus its resulting height is at least $2q_i+x-y\ge0$. This argument includes interleavings within a run.

### Proof of the coefficient formula

For a primitive vector $g$, identify all variables in a group and form
\[
 F(X)=\sum_T g(T)\prod_{j=0}^k X_j^{|P_j\cap T|},
 \qquad Q(X)=F(X)\Big/\prod_{i=1}^{k}(X_{i-1}-X_i)^{a_i}.
\]
Set $X_j=1$ on the groups selected by $S$ and zero otherwise. The numerator becomes $g(S)$, since $S$ has exactly $p$ labels. The denominator becomes $(-1)^{|J(S)|}$. We compute the value of $Q$ there by a constant term.

**Normalize consecutive determinants.** By the matching basis, $F$ is a linear combination of products of differences. Write each difference as the bracket $[i,j]=\det(v_i,v_j)$ for $v_j=(X_j,1)^\top$. Each vector occurs with the same degree in numerator and denominator, namely $|P_j|$. A chord within a group gives a zero term. Otherwise we may rescale the vectors sequentially to make $[i-1,i]=1$ for every $i$. Now
\[
             v_{i+1}=t_i v_i-v_{i-1},\qquad t_i=[i-1,i+1].
\]
Starting from any frame of determinant one, this recurrence makes $Q$ a polynomial in $t_1,\ldots,t_{k-1}$. The frame does not affect brackets. Conversely the recurrence works for arbitrary $t_i$. The alternating specialization has $t_i=0$ throughout.

Rescaling the even vectors by $c$ and the odd vectors by $c^{-1}$ preserves consecutive brackets and $Q$. Therefore each occurring monomial in the $t_i$ has equal total exponent on even and odd indices. Such a monomial is uniquely a Laurent monomial in $t_{i-1}t_i$, $2\le i\le k-1$. Indeed the first exponent determines the first edge power, then subtract it from the second exponent to obtain the next. The final consistency condition is the alternating sum. In particular only the constant monomial maps to a constant. Thus the desired value is the Laurent constant term in
\[
  w_i=(t_{i-1}t_i)^{-1}
      =\frac{(X_{i-2}-X_{i-1})(X_i-X_{i+1})}
             {(X_{i-2}-X_i)(X_{i-1}-X_{i+1})}.
\]
We take a coefficient here. There is no evaluation of $w$ at a pole.

**Change of variables.** Set $z_i=X_i/X_{i-1}$. In $Q$ the term from $T$ is $g(T)\prod_i z_i^{-q_i}(1-z_i)^{-a_i}$. Both endpoint exponents $-q_1,-q_k$ are nonnegative by the group sizes. Set $z_1=z_k=0$ in this Laurent expansion. This retains $q_1=q_k=0$. On the other side the Laurent polynomial in $w$ undergoes the substitution
\[
  w_i=z_i\frac{(1-z_{i-1})(1-z_{i+1})}
                    {(1-z_{i-1}z_i)(1-z_i z_{i+1})}\qquad(2\le i<k).
\]
Each $w_i$ is $z_i$ times a series with constant term one, including after the endpoint specialization. For one or two runs the list is empty and $Q$ is constant.

To take the constant term in $w$, take the constant term in the internal $z$ variables after multiplication by the logarithmic Jacobian. For completeness, on the Laurent monomial $w^m$ this amounts to taking the residue of $w^m\bigwedge_i d\log w_i$. For nonzero $m$, choose $m_j\ne0$. Up to sign this form is the derivative of $w^m/m_j$ times the wedge omitting $j$, hence has zero residue. Differentiating a Laurent series cannot produce a nonzero coefficient at exponent $-1$ in the differentiated variable. For $m=0$ the determinant has constant term one.

Set $A_i=z_i z_{i+1}/(1-z_i z_{i+1})$. The matrix $(\partial\log w_i/\partial\log z_j)$ is tridiagonal with diagonal $1+A_{i-1}+A_i$. Across edge $i,i+1$ the off-diagonal entries are $A_i-z_{i+1}/(1-z_{i+1})$ and $A_i-z_i/(1-z_i)$. Their product is $A_i(1+A_i)$. Since $A_1=A_{k-1}=0$, successive pivots are $1+A_i$. The determinant is exactly the product of $(1-z_i z_{i+1})^{-1}$ above. The other factors come from the denominator of $Q$. All Taylor coefficients are nonnegative, giving the result. The [series computation](liv_pilot/inverse.py) reproduces every coefficient of the independent incidence inverse through six pairs.

## Next tests for LIV

Vary the cost of the labels and introduce one uncertain lower marginal. Does sign coherence persist under another integral selection? Does changing the selected sign pattern change the first optimal decision? Evaluate the coefficient formula by exact prefix counts and charge intermediate storage. Use the same population when transferring the experiment to digit deletion and subset observations.


For the paid schedules compare the least attainable error at fixed read count, swaps and checkpoints with the cost of one additional sample. Use the same error model to test the precision needed for an optimal action. Return any sharp separation between reconstruction and decision to the Jones sign and mask panels, the weighted digit menus and the residue and jet purchases. Keep the error on a single output distinct from a simultaneous error guarantee.
