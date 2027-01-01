# Mixing exponentially many prefixes at the same spacing

[Prediction](campaign65_observations_forecast.md) · [Earlier schedule](campaign64_observations_guard.md) · [Control](sixtyfive/observations_guard.py) · [Exact counts](../artifacts/campaign65/observations_guard.json)

**A genuine gain over one prescribed parity.** Keep $b=3/2$, $B=\log_2 b$, $L=\log_2 3$, $g=\log_2\varphi$, $a=B+g$, $r=b\varphi$ and the same arithmetic, adjacency and directed boundary guards. Put
$$
 \tau=\cos(\pi/18),\quad
 \eta=\frac{-0.26\log_2\tau}{2L}>0.001811,\quad
 c_*(\alpha)= B+g(\alpha-B)+\eta(L-\alpha).
$$
For $a\le\alpha\le L$ the first-hit packing at spacing $2^{-\alpha f}$ has at least $c_*(\alpha)f-O(\log f)$ bits in either original window, using either terminal sign. At past deadline $\lfloor(1+L)\alpha f\rfloor$ the log number of continuation languages is at least **$2c_*(\alpha) f-O(\log f)$**. Thus at mean spacing we get 1.0674882 bits per date at one end and 2.1349764 at two. This does not attain the full rate. The change is a positive exponential factor, despite the small numerical improvement.

## A two-digit test on common displacements

Let $Y$ be the numerators over $3^q$ of all strict $q$-step guarded paths to zero (the next step is a designated odd clip). Read digits backwards. From a specified endpoint there are at most three consecutive choices for the last displacement $d$, as $|y-d|<3/2$. The numerator modulo three determines which. Continuing gives a unique suffix of length $i$ from the numerator modulo $3^i$. Above each such residue, **one of the nine next two-digit extensions is missing**. In the case of three choices at least one is odd and can be preceded only by an even displacement. This also applies when we restrict $Y$ further.

Take the uniform probability on $Y$, and let $P_i$ denote its projection modulo $3^i$. For a displacement $e$ define the square-root affinity
$$
 C_i(e)=\sum_x\sqrt{P_i(x)P_i(x+e)}.
$$
It starts at one, depends just on the first $i$ digits and decreases weakly by Cauchy. At any positive node $e\bmod 3^i$ **at most one** next trit can have any extension satisfying $C_{i+2}>\tau C_i$.

Indeed, condition on matched residues $x,x+e$ and take unit vectors of square roots of their next two-digit laws. Going down two levels gives the weighted average of inner products with the second vector cyclically shifted, weights $\sqrt{P_i(x)P_i(x+e)}/C_i$. The carry is common to both trial shifts. Two candidates with different next trits use second vectors differing by a cyclic translation of order nine. For a unit vector missing one position, the inner product with that translate is at most $\cos(\pi/9)$. Order the positions by the translation step, cut at a zero and use the symmetric nearest-neighbour matrix of the eight-point path with weights $1/2$. Its eigenvectors $\sin(k\pi j/9)$ give this maximum eigenvalue. The mean of the two translated vectors has norm at most $\sqrt{(1+\cos(\pi/9))/2}=\tau$. The weighted average cannot make both affinities exceed the bound.

At each node designate the exceptional trit if it exists, any single trit otherwise. For $v\le q$, a displacement differing from the designated choice at more than $0.26v$ of its first $v-1$ steps suffers that many two-step losses. At least half the losses have the same starting parity, hence are disjoint. Thus $C_v\le\tau^{0.13v}$. The exceptions number at most
$$
 \sum_{j\le0.26v}\binom{v-1}{j}2^j\cdot3
 \le 2^{(H_2(0.26)+0.26)v+O(1)} .
$$
Here $H_2$ is binary entropy. To recover the displacement record the departure dates from the designated path and one of two alternatives at each. This is a reverse transfer from the [digit adviser](campaign65_observations_gates.md). A common test tree matters even if different suffixes have different missing children. In return, the affinity argument shows why it is enough to bound an average over simultaneously possible chart shifts.

## Counting close pairs

Write $F=f-1=p+q$ with $p=\lfloor(L-\alpha)f\rfloor$ and let $v=\lceil p/L\rceil$. Then $v\le q$ for large $f$. Every strict cut has numerator
$$
             N=2^p M+3^q K,\qquad M\in Y,
