# When an angular clock can replace three faces

[The missing classes](campaign57_threefold.md) · [Order and drift forecast](fiftyseven/jointorders.md) · [The Niven question](campaign57_niven.md) · [Direct calculations](fiftyseven/scaledlag.py) · [All clock thresholds through 128](../artifacts/campaign57/scaledlag.json) · [Tests](../test_composition57_threefold.py)

At $n=6$ the [complete census](campaign57_threefold.md) first finds ambiguous free count classes in which no single site is compulsory, among $n\ge3$. There are such classes for **every** $n\ge6$. An observation of their cyclic lag can replace all three face measurements. The choice of a single real measurement axis changes the required angular clock from linear to square-root growth.

## A physical lift of the three obligations

Use $E=(1,0),N=(0,1),D=(-1,-1)$. For any $h_1+h_2+h_3=n$ with all $h_i\ge2$ attach these directed circuits at the origin,
$$
 E^{h_1}N^{h_1}D^{h_1},\qquad N^{h_2}D^{h_2}E^{h_2},\qquad D^{h_3}E^{h_3}N^{h_3}.
$$
Their triangles occupy alternating sectors. They meet only at zero, and every other visited vertex has exactly one continuation. Hence this **entire count table** consists of their six orders. There are exactly two cyclic orders. A bounded face contains $h_i^2$ elementary triangles, all inner.

If any face has no puncture, its circuit contracts in the observed complement. The two remaining circuits have only one cyclic order. For the based target inserting the missing circuit at different positions preserves the entire observed word. Conversely a representative per face restores all targets. With zero, one, two or three faces read the numbers of distinct based receipts are $1,1,2,6$, and the corresponding free numbers are $1,1,1,2$. Every compulsory obligation is genuine and none is a singleton. The three separate choices also record why recovering the order of every pair is insufficient for the cyclic question.

With full counts and this one table, **three** copies suffice without loss, **six** for a reported copy loss, and **nine** for one copy and then an entire cell. In the last case a face with at most two copies can lose both, and three distinct sites per face attain the bound. If a surviving site can instead be installed after the losses, a single additional site repairs the missing face of an initially doubled triple whenever one is lost. No additional site cannot do so in that branch.

## Lag and phase

Let $R=\sum_j\overline{v_j}v_{j+1}$ with cyclic indexing. The interior repetitions give $(n-3)(|E|^2+|N|^2+|D|^2)=4(n-3)$. The six remaining changes reproduce the [two orientations at nine steps](campaign56_lagcell.md). Thus the two values in real coordinates are
$$
 A=(a,3),\quad B=(a+6,6),\qquad a=4n-18 .
$$
Knowing which value occurred identifies the free target. A first-letter mark additionally chooses one of three rotations, sharply. These are one and two fixed bits respectively when the lag is reported by a calibrated threshold. The mark requires a registered beginning.

After choosing a unit measurement axis, rotate the lag by an unknown angle in $[-\epsilon,\epsilon]$, project, then add an error of magnitude at most $\eta$. The same observation rule must distinguish the two possibilities uniformly. A common receipt is fatal. On the imaginary axis the exact condition is
$$
 2\eta < 3\cos\epsilon-(8n-30)\sin\epsilon,\qquad
 0\le\epsilon<\beta_0=\arctan\frac3{8n-30}.
$$
Up to the first contact both extremal readings occur at the outward endpoints. After it the uncertainty intervals can only expand. The common real component is harmless for a perfect clock but leaks into the measured coordinate under drift. Physically subtracting it *before* that rotation would restore the earlier angle. A correction after the projection with unknown angle has no such guarantee.

## The best single projection

Let $r=|A|$, $R_0=|B|$, and $\delta$ be their smaller angular separation. Here $A\cdot B=r^2+6a+9>r^2$, hence $\delta<\beta=\arccos(r/R_0)$. For $\epsilon<\beta$ the $B$-axis separates since $R_0\cos\epsilon>r$. At equality the shorter vector can point along $B$ and equal the midpoint of the two extremal rotations of $B$. Every scalar projection of the latter arc attains the midpoint reading by continuity. No axis can work there or later. Thus **$\beta$ is sharp** without additive noise.

