# One catalogue of entire maps for several moving charts

[Periodic pilot](campaign55_julia.md) · [LIV strip argument](campaign54_dimension.md) · [Prior protocol](fiftyfive/incoming_protocol.md) · [Finite checks](fiftyfive/pairedstrips.py) · [Certificate](../artifacts/campaign55/pairedstrips.json)

## Three readings on the two placements

Use the pilot's two marked walks starting at $0$, then $1$, then $1+2i$ or $3+2i$, then $3,4$ and the closing edge to zero. These are the two placements of the same index list $(1,2,14,28,29)$. Write $v_j=c_{j+1}-c_j$. Move by $Z\mapsto c_{j+1}+H_j(Z-c_j)$. The chart translations telescope even if the labels repeat. Through order seven at every integer each map in its chart agrees with
$$F(z)=z+1/4-(z/2+1/4)\cos\pi z.$$
The local integer dynamics always uses **one shortcut step per edge**. The second clock below labels the gain. It never replaces $F$ by the ordinary integer step.

Use $h=1/2,\ u=z-h$, and the explicit pilot $H_{a,0}$ with $s=8$:
$$
 H_{a,0}=F+e^{-8u^2}\sin^8(\pi z)
 \left[-1/4+(a-1-\pi/2)u+(-\pi/2-2-\pi^2)u^2\right].
$$
Three controls keep the gain rule fixed across both placements.

* With the same gain stream on both walks the local returns coincide. Moving origins by itself has no effect.
* Use $a_j=2^{\chi_j}$ for the signed ray difference at the pilot's two punctures. The exponent words are $(0,0,-1,0,0)$ and $(0,1,0,0,0)$. Their multipliers are $1/2$ and $2$ even after erasing phase. If recording this observable for a full joint clock period, raise them to the second or third power respectively according to the clock length.
* For a wave use $a_j=2^{\Re(v_j m_j^{i\gamma})}$. Take the repeating labels $(1,2)$ on the shortcut clock and $(1,4,2)$ on the ordinary clock, starting at their first entry. This deliberately replaces the variable label schedule in the [marked wave](campaign55_spirals.md). Across a full joint lap of 10 or 15 edges the exponent sums vanish for **every** frequency, including after any change of the clocks' relative origin. Each displacement meets each clock position exactly once.

At $\gamma=\pi/\log 2$ all wave phases are signs. Both first and second return derivatives agree. The **third** distinguishes the walk even without the starting phase on this joint lap. Set $K=8+4\pi^2,\ C=K(1+\pi/2)-\pi^3/12$. The cubic coefficient of a single map is $C-Ka$ and its quadratic vanishes. For a unit multiplier lap the cubic coefficient becomes
$$
      CU-KV,\qquad A_j=\prod_{l<j} a_l,\quad
      U=\sum_j A_j^2/a_j,\quad V=\sum_j A_j^2 .
$$
Each incoming cubic is multiplied by the later product $1/(A_ja_j)$ after substitution of $A_j u$. The following intervals are rounded outwards over the two positions, at the joint basepoint and for the uniform phase mean.

| Clock | Based left | Based right | Mean left | Mean right |
|---|---:|---:|---:|---:|
| Shortcut | (42329,42330) | (1916,1917) | (6034331,6034332) | (4370854,4370855) |
| Ordinary | (3899,3900) | (485654,485655) | (26575743,26575744) | (85209250,85209251) |

The certificate bounds $\pi$ by the alternating arctangent series in Machin's identity, then compares **every** cross-placement pair of phase intervals. Overlaps are zero on either clock. Every coefficient is positive. Since the coefficient in the $l$th iterate of a unit return is $l(CU-KV)$, these points are in the Julia set of their respective return. Indeed any subsequential spherical limit would be finite at the fixed point, hence finite on some disk there. Local uniform convergence on a smaller disk would bound the coefficients by Cauchy's estimate. This proves nonnormality even though the multiplier alone is inconclusive.

## Is one family enough for several independent dimensions?

