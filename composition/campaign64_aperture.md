# A choice of angle from two anonymous readings

[Forecast](campaign64_aperture_forecast.md) · [Measured client](campaign63_aperture.md) · [Preinstalled null-line probes](campaign63_pivotpre.md) · [Exact experiment](sixtyfour/aperture.py) · [Windows and traces](../artifacts/campaign64/aperture.json)

## Three stations, the same two shells, one zero

There is a physical failure of the pair test on **the original 13 and 37 marginals**. At a per-sample error of $13^\circ$, any two of three stations can share a relative zero for the two hypotheses. The three cannot. All couplings may change when the station group changes.

Keep the [square and hexagonal rays](campaign62_angular.md), with square weights $1/4$ on the first hypothesis and $5/8$ on the second. Both the station and norm of a draw are disclosed. The common rotation is an unknown relative angle between instruments, fixed across stations and norms. Give the first source zero additional rotations. At the second source apply the three calibrated returns below. This tests two physical instruments, with the station offsets fixed as part of the hypotheses. A paid joint probe of those calibrations themselves would give additional information.

| Stations | First common angle law in degrees | Exact cosine numerator, rational part and coefficient of $\sqrt3$ |
|---|---:|---:|
| Any single | 11.45566846 | 200096000, 480230400 |
| 0 and either other | 12.62634087 | 492128000, 259584000 |
| 1 and 2 | 12.64249802 | 940451200, 0 |
| All three | 13.17314287 | 1188570240, −168080640 |

Each cosine is of **four times** the error angle. Divide by $(5\cdot16\cdot13\cdot37)^2$. Making the three calibrations identical recovers the first row. No third norm is invoked.

In the imaginary quaternion plane $\langle j,k\rangle$ use the three rotations lifted by
$$
      1,\qquad (1-2i)/\sqrt5,\qquad (1+2i)/\sqrt5 .
$$
Read them as in LXIII by multiplying first with the law in question on the right by $\ell$ and then in the reference law by $-\ell$. They are the identity and the two rotations with cosine $-3/5$ and sines $\mp4/5$. On unoriented rays their marks can be taken to be $(5,0),(3,4),(3,-4)$ at common scale five.

These are free **external choices of multiplication** on the same measured system, then fixed calibrations. In [the native model](campaign61_aperture_transport.md) take half-open width $1/12$ on a circle with motion by $1/3$ and aperture origins $0,1/12,2/12$. The common surviving sector is the three cells $3,7,11$ of twelve. Its trace is $1/4$. The whole commutant readings are $7,77/12,25/4,\ldots$ on all origins. All laws preserve $F(a,b)=(a,-b)$, the unital quaternion sector and the boundary $2I-U-U^T$, where $U$ is the shift times $F$. Thus the whole heat and the transverse construction, hence both measured dimensions of [the preceding comparison](campaign63_aperture.md), can remain identical. The projected angular probe uses the mixed product. It is absent from those free boundary data. Equivalently place the angular marks on a spiral, moving the sampling cut by these three displacements. The ray test is unchanged as long as every orbit crossing is recorded with its displacement, the radius supplies the disclosed norm and no angle is censored at the seam. Observing only crossings in a finite subarc is a different law.

For each norm sort the half-turn difference labels by determinant. At each starting label find the earliest feasible last label, keeping all ties. At any proposed window test the 1,023 nonempty subsets of the ten source rays against their neighbours. Masses per square and hexagonal ray are $6,12$ in the first source and $15,6$ in the second, in units of $1/96$. The cuts are necessary and sufficient by the finite transport criterion. Starting later can only advance the first feasible end in a lifted cyclic list. Rotate these endpoint pairs by minus the station offsets. For a common start take each list's next start and its corresponding first end. The latest of these ends is the least feasible joint end. Sliding a start to the next label changes no feasible edges before that label. Thus it suffices to try the union of starts. Every comparison uses integer arithmetic in $\mathbb Z[\sqrt3]$ before any angle is rounded. The same calculation fixes a legal midpoint relative zero and the Hall conditions lift back to the actual antipodal rays.

## The same angles can conceal the common quaternion

Use the positive-sign lift first instead, and replace the negative-sign lift by $(1+i+\sqrt3 j)/\sqrt5$. Comparing against the unchanged triple gives the exact same three relative traces
$$
               -1/5,\ -1/5,\ 11/25 .
$$
But the mixed common product containing the doubling generator is quaternionic for the coaxial triple and only complex for the other. The ordered return traces are $3,-21/25$. This control is about the algebra. The changed third rotation no longer preserves the marked plane of the preceding angular experiment.