For $0\le\epsilon<\beta$ the sharp allowed additive error is less than half
$$
 \sqrt{(R_0\cos\epsilon-r\cos\alpha)^2+
         (r\sin\alpha-R_0\sin\epsilon)_+^2},
 \qquad \alpha=(\delta-\epsilon)_+ .
$$
To verify this orient $B$ horizontally and $A$ below it. The largest horizontal coordinate of the short arc is $r\cos\alpha$. The left chord of the long arc is at $R_0\cos\epsilon$. If the closest horizontal projection meets that chord, the chord point and the short arc give an upper bound on the gap along **every** axis, since the projection of an arc contains that of its chord. The horizontal axis attains it. Otherwise the short arc is below the lower endpoint. Its upper right endpoint and the long arc's lower left endpoint give the stated distance. Both components of their displacement are positive. Projecting on that displacement attains the bound by the two coordinate inequalities. The same calculation applies with reflected signs.

## The finite-clock exception

Suppose an unknown phase is reported by its cell in an equispaced $M$-bin clock, with both endpoints admissible, and the measurement axis may use that report. The residual angle after centering is at most $\pi/M$. For zero additive error the exact prices for the fixed imaginary and optimally chosen nominal axes are
$$
 M_0=\lfloor\pi/\beta_0\rfloor+1\sim 8\pi n/3,\qquad
 M_*=\lfloor\pi/\beta\rfloor+1\sim \pi\sqrt{n/3}.
$$
These count phase states, with a fixed-width cost of $\lceil\log_2 M\rceil$ bits plus the reading. The second asymptotic follows from $\sin^2\beta=(12a+63)/((a+6)^2+36)\sim3/n$. The two axes suffice as specified even when the mark is demanded later.

| $n$ | Imaginary | Optimized |
| ---: | ---: | ---: |
| 6 | 20 | 4 |
| 7 | 28 | 4 |
| 10 | 53 | 5 |
| 32 | 237 | 10 |
| 128 | 1,041 | 21 |

There is one exact angular tie. For a rational multiple $\theta$ of $\pi$, if $\cos^2\theta$ is rational then $2\cos(2\theta)$ is a rational algebraic integer in $[-2,2]$. Indeed the polynomials $D_0=2,D_1=X,D_{j+1}=XD_j-D_{j-1}$ give $D_m(2\cos(2\theta))=2$ for a suitable positive $m$, and are monic for positive indices. Thus the rational squared cosine belongs to $\{0,1/4,1/2,3/4,1\}$. This is the [Niven mechanism](campaign57_niven.md) in a physical pricing decision.

The original $\cos^2\beta_0$ lies strictly between $3/4$ and one. For the optimized axis $\cos^2\beta=(a^2+9)/((a+6)^2+36)$ increases strictly from $1/4$ for $a\ge6$. The values $1/2$ and $3/4$ require respectively $a^2-12a-54=0$ and $a^2-36a-180=0$, neither with an integral root. Only $n=6$ gives a rational multiple, precisely $\beta=\pi/3$. Three bins fail and four work. This also distinguishes a genuine tie from near alignment without assuming any transcendental rounding.

For a reproducible calculation with $\cos^2\theta=c/d$, the sign of $\sin(k\theta)$ is the sign of $Z_k$ with $Z_0=0,Z_1=1$ and
$$
 Z_{k+1}=2c^{[k\ \mathrm{even}]}Z_k-dZ_{k-1}.
$$
This follows by dividing the usual sine recurrence by $\sin\theta$, multiplying by $d^{(k-1)/2}$ and removing $\sqrt c$ for even $k$. The first negative term gives the price. A preceding zero records equality. The result uses one fixed linear projection per reported phase cell. A nonlinear norm reading, a second axis or a drift-free raw clock changes the experiment.
