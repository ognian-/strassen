# The largest loss after matching all short windows

[Pilot](campaign55_periodic.md) · [Calculation](fiftyfive/matched.py) · [Exact traces and brackets](../artifacts/campaign55/matched.json) · [Checks](../test_composition55_matched.py)

In the pilot, an outer letter 2 or 4 alternates with the compulsory ring 3. All legal sign histories define the closed support in the plane and in the shortcut address metric. An individual repeated choice still gives a finite cycle. The countable set of periodic histories has dimension zero even when its closure does not.

Let $\Delta(w)$ be the supremum of the absolute difference of support dimensions over pairs of periodic ring lists with the **same complete cyclic power** and all the same cyclic window counts through $w$ rings. Allow arbitrary common periods, including primitive list pairs. Then
\[
  \boxed{\Delta(w)=\Theta(\alpha^{-w}/w)}.
\]
The two metrics have different constants in the exponent. The plane has $\alpha=1+\sqrt2$. For the binary metric put
\[
 c=z+z^{-1},\qquad \alpha(z)+\alpha(z)^{-1}=\sqrt{c^2+c+2},
 \qquad \alpha(z)>1.
\]
Use $\alpha=\alpha(z_a)\simeq2.43141181$, where $z_a^7\alpha(z_a)=1$ and $0<z_a<1$. The upper bound does not need the power condition. The lower bound keeps it exactly. A match of two-sided marginals thus constrains a growth observation even when exact identification remains impossible.

## A simultaneous change of coordinates

At $0<z\le1$ the weighted two-step matrices, divided by $z$ to have determinant one, are
\[
 A=z^{-1}\begin{pmatrix}1+z&z\\z^2&z^2\end{pmatrix},\qquad
 B=z^{-1}\begin{pmatrix}1&1\\z&z+z^2\end{pmatrix}.
\]
They have trace $1+c$ and $\operatorname{tr}(AB)=c^2+c$. Conjugate first by the diagonal with entries $1,\sqrt z$ (basis columns) to make both symmetric. Then diagonalize their difference orthogonally. Its trace is zero and it is nonzero. Its trace pairing with the sum vanishes. Hence the sum has equal diagonals and the pair becomes
\[
 \begin{pmatrix}a&b\\b&d\end{pmatrix},
 \qquad
 \begin{pmatrix}d&b\\b&a\end{pmatrix}
\]
with $a>d>0$ and $b>0$ by choice of axes. Here $ad=1+b^2$, $4b^2=c^2+c-2$, and $\sqrt{ad}+b=\alpha(z)$.

On positive row vectors let $h=\log(x/y)$. The projective derivative for A is
\[
 \frac{1}{ab e^h+ad+b^2+bd e^{-h}}\le \theta=\alpha(z)^{-2}.
\]
Equality holds only at $e^h=\sqrt{d/a}$, which maps to $\sqrt{a/d}$. B has the reversed rule. Thus every **equal** adjacent pair has Lipschitz constant at most $\eta\theta^2$ for a uniform $\eta<1$ on any compact positive parameter interval in $(0,1]$. The maximum exists since the derivative vanishes at both infinities. Its strictness follows since the two equal letters cannot both achieve equality. Products of $N$ letters have leading eigenvalue at least $\alpha(z)^N$ by applying the derivative bound on the periodic positive ray, where the derivative equals the inverse squared leading eigenvalue. Alternation attains this minimum.

## Why an extra inverse length appears

Let $l_A,l_B$ be positive column vectors with $A l_A=\alpha l_B$, $B l_B=\alpha l_A$. Obtain $l_A$ from the positive eigenvector of $BA$. For a row $x$ just after a letter $P$, measure its size by $x l_P$. The next letter $Q$ contributes
\[
 \log\frac{x Q l_Q}{x l_P}
\]
to log growth. Summed on the periodic ray these terms give exactly the log of the leading eigenvalue. At a change of letter the term is constantly $\log\alpha$. Only a repetition can depend on the ray. Its log ratio is 1-Lipschitz in $h$, because each log linear form on $(e^h,1)$ has derivative between zero and one.

Use only the last $k$ outer letters, starting with a fixed ray before the first and evaluating the last contribution. On periodic rays $h$ is uniformly bounded, since each letter has compact projective image. At a repetition the error is at most
\[
 C\theta^{k-1}(\sqrt\eta)^J,
\]
where $J$ counts repetitions wholly among the preceding $k-1$ letters. At least $J/2$ of these pairs can be chosen disjointly. At a change the error is zero.

Group contributions into consecutive blocks of $k-1$ dates on the infinitely repeated calendar. Every earlier repetition in the block enters $J$ at a later repetition. Hence the sum of the error factors in a block is at most $1/(1-\sqrt\eta)$. Average over whole periods. The mean log growth is approximated to $O(\theta^k/k)$ by a function of $k$-window counts. A ring window beginning at an outer letter gives those counts for $k=\lceil w/2\rceil$.

