# Reusing a marked suffix on three dates

[Design](fiftyseven/jointbank.md) · [Second prediction](fiftyseven/jointbank2.md) · [Bank search](fiftyseven/jointbank.py) and [optimal schedules](../artifacts/campaign57/jointbank.json) · [Exceptional cases](fiftyseven/bankline.py) and [checks](../artifacts/campaign57/bankline.json) · [Line experiment](campaign57_bankline.md) · [Tests](../test_composition57_jointbank.py)

Use the [LVI alphabet](campaign56_interfaces.md#an-exact-growing-price) $2=A=\left(\begin{smallmatrix}1&1\\0&1\end{smallmatrix}\right)$, $4=B=\left(\begin{smallmatrix}0&-1\\1&0\end{smallmatrix}\right)$, $T=A^5B$. At date $j$ the two possibilities are $X_j=T^jA$ and $Y_j=AT^j$. A test appends one common positive suffix $C$ and reads all fixed-space dimensions on positive laps. The bank is fixed beforehand. A disclosed date requires only the choice of branch for every possible date. A hidden date requires decoding all $2H$ possibilities for $1\le j\le H$. Charge each installed test its full positive length.

**Theorem.** The minimum numbers of tests are
\[
                    \lceil H/3\rceil,\qquad
                    \lceil(2H-1)/3\rceil
\]
respectively. With a disclosed date the minimum total cost is exactly
\[
                   c_H+c_{H-3}+c_{H-6}+\cdots
\]
ending at the last positive index. Here $c_1=1,c_2=10,c_k=10k-14$ for $k\ge3$. Both minima are attained together. With a hidden date the least total is $(10/3)H^2+O(H)$, also if restricted to banks of minimum cardinality.

## Why a test can serve several dates

Set $F_0=0,F_1=1,F_{i+1}=5F_i-F_{i-1}$, so $F_{-i}=-F_i$. Write $\lambda=(5+\sqrt{21})/2$, $T_i=\lambda^i+\lambda^{-i}=5F_i-2F_{i-1}$. A suffix yields
\[
 f_j=\operatorname{tr}(T^jAC),\qquad
 g_j=\operatorname{tr}(T^jCA).
\]
They obey the same recurrence and have $f_0=g_0$. A value is low if its absolute value is at most two. A high value supplies the same zero sequence of ranks at every lap. The low traces $-1,0,1$ give full returns every $3,4,6$ laps. For $2,-2$ a noncentral matrix gives dimension one at every lap or every even lap respectively. The central matrices instead give two on those dates.

On either sequence the low dates form at most three consecutive integers. An interior absolute value between two low endpoints cannot exceed two by the recurrence at a maximum. Then every interior value is zero since $5>2+2$. Two successive zeros are impossible. Indeed for $\operatorname{tr}W=0$, $\operatorname{tr}(TW)=v$, $\det W=1$, the entries $p=W_{11},r=W_{21}$ must satisfy
\[
                 p^2-5pr+r^2+vr+1=0.
\]
At $v=0$ this fails modulo three, at $v=\pm1$ modulo four. Thus any three-low run has traces $2,0,-2$ up to common sign.

If both sequences have at least two low **positive** dates then they coincide. Let $k\le m$ be their first such dates after exchanging them if necessary. The first two low values are adjacent. For any solution $h$,
$h_0=F_{k+1}h_k-F_k h_{k+1}$.
For $m>k$ the value $g_m$ cannot vanish since the preceding positive date would be low. For $m\ge k+2$ the lower bound $F_{m+1}-2F_m$ for $|g_0|$ exceeds $2(F_{k+1}+F_k)$. In the two remaining cases the sequences both have low value at $k+1$. The difference there is a multiple of $F_{k+1}\ge5$, so it vanishes. The common value at zero completes the argument. Equal traces on both sequences cannot hide an exceptional central return on just one side. If one continued matrix is central the absolute trace of the other is $\operatorname{tr}(Y_jX_j^{-1})=2+F_j^2>2$.

### A triple with an extra hit

We need the following stronger statement, since each single low product could carry a distinct answer. A nonsymmetric test has at most three low products, with one exception up to exchange of the two branches. The exception has all three on the first branch at dates 1,2,3 and one on the second at date 1. Its answers at the first branch's date 3 and the second branch's date 1 **agree**. A symmetric test low on three dates can only be low at 1,2,3.

Here are the arithmetic details. The involution $C\mapsto S^{-1}C^\top S$ for $S=\left(\begin{smallmatrix}0&1\\1&-5\end{smallmatrix}\right)$ interchanges the traces since it fixes $T,A$ and reverses multiplication. Suppose $f$ has a triple centered at $k\ge2$ and normalize the common sign so $f_j=2F_{k-j}$. Write $W=AC$ with diagonal $F_k+3r+u,F_k-3r-u$ and lower left entry $r$. Then $u$ is integral, $g_1-f_1=2u$ and
\[
 g_j/2=F_{k-j}+uF_j,\qquad
 5r^2+(T_k-u)r+F_k^2-u^2-1=0 .
\]
For $u=0$ the discriminant $F_k^2+24$ can be square only at $k=2$. With $u\ne0$, no date $j\ge k+2$ works since $F_j>F_{j-k}+1$. At a date of the triple itself, $F_j\ge5$ excludes any $j\ge2$. The remaining $j=1$ for $k=2$ gives $u=-2,-1$ with discriminants 225 and 116. Only $-2$ works. Then $g_1=f_3=-2$, both noncentral since the next traces have absolute value different from five. For $k=3$ an earlier hit at one requires $u=-6,-5,-4$, giving 2676, 2225, 1816, all nonsquares.

For $k\ge4$, $1\le j\le k-2$, suppose $g_j/2=\epsilon\in\{0,\pm1\}$. Let $R\ge0$ be the square root of the discriminant. Then
\[
       21R^2-(21u-T_k)^2=500,\qquad
       v=\frac{T_k-21u+R\sqrt{21}}{2\lambda^k}
           \in\mathbb Z[\lambda],\qquad
       \operatorname{Norm}(v)=-125 .
\]
Parity follows from the discriminant and $\lambda$ is a unit. Also
\[
 v-\frac{125}{\lambda^{2k}v}
     =1+\lambda^{-2k}+
       \frac{21(F_{k-j}-\epsilon)}{\lambda^k F_j}.
\]
The right side exceeds one. When $j\ge2$ it is at most
$1+\lambda^{-8}+(21/5)(\lambda^{-2}/\sqrt{21}+\lambda^{-4})<1.05$.
When $j=1$ replace the last term by
$(\sqrt{21}/\lambda)(1-\lambda^{-2(k-1)})-21\epsilon/\lambda^k$.
The right side then lies between 1.91 and 2.01. The positive correction to recover $v$ is at most $125/\lambda^8$. Thus $v$ belongs to $[1,1.1]$ or $[1.9,2.1]$. For $v=a+b\lambda$, $b=(v+125/v)/\sqrt{21}$ must be one of $25,26,27,14$. None gives square discriminant $21b^2-500$ in $a^2+5ab+b^2=-125$. This excludes all earlier hits.

## Counting the information that can be used

Every nonsymmetric suffix separates at most three dates, by the preceding result. Symmetric ones separate none. Ordering the disclosed tests by decreasing length, the $i$-th must cost at least $c_{H-3(i-1)}$ whenever that subscript is positive. The more expensive $i-1$ tests can leave no fewer than that many dates uncovered, and the one-date minimum from LVI is increasing.

For hidden dates we prove that $b$ tests can decode at most $3b+1$ products on any tail of dates, including all products on both branches of that tail. Count the union of products low on some nonsymmetric test. Among the remaining products, all answers on nonsymmetric tests are identical. Symmetric tests contribute at most three dates apiece and distinguish no branches at a common date. Thus there can be at most one remaining product per such date plus one with all high readings.

Two different exceptional columns together cover at most the six products of the first three dates. Repetition adds no support. A lone exception needs attention only if all four of its products belong to the tail and no other nonsymmetric column touches them. The identical pair described above then needs a symmetric column to separate it. If that column is low on at most two dates it has saved one in the preceding count. If low on three dates it covers date one, where **both** products are already in the union. Again it saves one. This proves the claimed bound in all cases. Blindly bounding the number of low products by three per column would have failed on both kinds of exception.

Apply the same bound to the tests that have any low hit on $j\ge t$. The length of such a test is at least $c_t$. For $t\ge3$ this follows from the separate nonhyperbolic bounds in the [LVI normal form calculation](campaign56_interfaces.md#proof-of-length), and for $t=1,2$ from the short census below. With $c_0=0$ the hidden total is at least
\[
   \sum_{t=1}^H(c_t-c_{t-1})\left\lceil
               \frac{2(H-t+1)-1}{3}\right\rceil .
\]

## Positive constructions

For endpoint $k\ge3$ use the two normal forms of LVI for $X_k,Y_k$. In the first split $P R Q$ after the first four syllables for $P$, and in the second after six, with $R=1s1s2s1s1s1s2s1$ in both. Take the positive lift of $Q^{-1}1P^{-1}$. Here $1$ denotes the syllable $AB$. The respective lengths are $10k-14,10k-10$ by the syllable rule. Multiplication leaves the constant products
\[
  \begin{pmatrix}19&-81\\4&-17\end{pmatrix},\qquad
  \begin{pmatrix}23&-121\\4&-21\end{pmatrix}
\]
respectively, up to sign. Indeed the remaining product is $P R1P^{-1}$ and $P$ is independent of $k$. The three final dates in the chosen branch give $-2,0,2$ up to common sign. In the first case multiply on the left by $T^{-1}$ to move one date back. In the second use $AT^{-1}A^{-1}$. The first branch test has no opposite low at $k=3$ by direct multiplication and none later by the exception calculation. The second branch test at $k=3$ has one extra hit, on $X_1$. The first test separates it from $Y_3$.

Use endpoints $H,H-3,\ldots$ down to the last positive one. Install only the first test for disclosed dates, both for hidden dates. For an endpoint one use `4`, for two use `2422422424` alone. The latter gives $0,-2,2$ on $X_1,Y_1,X_2$ with $Y_2$ high. This verifies all required distinctions and gives both cardinalities. Summing the lengths and comparing with the tail lower bound proves the hidden asymptotic.

## Exact totals through horizon four

The [normal form census](../artifacts/campaign57/jointbank.json) goes through positive length 33. The 1,638,553 shortest projective lifts give 40 different useful partitions on eight products. Changing the central sign permutes low phase names and preserves all equality decisions. The recurrence permits immediate rejection when both first values are high and the common zeroth absolute value is less than four times either first absolute value. The next absolute values then increase strictly, and induction continues. For each distinct partition keep the cheapest positive word. Under each individual length cap choose an as yet indistinguishable pair and try every test that splits it, recursively dropping every pair split by that same test. The archive keeps the changes in the nondominated results as the cap increases.

| $H$ | Least individual cap | Disclosed tests, total | Hidden tests, total |
|---:|---:|---:|---:|
|1|1|1, 1|1, 1|
|2|10|1, 10|1, 10|
|3|16|1, 16|2, 30|
|4|26|2, 27|3, 47|

At four, just one test with a low hit on the last two dates cannot distinguish all four products there. In the nonsymmetric case it hits at most one per date, since two low traces there would coincide and imply symmetry. In the symmetric case it separates neither pair. Thus at least two tests must cost 16 or more. A test longer than 33 would already put the total above 49. This proves that the search also gives the unrestricted minimum. For the shorter horizons the displayed feasible totals already suffice to justify the cap of 33.

The proposed hidden total of 49 is attainable. A better choice takes `4`, `24224222422422422424` and `42242224224222422422422424`. Their respective equality classes, numbered by the first occurrence in order $X_1,Y_1,\ldots,X_4,Y_4$ starting at zero, are

```text
0 1 0 0 0 0 0 0
0 0 2 2 4 4 6 6
0 0 2 0 4 0 6 0
```

The middle test is symmetric, useless on **every** disclosed date. It selects the date for all eight hidden products. The cheapest short test then only has to decide date one. This is a physical example where discarding every locally useless observation makes the joint solution more expensive.