Yes. Use the same two strips and chronological guard $K_D$ as in [LIV](campaign54_dimension.md#exactly-which-pairs-of-dimensions-are-possible). On every finite prefix, starting at 1 on the right, each step $q\mapsto 2q$ or $(2q+1)/3$ must stay at most $D$. For a schedule of gains $\omega$ select inverse branches according to the bits, with the map at date $j$ determined only by $\omega_j$. Write $D_{70},D_{94}$ for the Hausdorff dimensions of these two images. They are dimensions of particular compact subsets of the return Julia set. Points stay bounded and have an unbounded derivative along laps, which precludes normality as above.

**Simultaneous interpolation theorem.** Given finitely many strictly periodic words of positive gains, identify words that generate the same infinite stream up to cyclic shift. Assign to each remaining class an arbitrary pair $0<A_i<B_i<1$. There is one function entire in both gain and chart variable, real for real arguments, realizing all those pairs at once. At the gains in use we may also prescribe any common finite order of agreement with $F$ at every integer and any finite Taylor polynomial at $h$ per gain. In particular keep the full cubic above. The strips are required only at the given gains. No separate placement variable is supplied to the function.

These are all the restrictions. Shifting the phase preserves dimensions. Deleting the first bit maps into the next guarded language and arbitrary prepended ones are allowed. Each finite inverse branch composition is bi-Lipschitz. Thus one may compare in either direction. The strict bounds follow from the [pilot](campaign55_julia.md), using blocks with lengths synchronized to the period.

**Proof of sufficiency.** The point is to encode a finite future **of gains as well as bits** in a single real variable. Let $g$ count distinct gains. Use the alphabet of $2g$ pairs $(a,b)$ in two groups by bit. Choose memory $k\ge42$ distinguishing all distinct infinite gain futures at every phase, for example a sufficiently large multiple of all periods. A recognized future has a unique predecessor gain and a unique class.

Use the [two LIV context graphs](campaign54_dimension.md#two-disjoint-families-of-short-histories) on bits. Family A concatenates $011,0111$. Family B concatenates $P1^{18},P1^{19}$ with $P=000000111110$. Include their shifts. They lie respectively in $K_{10},K_{94}$ and $P$ violates the 70 guard. A family edge prepends an allowed bit to the first 42 bits of the future context. Require the gain to be the recognized predecessor too. On a backward path of such edges the family and the gain class remain fixed. There are $d=1$ or $2$ allowed predecessors, with a choice at least once every 31 steps. All other edges, including any from an unrecognized context, are called exceptions.

For each class take a compact rectangle
$$0<u_i^-<A_i<u_i^+<B_i,\qquad 0<v_i^-<B_i<v_i^+<1.$$
Use the product of these rectangles. On family edges set inverse derivative magnitude $r=(1-\epsilon)d^{-1/x}$ with $x=u_i$ on A, $x=v_i$ on B. On exceptions set $r=\alpha$. Thus the sum over **all** prepended symbols is at most $1-\epsilon+2g\alpha<1$ for small $\alpha$.

Here are the changes needed to realize these derivatives. Give each vertex $w$ total gap mass $G(w)=\eta^{|w|}$ through depth $k$. At greater depths take $G(lw)=r(l,w_{:k})G(w)$. Summing by prepending gives finite total $S$ arbitrarily close to one for sufficiently small $\eta$, uniformly in parameters. Allocate an interval in $[4.5,5.5]$ of length $\sum_z G(wz)/S$ per vertex including its empty extension. Arrange the children in alphabet order with $2g-1$ positive separating gaps totaling $G(w)/S$. Use the same proportions everywhere with at least 95 percent on the central gap. Reverse the order **and the gap proportions** for an odd number of ones. Thus every first child lies near the end appropriate to its bit, well inside the relevant strip.

On each depth-$k$ interval the arrangement after prepending $l$ is an affine copy of signed slope $(-1)^b r$. For each shorter gap the corresponding mean derivative magnitude is $\eta$. Fill these gaps with positive endpoint ramps, then extend the inverse maps to $[4,6]$, exactly as in the [two-letter construction](campaign54_dimension.md#prescribing-inverse-slopes). Magnitudes stay strictly below one, uniformly positive. For each fixed gain the two inverse images have disjoint strips. Invert there and extend by endpoint tangents across the rest of each strip. No forward branch is required to match one for a different gain on the same interval. This yields continuously varying $C^1$ models with strict covering margins.

For each gain choose an entire base with the required jets, obtained by finite Taylor correction of $F$ multiplied by $\sin^{2q}(\pi z)$ for sufficiently large $2q$. This factor is a unit at $h$. Approximate the discrepancy divided by $\sin^{2q}(\pi z)u^{l+1}e^{-z^2}$ in $C^1$ on the strips, for order $l$ prescribed at $h$. Join across the middle gap by cubic Hermite interpolation and use Bernstein approximation of the derivative followed by integration. This is uniform in the compact parameter set and continuous in the parameters. Multiply back and add the base. Finally interpolate the finite list of resulting corrections to $F$ by Lagrange polynomials in the gain variable. All integer jets still agree.

For clarity, fix a class. A 31-step backward block now has only $2^{31}$ bit paths for its fixed gain sequence. At $u_i^-$ the sum of derivative powers $A_i$ on the 70 language is at most
$$2^{1-A_i/u_i^-}+2^{31}\alpha^{A_i}<1.$$
Indeed B is forbidden, every full A block has a choice, and products of $1/d$ are probabilities. On $v_i^-$ replace the first term by $2^{1-B_i/\max(u_i^+,v_i^-)}$ and the exponent by $B_i$. The future context fixes the family if the path has no exception. Strictness survives at slightly smaller exponents. Iterating and summing over the finitely many terminal contexts gives the upper bounds by bounded distortion.

On the opposite face take just the relevant family. For $t=A_i,x=u_i^+$ or $t=B_i,x=v_i^+$ the derivative product to power $t$ dominates the backward path probability by at least $(1-\epsilon)^{31t}2^{1-t/x}>1$ per block for small $\epsilon$. Use a stationary law on the finite backward **bit** graph, independent of the deterministic gain phase. Summing over the possible terminal contexts costs a fixed constant. Uniform bounded distortion and the gap between the two bit strips imply a ball of diameter $r$ meets boundedly many first cylinders shorter than $r$ since their lengths are uniformly comparable to $r$. The probability estimate thus proves the strict lower bound, increasing the exponent slightly.

Choose $\epsilon$ first, then $\alpha$, then the approximation accuracy. The block inequalities have strict margins. Uniform inverse branch convergence moves all coded points uniformly little by contraction. Derivative ratios there tend uniformly to one. In particular the inequalities survive approximation. The dimension in the resulting continuous family varies continuously since ratios of corresponding cylinder lengths are bounded up to constant factors by $e^{\pm n\delta}$ with $\delta\to0$ for close parameters. Together with uniform exponential shrinking and the first differing bit gap this gives Hölder comparisons in both directions with exponents tending to one. Apply Brouwer's theorem to parameter minus dimension error, clipped to the rectangle product. The face signs exclude any boundary fixed point, so all errors vanish together.

For the six gain words just tested there are seven distinct gains, 60 distinct shifted streams and 60 distinguishable contexts already at length five. At four, five prefixes still have ambiguous predecessors. Coupling to the 42-bit tables gives 572,400 A vertices and 3,240 B vertices when using length five on gains. In particular one may ask for $(1/3,3/4)$ and $(1/2,4/5)$ on the two placements for **every** coupling simultaneously. The archive checks rational face margins with $\epsilon=1/4096,\ \alpha=2^{-128}$ and spare approximation room. This is an existence result. It gives no such dimensions for the initial explicit formula and no global Julia dimensions.

## A changed complex neighborhood at fixed real accuracy

Here is a separate explicit comparison. Keep the same seven gains and $H_{a,0}$, $s=8$. Keep its cubic at $h$. At $z_*=h+i$ prescribe respectively value and derivative
$$
      (z_*,0),\qquad (z_*,2),\qquad (32,0).
$$
For each choice add $L P$ with
$$L=u^4 e^{-4096(1+u^2)}\sin^8(\pi z),$$
and $P$ a real cubic in $u$. If the value and derivative required of $P$ at $i$ after dividing the discrepancy by $L$ are $A+iB,C+iD$, take
$$
 p_2=D/2,\quad p_0=A+p_2,\quad p_3=(B-C)/2,\quad p_1=B+p_3.
$$
This works also at the conjugate by reality. It preserves all stated jets.

Here are conservative bounds with rational safety margins. The absolute coefficient sum of the bracket of $H$ is below 80. At $z_*$ both trigonometric magnitudes are below 24, $e^8<3000$, giving $|H|<10^{17}, |H'|<10^{20}$. Since $|L|\ge1,\ |L'/L|\le 4+8192+32$, the cubic coefficients have magnitude below $10^{27}$. On the whole real axis each $|u|^j e^{-4096 u^2}\le1$ for $0\le j\le8$. The value and first derivative changes are each below
$$4(8192+50)10^{27}2^{-4096}<10^{-1100}.$$
On the two strips $H-F$ itself is below $10^{-3}$ in both norms by $|u|\in[3.75,5.25]$. Direct endpoint substitution into $F$ gives covering margins above $0.1$ and on each strip $|F'|>4$ with the required sign. Inverse contractions are below $1/3$. Thus the same addresses are available and corresponding coded points between any two versions are within $10^{-1100}$ by geometric summation. These are separate interpolation functions, without requiring identical values on a real open set.

On the disk of radius $1/8192$ around $z_*$ one has $|u|<2$, both trigonometric magnitudes below 55 and $4096|1+u^2|<2$. The new function has modulus below $10^{52}$. By Cauchy's estimate at radius $r\le10^{-65}$ the remainder beyond the linear term is below $10^{61}r^2$ for $r>0$. Hence the first version traps and contracts toward the marked point, the second has a repelling periodic point, and the third sends the **whole** small disk past modulus 16 in one local step. The latter is a cutoff observation only. The first two give opposite Fatou and Julia membership at the centre for any joint lap. If required in the simultaneous existence proof as well, the two extra jets at $h\pm i$ can be preserved by including $(u^2+1)^2$ in its approximation divisor after choosing the base by Hermite interpolation. This last assertion fixes point jets, without carrying over the disk radius.

The [LIV boxes](../artifacts/campaign54/portraits.json) remain separate. Among 32,256 subdivided cells, 23,997 were still undecided. None is reclassified by a different function. The forward test carried motion into analytic gain schedules. The reverse test fixed those schedules and all the measured return germs through cubic order while freeing guarded dimensions and an off-axis observation. A candidate rigidity rule would need further hypotheses, such as a specified finite family of interpolating functions with a uniform complex bound.

Run `python -B -m composition.campaign55 pairedstrips` and `python -B -m unittest test_composition55_pairedstrips`.