For the plane divide mean log growth at $z=1$ by $2\log(3/2)$. In binary coordinates the pressure per outer step is mean normalized log growth plus $7\log z$. Its derivative in $\log z$ lies between six and eight, by the weights of the actual sign words on arbitrarily many laps. Its zero lies in a fixed compact subinterval of $(0,1)$, since weights per outer step are bounded by $4z^6$ for small $z$ and the minimum at one is strictly positive in log units. Alternation has the largest zero $z_a$. Over this range $\alpha(z)\ge\alpha(z_a)$. Apply the growth estimate at one zero, divide by the slope bound and convert to $-\log_2 z$. This proves both upper bounds.

## Matching lower bounds even under full power

Use the low and high outer words `222224242244` and `222242224244` from the pilot. Replace each letter by $m$ **alternating** letters beginning with that letter, with $m$ odd. Then reinsert every 3. This changes the long-run comparison from the pilot. The only equal outer neighbors occur at block boundaries, so a period must be a multiple of $m$ and the lists stay primitive. Original triples match, hence every aligned window of $2m+1$ outer letters matches in distribution. This covers $4m+2$ ring slots. At $4m+3$ start at the last outer letter of the first of four successive 2 blocks and end on the first outer letter of the fourth. The initial adjacent outer 2s force the alignment since an internal pair always changes. This reads the original 2222 count, two against one.

Subtract three from each outer letter. The sign polynomial $R(u)$ becomes $R(u^m)\sum_{j=0}^{m-1}(-u)^j$. Hence equality of cyclic power persists. Restoring the common mean and interlacing the 3s changes only the common constant contribution and the spacing of the variable positions.

Write $C,H$ for the two substituted products in the normalized matrices. Put $x=\operatorname{tr}C=\operatorname{tr}H$, $y=\operatorname{tr}(CH)$. For $\alpha=\alpha(z)$,
\[
 y=\alpha^{2m}+\alpha^{-2m},\qquad
 x=\frac{1+c}{\alpha+\alpha^{-1}}(\alpha^m+\alpha^{-m}).
\]
The first follows from $CH=(AB)^m$. The second follows from the trace recurrence at step two, starting at signed lengths $1,-1$ with equal trace $1+c$. The prefactor is strictly above one since $(1+c)^2-(c^2+c+2)=c-1>0$. By the [two-letter trace identity](campaign55_periodic.md#stronger-deduction-from-the-search-even-full-power-and-bounded-windows-together-fail) the positive trace gap equals
\[
            x^2(y-2)(x^2-2-y)^2=\Theta(\alpha^{8m}).
\]
Both total traces have order $\alpha^{12m}$. The lower bound follows from minimum growth. For the upper bound each substituted block is symmetric positive definite with operator norm at most its trace. All comparisons are uniform on the compact parameter interval.

Taking $\operatorname{arcosh}(\operatorname{tr}/2)$ and dividing by $12m$ gives a mean log gap $\Theta(\alpha^{-4m}/m)$. For binary costs each zero is within $O(1/m)$ of the alternating one since the two traces are within constant factors of the minimum. Thus using $\alpha(z_a)$ changes the estimate only by bounded factors. The upper slope bound of eight supplies the lower bound on root separation. Choose the smallest odd $m$ with $4m+2\ge w$. This proves the claimed order for every sufficiently large $w$.

| Matched rings | Period | Plane gap | Binary gap |
| ---: | ---: | ---: | ---: |
| 6 | 24 | $6.2672\,10^{-5}$ | $1.0382\,10^{-5}$ |
| 14 | 72 | $1.0988\,10^{-8}$ | $1.7282\,10^{-9}$ |
| 30 | 168 | $3.4717\,10^{-15}$ | $4.8765\,10^{-16}$ |
| 54 | 312 | $1.2164\,10^{-24}$ | $1.4408\,10^{-25}$ |

The archive retains both traces and exact rational brackets for the ratio inside the binary logarithm. Subtraction of rounded dimensions would lose the effect.

## A graded control

Put the two actual sign-counting matrices at $z=1$ on a visit circle as transports, tensored with the [fixed vertical complex](campaign55_holonomy.md#exact-periodic-compatibility). The lap $P$ has determinant one and trace strictly greater than two. No power has eigenvalue one. Hence all four cohomology ranks are zero, even on opposite sides of the gap. Over the integers the horizontal cokernel alone has order $|\det(P^h-I)|=\operatorname{tr}(P^h)-2$. One such order at one lap with its period recovers the planar dimension exactly. The weighted trace polynomial supplies the binary test. One value at $z=1$ alone has no such proof here.

Conversely, after choosing a fixed candidate dimension $d$ multiply the single-ring incidence matrix $E_j$ by $(2/3)^d$ in the plane, equivalently scale the two-ring block at $z=1$ by $(2/3)^{2d}$, or use $z^3D(z)E_j$ at $z=2^{-d}$ in binary. At the true dimension the leading eigenvalue is one and the other is strictly smaller. For $d\ge0$ the smaller eigenvalue stays below one. Thus exactly at the correct candidate the graded ranks are $(1,2,1,0)$ and this persists on every repeated lap. The scalar is supplied to the test. This is a way of detecting a threshold, without asserting that plain ranks estimate metric growth.
