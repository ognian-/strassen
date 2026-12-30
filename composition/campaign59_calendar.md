# LIX · A sharp rate region for the damaged physical walk

[Forecast](fiftynine/covers.md) · [Physical reduction and search](fiftynine/calendar.py) · [Saved words](../artifacts/campaign59/calendar.json) · [Rate certificates](../artifacts/campaign59/support.json) · [Checks](../test_composition59_calendar.py) · [Causal access](campaign59_alarms.md)

The [earlier two exact extrema](campaign58_reverse.md#reverse-result-on-the-sixteen-site-walk) suggested studying small excess at the last date. Here both extrema change even at their own optimal **rates**. The first swap also provides an experiment with a compulsory decision made before the sender knows its own input.

## Physical order first

Keep the common labelled rows, ordered adjacent swaps, inversion cap thirteen, all 31 loss cases and the [shortest integral repair rule](campaign58_repairs.md#what-the-sender-knows). The lost reading belongs to the original 32-action service. Reveal its address to the decoder after repair. A stopped branch stays stopped. Initially let a single sender know every loss on $n$ boards, with a separate optimality test on each. Count histories at actions 1, 2 and 5, writing $E,L$ for the last two counts.

The census uses the integral suffix test on each ordered path before any reduction. Forward other requests to one of these eight, with the exact forwarding list and paths saved. Letters are addresses on the common basis, not dates along the route.

| Letter | a | b | c | d | e | f | u | v |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Lost row | 3 | 6 | 10 | 11 | 15 | 28 | 9 | 22 |

The reduced installation at end 3 is as follows. A listed letter is a separate leaf. A star is a **single** leaf serving both $u,v$.

| Name | First two swaps | Leaves |
|---|---|---|
| X | 4,5 | a b c u |
| Y | 4,12 | b c d e u |
| Z | 11,12 | c d e f v |
| W | 11,6 | $\ast$ |

**Lower test.** On the eight cases every physical leaf serves at most one, except that it can serve $u,v$ together. Each actual two-swap parent, with its own continuations, is contained in one displayed menu. In particular parents allowing both $u,v$ can be enlarged to W. Sending each real parent to its chosen enlargement never increases the history counts. **Upper test.** Every displayed child has a real path with that exact prefix. For each of the 31 cases there is a letter all of whose displayed paths serve that case. The tests delete the actual lost reading in the original order and evaluate the integral Hermite normal form. All paths use just 4 or 11 at the first date. The two letters $a,f$ have no common first swap. Thus **every attainable two-date pair also attains the three-date bound $2^n$ at the first swap**.

At end 1 only singleton leaves occur on this alphabet. Use $abc$ under $(5,4)$ and $cdefuv$ under $(14,13)$, choosing the overlap once. Again the full list lifts. Here $2^n,2^n,8^n$ are simultaneous minima by the same two private first letters and eight private last letters. With the end hidden before the first move even case $a$ requires two different actions. One end bit on a single board restores the informed comparison.

## Small boards and the first extra message

At end 3 the one-board alternatives are $(2,8)$ and $(3,7)$. Here is the full two-board result. The restriction uses only $a,f,u,v$.

| Parents | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---:|---:|---:|---:|---:|---:|
| All losses | 64 | 59 | 55 | 52 | 50 | 49 |
| Restricted | 16 | 13 | 12 | 11 | 10 | 9 |
| [Two triangles](campaign59_triangles.md) | 15 | 13 | 12 | 11 | 10 | 9 |

The four parents in $\{X,Z\}^2$ are forced. For every subset of the other twelve, group the demands by the word after collapsing $u,v$ into one symbol. Each possible last history belongs to just one group. Within the group branch on every available answer covering a designated outstanding demand and minimize the remaining count by recursion. No history can benefit two groups. Thus this is exact. The saved minimizing histories lift to simultaneous three-date solutions. The agreement on the last five columns of the lower two rows misses the difference in the very first one.

In all powers **one extra parent beyond $2^n$ reduces $8^n$ by exactly $5^{n-1}$**. The compulsory parents in $\{X,Z\}^n$ only have singleton leaves. Any one new parent with $k$ W positions has at most $5^{n-k}$ leaves covering at most $2^k$ requests each. For $k\ge1$ the net saving is at most $(2^k-1)5^{n-k}\le5^{n-1}$. Place W once and Z elsewhere to attain it. In particular a subexponential number of added parents cannot buy an exponential rate improvement.

Conversely **one extra leaf beyond $7^n$ saves exactly one of the $3^n$ parents**. Of the $7^n$ collapsed words, at most one can have more than a single leaf. In each other word the star positions force W. The words over $a,f,\ast$ with a unique leaf force mutually different parents. To attain the bound use X for $abc$, Z for $def$ and W for the star. Replace just the all-star history by two, under $XW^{n-1}$ and $ZW^{n-1}$, using $u$ and $v$ respectively. Both parents already exist. For general excess $b$ the same lower proof gives $E\ge3^n-b$. This contrasts with the [parity effect for triangles](campaign59_triangles.md).

## All exponential rates

Use base-two upper rates, writing $e,l$ for the corresponding exponential bases. For $0<\theta<1$ put
\[
 w=1-\theta,\quad A=(1+2^\theta)^{1/\theta},\quad D=2^{1/\theta},
 \quad G=A+D+1,\quad t=\min\left(\frac D{D+G},\,2^{-1/w}\right).
\]
Then the exact end-3 region consists of $e\ge2,\ l\ge7$ satisfying
\[
                e^w l^\theta\ \ge\ B(\theta)=G^\theta(1-t)^w+2t^w
                  \qquad(0<\theta<1).
\]
All bounds are on counts, with every request allowed. Use $l\ge e$ if requiring nondecreasing assigned budgets. Redundant early budget can always be discarded.

| Prescribed optimal rate | Other optimum base, certified interval | At the exact prescribed count |
|---|---|---:|
| $e=2$ | $7.4969< l_{\min}\le7.4971$ | 8 |
| $l=7$ | $2.4506< e_{\min}\le2.4507$ | 3 |

**Converse.** In letter order take
\[
       z_i=\left[\frac{1-t}G(A,D,1,A/2,A/2,D)_i\right]^w
       \quad(i=a,\ldots,f),\qquad z_u=z_v=t^w.
\]
Write $q=1/w$. On each of X,Y,Z the corresponding $q$-powers sum to one. On W the weights themselves sum to at most one. Their total is $B$. For a fixed $n$-board parent the vector indexed by its different terminal words of the total product weight served by each has $q$-norm at most one by multiplication. Thus $s$ children cover weight at most $s^\theta$ by Hölder. Summing over parents gives $B^n\le E^w L^\theta$. Duplicate coverage could only increase the counted resource.

**Construction.** Put $k=2/(1+2^\theta)$ and $r=(tG/((1-t)D))^\theta$. Allocate one unit at each letter across its possible parents, in the order of the table.
\[
\begin{array}{ll}
 X:&(1,k,k/2,kr)\\
 Y:&(1-k,(1-k)/2,(1-k)/(2-k),(1-k)/(2-k),(1-k)r)\\
 Z:&(1/2,1/(2-k),1/(2-k),1,r)\\
 W:&(1-r).
\end{array}
\]
The last amount applies to **each** of $u,v$ while paying for one child. Write $a_{pi}$ for these amounts. The sum of the four row $1/\theta$-norms is $B$. Indeed on the ordinary rows they are multiples of $z_i^{q-1}$, the multipliers being $k z_f^{1-q},(1-k)z_f^{1-q},z_f^{1-q}$. Each multiplier is the row norm and also the scalar product with $z$. If W has positive allocation, $2t^w=1$ so it too charges exactly the scalar product.

Normalize the row norms to a parent law $\pi$. Under a parent, choose a child with probabilities proportional to the $1/\theta$ powers of the row entries. If $s_{pi}$ is the probability of serving $i$, then $\sum_p\pi_p s_{pi}^\theta=1/B$. Condition the parent law by these powers and the child law on serving the request. This is precisely the displayed allocation as a channel on the letters. For any law of the input its weighted information $w I(X;P)+\theta I(X;P,Q)$ is at most $\log_2 B$. Indeed the average relative entropy costs against the trial parent and conditional child laws, the latter charged at weight $\theta$, telescope to $\log_2 B$. Using the actual output laws can only decrease the costs. Here $X$ denotes the request in the information formulas.

The inequalities for every $\theta$ imply simultaneous feasibility for each input law by separation of the convex upper image of the two informations. Equivalently take the convex hull of just the displayed channels including endpoint limits. Every linear test with nonnegative weights has a feasible point there, so the hull intersects the required lower rectangle. Mixing those channels only reduces the informations. The [type construction](campaign58_rates.md#a-general-two-date-calculation) turns this into deterministic history lists with polynomial overhead. Using the full tuple when sending is material.

**Verifiable endpoints.** The [integer checker](fiftynine/support.py) emits for each excluded corner one rational slope and eight rational weights with the three norm constraints and the W constraint. These already contradict the proposed budgets. For each included corner it covers $[0,1]$ by intervals. On each use just one rational pair $k,r$ in the displayed allocation. The logarithm of the sum of the row norms is convex in $\theta$ by Hölder within each row and then across rows, so checking both endpoints suffices. At zero use maxima. At one use sums. The code proposes powers using floating point and encloses each by comparing **integer powers**. The tests independently replay using high precision. A failure at an endpoint under one fixed allocation alone would not have excluded a budget.


## The first excess in exponential scale

Having a private partition at the final date gives another result. It quantifies how much of the required final budget is extra. This part uses the four displayed menus, including W as an available choice on every special position. It does not apply verbatim to triangles.

Let $T$ merge $u,v$ and leave the other six letters alone. On this seven-letter alphabet require W at the star and the ordinary menus elsewhere. Write $K(p)$ for the minimum $I(T;P)$ under that restriction and input law $p$. For a full law $\mu$ with merged law $p$, set
\[
 J_R(\mu)=\min\{I(X;P,Q): I(X;P)\le R\}
\]
over all legal channels at the two dates. Take $1\le R<\log_2 3$. The least exponential rate of the **excess** $b=L-7^n$ at allowed early rate $R$ is exactly
\[
       S(R)=\sup_{p:K(p)>R}\ \sup_{\mu:T_*\mu=p}J_R(\mu).
\]
Here an exponent is a limsup of $n^{-1}\log_2\max(1,b)$ and arbitrary subexponential factors are allowed at both dates. There is always a hard $p$ in this range, for example uniform on $a,f,\ast$.

* On a merged type with $K(p)\le R$, cover by parent types at rate $R$ and choose one leaf per merged word. Every refinement is served. On all other types use the full two-date construction separately for each refinement type. The polynomial prefactors are uniform on the finite alphabets, giving the upper bound.
* In the reverse direction each leaf can be assigned to only one merged word. Thus for **any** collection of merged words the total number of leaves for it is at most its size plus $b$, since every other word needs one. A controller for the full physical board induces a reduced controller with no more histories, so the same bound applies after reduction. For independent input with law $\mu$ restrict to merged words typical for $p$. Their number is at most $2^{n(H(p)+o(1))}$ with probability tending to one. The total entropy of the terminal history is at most $\log_2(2^{n(H(p)+o(1))}+b)+o(n)$ by charging a flag and the exceptional histories. The independent-coordinate converse gives $J_R(\mu)\le\max(H(p),\text{excess rate})$.
* For every $K(p)>R$ the supremum over refinements is **strictly** greater than $H(p)$. Split each star equally. The final history always determines $T$. To convey no more information than $T$ it must reveal nothing about the split even given $T$, hence use W for every star. Then the early price is at least $K(p)$. Compactness gives strictness. If there are no stars, $K(p)\le1$ by X,Z. These arguments prove the asserted converse, without any continuity assumption on $J_R$.

There is a useful exact consequence at the opposite corner. **The minimum early base with vanishing relative excess is precisely the optimum base at $l=7$.** More explicitly, above that early threshold one can take $b\le(7-\delta)^n$ for some $\delta>0$ depending on the margin. For the uniform merged law, always choose W on the star. On the six other letters use the limiting allocation $k=2/3$. Its ordinary information under their uniform law is $(\log_2 3)/2$. The total early information is
\[
                 h_2(1/7)+\frac67\frac{\log_2 3}2
                   =\log_2(2.41319\ldots).
\]
This is strictly below the certified threshold. Thus all $K(p)>R$ lie outside a fixed neighbourhood of the uniform law, where $H(p)\le\log_2 7-\epsilon$. Mix the channel for the optimal corner with a fixed small fraction of a merged channel costing at most $\log_2 3$ early and $H(p)$ late. The margin in $R$ pays for this choice uniformly, proving the bound. A diagonal sequence of increasing block lengths takes the margin to zero while keeping relative excess vanishing. The reverse inequality is immediate from the rate region. This is a distinction between an exact terminal optimum, its relative approximation and its exponential approximation which could not be decided by the original two endpoints.
