# A sparse congruence controls a whole bad cell

[Forecast](campaign63_observations_forecast.md) · [LXI construction](campaign61_observations_transport.md#fitting-the-past-to-the-cuts) · [LXII lower threshold](campaign62_observations_joint.md#the-past-and-future-tradeoff) · [Checks](sixtythree/observations_guard.py) · [Lifts](../artifacts/campaign63/observations_guard.json)

Keep the adjacency guard on the future and all original letter, parity, open endpoint and arithmetic conventions. Let $L=\log_2 3$, $b=3/2$, $\beta=2/3$, $r=b\varphi$. Full guarded growth of $2f\log_2 r+O(\log f)$ bits is already attained by
$$
 n=(1+L)L f+O(\log f).
$$
This drops the sufficient leading coefficient from 4.92553 to **4.09707**, the ordinary threshold. The necessary coefficient remains $(1+L)\log_2 r$, about **3.30669**. No distribution assumption on the gaps between consecutive guarded cuts is required.

## Why an exceptionally dense set of failures freezes the slope

Use the directed grids of [LXI](campaign61_observations_transport.md#exact-one-sided-cuts-in-any-fixed-interior-window). In two fixed interior windows at mutual gaps strictly between $\delta/2$ and $\delta$ with $\delta=1/16$, take $\Omega(r^f)$ lower cuts at right and as many upper cuts at left. All have first letter zero and end by a specified odd digit from zero. Write $F=f-1$, $c=N/3^F$, $h=3^{-F}$. Distinct cuts in each window have spacing at least $2h$. The first $F$ steps take the cut to zero through strict branches with no adjacent odd digits.

For a right cut use $(c,c+h)$ and let
$$
 k=\lceil LF+20\log_2 f\rceil,\quad M=h2^{k-1}.
$$
Each cell has $M+O(1)$ candidates $R=n'/2^k$ with $n'$ odd, each lying on its unique forward path from $+1$. A failure at age $t$ means the position $t$ steps before $R$ lacks clearance $\delta\beta^t$ on its lower side. Then for some integer $v$,
$$
 n'\equiv 2^{k-t+1}v\pmod {3^t},\qquad
 |v|=O(3^t).
$$
In fact $2^{t-1}R- v=b^t 2^{t-1}x$ for $-1\le x\le-1+\delta\beta^t$. Thus $v$ runs over an interval of length at most $(\delta+h)2^{t-1}$, and
$|v+(-3^t/2)|=O(2^t)$ uniformly.

For $t\le 10\log_2 f$ sum the LXI bound $((\delta+h)2^{t-1}+1)(M/3^t+1)$. It excludes at most $(\delta+1/2+o(1))M$ candidates per cell. For $t>0.54 f$ all failures together over the entire grid are $O(2^k\beta^{0.54f})$ by counting descendants of the near-clip positions. This is $o(Mr^f)$ since $3\beta^{0.54}<r$. Hence, apart from $o(r^f)$ cells, a completely lost right cell has some intermediate age with at least $M/(5f)$ failures.

At that age let $v'=2v-3^t$ and use the points $(n',v')$ in a rectangle of sides $O(M),O(2^t)$. They lie in the same lattice
$$
 n'\equiv 2^{k-t}v'\pmod {3^t}.
$$
They must be collinear. Otherwise triangulating their convex hull with every point as a vertex gives at least $M/(5f)-2$ triangles, each of area at least $3^t/2$. This contradicts the rectangle bound since $f\beta^t=o(1)$. A smallest nonzero step on the line within this lattice, oriented to increase $n'$, has coordinates $(m,w)$ satisfying
$$
 1\le m=O(f),\qquad |w|=O(f2^t/M),\qquad 2^{k-t}w=m+3^t a.
$$
Indeed the span of the points is at least their number minus one times that step. For each $m$ the congruence determines at most one such $w$ because this interval is much shorter than $3^t$. In particular there are only $O(f)$ possible slopes across **all** the cells at this age. Here $a\ne0$ as $2^{k-t}\gg f$, and $|a|\ll f3^{F-t}$.

## Send the slope back through the ordered cuts

For a failed candidate, $n'w\equiv m v'\pmod {3^t}$. Substitute $n'=2^kN/3^F+O(M)$, using $v'=O(2^t)$. With $\|\cdot\|$ denoting distance to an integer this forces
$$
                    \|a2^t N/3^F\|\ll f\beta^t .
$$
A count on the whole ternary grid would lose the benefit of the guard here. Instead let $s=v_3(a)$, $u=\min(t,F-s)$, $l=F-s-u$. Then $t-u=O(\log f)$ and $l\ge0$ for large $f$. Read the last $l$ digits of each length-$F$ trajectory to zero. There are $O(r^l)$ such suffixes by the [uniform inverse-path estimate](campaign61_observations_transport.md#from-an-average-to-a-uniform-bound). Each fixes $N$ modulo $3^l$. The next $u$ digits read backwards are determined by $N$ modulo $3^{l+u}$ by the consecutive-three-choices rule, valid even upon discarding the guard.

Among the $3^u$ possible extensions $N=N_0+3^l z$ the displayed condition selects at most
$O(1+f\beta^t3^u)=O(f2^t)$, since $2^t a/3^s$ permutes the residues modulo $3^u$. Each such extension admits at most $O(r^s)$ remaining prefixes by the same uniform bound at the current interior point. Thus a fixed slope costs
$$
 O(fr^{F-u}2^t)
$$
cuts. If $s\le F-t$, this is $O(fr^F(2/r)^t)$. For $s>F-t$, the stronger estimate $O(r^{F-u}(1+f\beta^t3^u))$ gives at most that order again for the second summand, as $3/r>1$ and $u<t$. The first summand has $u=t-O(\log f)$ with $3^{t-u}\ll f$, hence also fits. Summing over the slopes and intermediate ages gives
$$
 O\left(f^2 r^F\sum_{t>10\log_2 f}(2/r)^t\right)=o(r^f).
$$
In particular divisibility of the slope by a large power of three costs no exponential factor. Those digits were placed in the **remaining prefix**, not counted as free ternary symbols.

## The other end and a scale test

Choose one working $R$ per surviving right cell and let $B=\delta\beta^k$. For each left cell just below its upper cut, use $l'=1-(R-L')\beta^k$ and $j=\lceil LF+k\log_2 b+4\log_2 f\rceil$ steps from $-1$ to $l'$. The transformed cells have $h\beta^k2^{j-1}+O(1)$ candidates. Through age $0.54 f$ the opposing clip cannot be within $2B$ of 1 after the same digits because $2^{-t}>2B$. Later failures of the required upper clearance cost $O(2^j B\beta^{0.54 f})$ grid points, losing only $o(r^f)$ entire left cells per $R$. The LXI concatenation therefore fits in $1+j+k$ letters and separates $\Omega(r^{2f})$ languages with the original integer lifts. The converse count from LXII applies unchanged.

More generally, suppose at some $a_0\in[\log_2 r,L]$ each of those two directed windows has $r^{f-o(f)}$ cuts separated by $2h$ for $h=2^{-a_0 f}$. For any sufficiently small fixed $\epsilon>0$ take $k=\lceil a_0 f+\epsilon f\rceil$, $j=\lceil a_0f+k\log_2 b+\epsilon f\rceil$. End the first age range at $\epsilon f/2$. The new $M$ absorbs its errors. The slope proof uses the same $F$ and $|a|\ll f/(3^t h)\ll f3^{F-t}$ and now loses only exponentially fewer than $r^f$ cuts. Late failures still have a strict exponential margin since $h^{-1}\le3^f$. The left clearance uses $a_0\log_2 b>0.54$. This proves sufficiency arbitrarily close to $(1+L)a_0$ conditional **only on that packing estimate**. A mean spacing calculation does not prove the estimate.

The finite panel compares packed and total directed counts and actual near-clip failures. The old two histories still have the guarded alternatives with integer lifts. Keeping the last parity is essential even when the ordinary endpoint count has the same sufficient age. The [two-price lock switches](campaign62_observations_joint.md#a-switch-that-remains-wrong-at-arbitrarily-late-finite-quotas) belong to the separate resource experiment and are retained under both polling conventions.

## Exactly what the mean-spacing conjecture would require

Let $a=\log_2 r$ and let $E_f$ be the set of starts strictly inside $(-1,1)$ whose trajectory with some allowed displacements first touches either boundary at a time $1\le t\le f$. Impose the adjacent-odd guard, with no restriction on the starting letter. Let $P_f$ be the largest size of a subset of $E_f$ with pairwise spacing at least $r^{-f}$. We obtain the equivalence
$$
 \begin{array}{c}
 \log_2 R_g(\lfloor (1+L)af\rfloor,f)=2af-o(f)
 \end{array}
 \quad\Longleftrightarrow\quad
 \log_2 P_f=af-o(f).
$$
This criterion uses **one unsigned set of first hits**, with no search over past histories or pairs of open endpoints. It does not evaluate the remaining packing exponent.

### Necessity

A future letter word is admissible on a finite union of open intervals. The boundary of each displacement branch in the interior is among these first hits, since at a limiting boundary at least one clip equality occurs. Thus relative positions including ties to $E_f$ suffice to classify one free end. By LXI, $|E_f|=O(r^f)$.

Use [the joint age count](campaign62_observations_joint.md#why-the-age-of-a-pair-of-clips-costs-more). To reach full exponent some age class must reach it, since signs, final letter and ages contribute polynomially many choices. It must have two free ends. Write $k$ for the younger age and $s$ for the number of steps from the pre-split component to the final one, or zero when no split is needed. The two upper bounds in bits, up to $O(\log f)$, are
$$
                        k+af,\qquad n-s-(L-1)k.
$$
The second counts exact endpoint pairs **before** the split. The split and later two-component moves use only the deterministic even continuations on each surviving end, or at most $O(1)$ sign choices at the split itself. It follows that $k=af+o(f)$ and $s=o(f)$.

A maximal packing covers the cut set by $P_f$ intervals of length $2r^{-f}$. The final younger endpoint has only $2^{o(f)}$ possible values in any one such interval. Before the split it is in a grid of spacing $2^{1-k}$, and each of at most $5^s$ displacement strings multiplies distances by $b^s$. No subsequent clip occurs on that free end. Outside the union of the covering intervals at most $P_f+1$ additional relative positions occur. Thus the whole class gives at most $2^{o(f)}P_f r^f$ answers, proving necessity.

### Every first hit gives a directed test

Conversely choose a separated family of size $r^{f-o(f)}$. Pigeonhole its hitting time $t$ and terminal sign. Then $t=f-o(f)$ by the uniform upper bound. An end at $e=\pm1$ with last displacement $d$ has immediate predecessor $\beta(e-d)$.

* If $d$ is odd, this predecessor is zero. Use either final odd digit.
* If $d$ is even and the preceding digit is even or absent, replace $d$ by $d-e$, an odd digit reaching zero. Append a zero and then either final odd digit.
* If $d$ is even after an odd digit, replace $d$ by $d-e+e'$ to choose the terminal sign $e'=\pm1$. The last digit is now zero or has magnitude two. In the latter case the competing displacement of opposite sign cannot work. The previous odd digit had to have the sign of the predecessor $\pm\beta$. Its entire possible arrival range excludes the opposing departure half beyond $\mp\beta$.

Each is a strict branch up to the new endpoint, and the prescribed last odd digit fixes all earlier signs, as in LXI. Therefore each chosen test works only on the indicated side. In the third case the previous odd fixes the earlier signs and the last choice has just been checked separately. Both directions retain the same cut. The [small test](../artifacts/campaign63/observations_guard.json) tries every displacement alternative through first hit five and both terminal orientations, including 56 third-case checks at time five alone.

Keep one of the three types by another constant pigeonhole. Place the resulting family inside either window using the fixed even-then-odd prefix of LXI with enough intervening zeros. This is a fixed affine contraction. Discarding all but a fixed stride in sorted order restores spacing at least $2r^{-f}$ in each window. The first two digits are zero and the starting letter is common. The suffix estimate for a fixed terminal boundary point follows by the same one-sided bound as for zero. The residue argument is unchanged with $F$ equal to the full length and the terminal point fixed, since its numerator contribution is then fixed too. Thus the scale test applies.

For precision about deadlines, run the construction at input horizon $g=\lfloor (1-\eta) f\rfloor$ with any small fixed $\eta>0$. For the two types ending through zero insert arbitrary zeros there, keeping the previous shorter formula for the cut. For the third type extend a test of length $t$ after its last digit by a fixed interior continuation from $\pm1$. The first new digit can be odd because the last one was even. Choose $\mp1$ to reach $\pm1/2$. Continue by the even map, always using the unique strict displacement for the current dyadic value. The denominator remains a positive power of two with odd numerator, so a clip equality cannot intervene. All added steps are strict at the cut. The prior forbidden side cannot be restored by any extension. This retains the **same local boundary**, which is all that the open interval used for separation needs. Use the original length through the first clip in the slope count. If $t=g-o(g)$ and there is a bounded added prefix this length is $g+o(g)$. Its uniform estimate may cost $r^{o(g)}$, absorbed by the exponentially small fraction from the positive $\epsilon$. No previous shifts of the numerator or shorter-scale estimates are then required. Use spacing of order $r^{-g}$ and apply the scale test with $g$ in place of its original horizon. With fixed $\eta$ and sufficiently small $\epsilon$ we have $k+j+1\le (1+L)af$, so initial idle padding fits. This gives $2ag-o(g)$ bits at the requested deadline. Let $\eta$ decrease to zero. This proves sufficiency at the stated leading coefficient.