$$
where $K$ indexes the prefix branch taking $x$ to $(3^p x-K)/2^p$. There are $O(r^p)$ distinct $K$. Sum the [per-string slope and inverse bounds](campaign61_observations_transport.md#from-an-average-to-a-uniform-bound) over first clip ages and allowed strings. For one string, all discontinuity preimages have denominator dividing $3^p$ and their number is $O(b^p)$. On a window of width $O(b^{-p})$ there are only **polynomially many** pieces per string. With $j$ steps remaining the width on a single surviving branch is $O(b^{-j})$. Take a block of $\lfloor Bj/(2L)\rfloor$ steps. The denominator bound allows at most one break in that image when $j$ is large. After $O(\log p)$ such blocks only boundedly many steps remain. Therefore at most $\varphi^p\operatorname{poly}(f)$ different $K$ meet such a window, or lie within $O(2^p)$ of a fixed $K$.

Count ordered pairs at distance at most any fixed multiple of $2^p/3^F$. For a fixed $K$, write $d=K'-K$, $e=M'-M$. We must have
$$
          |d|=O(2^p),\qquad |2^pe+3^q d|=O(2^p).
$$
Only boundedly many $e$ per $d$ are possible. And for each $e\bmod3^v$ only boundedly many pairs $(d,e)$ occur. Indeed the small residual on the left before taking absolute values is fixed modulo $3^v$ and thus has boundedly many possibilities. Each fixes $d\bmod 2^p$ and hence leaves boundedly many $d$.

For each displacement the count of compatible suffix pairs is at most $|Y| C_v(e)$, by the minimum of the two fibre sizes on every residue. The exceptional set costs at most $2^{1.08675v+O(1)}|Y|$, smaller than $\varphi^p 2^{-\eta p}|Y|$ since $L(g-\eta)>1.097$. All other displacements together cost at most $\operatorname{poly}(f)\varphi^p 2^{-\eta p}|Y|$ by the local prefix count. Consequently the graph of close pairs, including loops, has
$$
        O\big(\operatorname{poly}(f) r^F\varphi^p 2^{-\eta p}\big)
$$
ordered incidences. In either window the [original construction](campaign61_observations_transport.md#exact-one-sided-cuts-in-any-fixed-interior-window) gives $\Omega(r^F)$ vertices with the required initial and terminal digits. Retaining vertices earliest among their closed neighbours in a random order gives in expectation the sum of reciprocal closed degrees. Cauchy gives the asserted packing, also after deleting $o(r^F)$ vertices first. A single fixed parity prefix supplies at most $O(b^p r^q)$ points, so at least $2^{\eta p}/\operatorname{poly}(f)$ different parity prefixes really occur.

## Apply the directed past before packing

Use the [LXIV lattice proof](campaign64_observations_guard.md#why-this-sparser-family-still-survives-the-past) with all dates now guarded, $h=2^{-\alpha f}$ and $\theta=0.34\alpha$. For the short ages the argument is per launch cell and needs no separation. At intermediate ages the common-slope proof counts lost cut **numerators**. Each block of $u$ inverse digits determined by only $v'$ of them now saves $r^{u-v'}$, with $u-v'\ge (1-1/L)t-2\log_3 f-O(1)$ at age $t>60\log_2 f$. Thus the total for these ages remains $o(r^F)$. For the late ages the old bound on disjoint lost cells must change. Any interval of length $2h$ meets at most $\operatorname{poly}(f)\varphi^p$ cut numerators by the local prefix count and boundedly many $M$ per prefix. Multiply the old bound on a disjoint subfamily by this number, using a maximal disjoint subfamily. The exponent is
$$
          \alpha-B\theta+g(L-\alpha)<a,
$$
as in the earlier strict inequality. Thus only $o(r^F)$ right vertices are lost. Pack them first. For each chosen right endpoint the same left estimate works uniformly with its actual integer lift. Pack the surviving left endpoints **for that right endpoint**. The elementary directed tests distinguish either different right cells or different left cells at the same right value. Both deadline rounding and padding as before cost $O(\log f)$ bits.

The finite control checks ages six through twelve, both actual sign choices inherited from the earlier guard test, odd adjacency, the numerator decomposition on both windows, and separation on the whole board. For the last suffix tree it encloses the conditional affinities by integer square roots and bounds the second surviving trit through five levels. The old directed integer lifts, age rescues and lock prices are retained. The argument does not prove a uniform distribution of displacements, separation at full entropy, or an earlier full-rate deadline.