Let a probe prepare an imaginary operand $a$ and report the **unordered triple** of images $R_i a$ in common coordinates. Repetitions count. The correspondence can be forgotten independently at each visit. This can be done by moving the right input through $c_i(s)\ell$ with nonzero unknown leading term at order $d_i\le D$ and left operand $1+a$. In the second quaternion summand the first nonzero vector is a scalar times $1+R_i a$. Its real part cancels the scale and sign. This uses a transverse multiplication coefficient and the named unit. It does not assume the ability to read an inverse plane derivative for free. Up to order $D-1$ all three motions can stay invisible, by taking $d_i=D$. At order $D$ the quantities above are available. The readout may equivalently regard each occurrence as a separate port, forgetting the identities after normalization. No pairing by speed is used.

For exactly three distinct laws under the allowed common frame changes of LXIII, the sharp preinstalled prices for deciding existence of a common mixed quaternion are as follows.

| Additional information | Worst number of unordered triples |
|---|---:|
| The three pair traces, even as a multiset | 2 |
| No pair traces | 3 |

The probes may be fixed in advance. With pair traces, $2+2b+e$ probes suffice and are necessary if $b$ whole reports can be wrong and $e$ further reports can be erased. The counts concern only these input probes. They do not charge a separate ordered product when that is itself an allowed test.

### Match two responses by inner products

Suppose a compatible explanation exists. Write its rotations as $B R_v(t_i)$ with common unit axis $v$. Pick any two nonparallel inputs $a,b$. An alternative matching of their reports must preserve the dot product, so any pairing taking the $a$ answer at $i$ and the $b$ answer at $j$ has $t=t_j-t_i$ satisfying
$$
   (1-\cos t)((a\cdot v)(b\cdot v)-a\cdot b)
          +\sin t\ a\cdot(v\times b)=0 .
$$
If both coefficients vanish, one projection to $v^\perp$ vanishes. All pairings then amount to permuting the rotations, since two nonparallel images determine one rotation in $SO(3)$. Otherwise there is at most **one nonzero step** modulo a full turn. Hence a three-cycle re-pairing takes the same step from every source. The new rotations are all $B R_v(t_i) S$ for the same rotation $S$ sending $a,b$ to $a,R_v(t)b$. This preserves compatibility. A transposition requires a step of $\pi$. But in that case one pair trace is $-1$ and the [squared quaternion Gram criterion](campaign63_aperture.md#where-the-third-bit-is-needed) decides compatibility without the probes. The Gram determinant is independent of the missing sign when any of its three off-diagonal entries is zero. This proves sufficiency even with the three pair measurements unlabelled.

For necessity take the two explicit triples. At $a=(\sqrt3,1,-2)/\sqrt8$ the three images in both cases have unit norms with off-diagonal inner products $0,0,1/5$. The archive verifies the Gram entries before normalization. If the matching orthogonal map is improper, reverse the input at one instrument and take the negative of that map. The two independent permitted input and output frame choices now identify the answers on any prescribed single operand, even with labelled images. Thus the answer is not fixed by one operand and all pair traces. With any number of pairwise nonparallel preparations, every incompatible pair of explanations with those traces differs on all but at most one probe. The claimed error and erasure price follows by ordinary distance. For a lower bound take the two explanations coinciding on one prescribed probe and split the remaining disagreements between erasures and the two error budgets.

### A third operand replaces the missing trace

Without pair readings add $a+b$. An alternative transposition changes exactly two of the three sums while keeping the third. For equality as multisets, one of the two new sums must equal an original one after cancellation. That forces either the two $a$ outputs or the two $b$ outputs to coincide. Re-pairing then preserves the original rotation set. The previous argument covers all other permutations.

Conversely, take *any* two nonparallel preparations, normalizing both to unit length, with dot product $t$. Choose coordinates so that
$$
      a=(\sqrt{1-|t|},0,\sqrt{|t|}),\qquad
      b=(0,\sqrt{1-|t|},\operatorname{sgn}(t)\sqrt{|t|}).
$$
Use the identity, the half-turn $H$ and the quarter-turn $J$ about the third axis $v$. Since $a\cdot Hb=t$, a rotation $S$ takes $a,b$ to $a,Hb$. The new triple $S,HS,J$ preserves both unordered lists. Its three members are distinct by their outputs on $a$. The first two agree exactly along $S^{-1}v$, sent to $v$. The last would also agree there only if $S$ fixed $v$. This is impossible since $S$ fixes $a$ nonparallel to $v$ and changes $b$. Thus no common axis works in the new triple. Parallel preparations convey even less.

This reverses the early-probe question. The sum is a new physical operand and cannot be synthesized from two lists without already deciding the alignment. Erasing one law before all visits instead reduces the original pairwise-equal examples to indistinguishable pairs under the free frames. No number of repeated visits to those two laws repairs the loss. This differs from erasing one report after all three laws were applied. In the complex null-line problem a known first operator and an independently named second input permit a single late probe under the stated incidence conditions. Neither of those labels is supplied here.
