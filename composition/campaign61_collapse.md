# LXI · Changing the support without changing the class

[Adopted scope §4 and §6](lxi_hodge/scope.md) · [Initial handoff](lxi_hodge/handoff.md) · [Discussion](lxi_hodge/discussion.md) · [Follow-up](lxi_hodge/followup.md) · [Forecasts](sixtyone/collapse.md) · [Ledger](../artifacts/campaign61/collapse.json) · [Tests](../test_composition61_collapse.py)

**The same quartic sixfold exposes an integral grid, a braid action and a Catalan relation space.** They can be recovered from different operations on one moving section. Their receivers have different prices. Marking one simultaneous Picard–Lefschetz response loses a factor 128. Measuring the ambient hyperplane cube on the open loses a factor two. A suitable set of five separate local readings on another section needs no denominator. Closing those readings into five normalized diagrams needs multiplier 12.

The [review](lxi_hodge/discussion.md) supplied the tangent locus and pencil calculation. The [scope](lxi_hodge/scope.md) proposed the first residue, lattice and nearby Euler tests. We reconstructed those arguments, including their sign and support hypotheses. The all-branch calculation, the two-loop invariant lattice, the integral comparison of normal functions, the resolution, the longer overlap construction and the historical moving integral below are further mathematical deductions. These are written proofs for review supported by finite checks. No priority claim is intended.

## A compact sample and the general law

On $X=\{\sum_{i=0}^7 x_i^{2m}=0\}\subset\mathbf P^7$ let $\phi$ raise each coordinate to the $m$th power. Use the quadric rulings $L_\pm$ with $w_{2k}+i w_{2k+1}=0$ defining the all-positive choice. Write $\gamma=\phi^*([L_+]-[L_-])$. The sign can be fixed by an oriented affine simplex. Keep $X$ fixed throughout. Vary the degree-$m$ divisor
$$
 D_{s,\epsilon}=\{(1+\epsilon)x_0^m+i\sqrt{1+6s^2}\,x_1^m+s\sum_{k=2}^7 x_k^m=0\}\cap X .
$$
For small $s>0$ the seven near singular sections occur at $1+\epsilon=\sqrt{1+js^2}$, $0\le j\le6$, for $m>1$. The first is a minimum support for $\gamma$. The others test which **different** primitive classes can be supported at the same equation degree. At $m=2$ we obtain the following.

| Missing coordinates $j$ | Nodes | Independent vanishing classes | Primitive rank supported | Fifth Betti number |
|---:|---:|---:|---:|---:|
| 0 | 128 | 127 | 1 | 1511 |
| 1 | 384 | 369 | 15 | 1269 |
| 2 | 480 | 450 | 30 | 1188 |
| 3 | 320 | 315 | 5 | 1323 |
| 4 | 120 | 120 | 0 | 1518 |
| 5 | 24 | 24 | 0 | 1614 |
| 6 | 2 | 2 | 0 | 1636 |

The smooth control has fifth Betti number 1638 and primitive support rank zero. At $s=\epsilon=0$ the pair of cones has primitive support rank **366**. None of the 128 moving nodes reaches the common fourfold. The nearby Euler calculation shows why ignoring that entire newly singular stratum still misses **364**.

The new general rule is to select $2j$ labels out of six, give them nonzero colors modulo $m$ occurring in pairs, and take a noncrossing matching within each color separately. If the pair colors are $r_1,\ldots,r_j$ in $1,\ldots,m-1$, retain just
$$
             2\sum r_i\equiv jm\pmod{2m}.
$$
The count equals the primitive supported rank. Subtract it from $\binom6j m^{7-j}(m-1)^j$ to obtain the independent vanishing rank. At $m=2$ this reduces to $\binom6{2j}C_j$. At $m=3$ the first four supported ranks are $1,0,90,0$. Hodge type tests require the integer sum above, and rational Hodge classes require all conjugate sums. For $m=8,j=3$ these successive dimensions are **575, 515 and 455**. The supported rational Hodge classes here admit algebraic cycles via two cones over a surface.

## Where the proofs and counterexamples live

1. [A local topology check and resolution](campaign61_collapse_fibres.md) gives the finite and remote discriminants, the parameter braid, nearby fibers at the vertices, on the fourfold and on its special threefold. An order-two base change of the actual smoothing and three explicit kinds of modification give five reduced components, four projective corrections, and the same Euler result. A separate set of legal pencils tests three-piece resolutions and every edge of the pentagon. Keeping just the exceptional Euler terms gives five different answers. Including the attachments gives $-2846088$ in each case for the net correction on the listed four degrees.
2. [A primitive grid and two genuine meridians](campaign61_collapse_cycles.md) proves integral saturation by transverse connecting spheres. The nodal supported lattice is $\mathbb Z m h^3+\mathbb Z\phi^*[L_+]$, of index $m$ in its saturation. For $m>1$ the ruling normal function on the full very ample system has a nonzero rational singularity there. On the smooth part of the one-parameter power-coordinate disk it is identically zero. For even $m$ its algebraic half instead gives a nonzero two-torsion section on that disk. At the quartic the 384 next spheres give two six-cubes on the 128 original labels. Their Laplacian recovers a two-letter separating continuation from the historical pure braid matrices.
3. [Colored matching theorem](campaign61_collapse_weights.md) derives the upper bound by splitting local links on a weighted blowup, taking pole derivatives and applying deletion. The independent lower bound uses the pair coordinates $(x_i^m+x_k^m,x_i x_k)$ and finite geometry on a weighted quotient. Each bound forces the other. The [rank computations](sixtyone/collapse_ranks.py) check all local character blocks through $m=5$ up to the stated permutation symmetry.
4. [The price of the missing label](campaign61_collapse_pencil.md) proves the full pencil formula, exhibits a failed projection, and realizes opposite optimal purchases with identical scalar observations. The matched plane installations on branches one and two have integral indices $2^{10},2^{26}$ in the relation lattices. On branch three the marked rows unexpectedly have only unit nonzero maximal minors. The fixed cost for two erasures is nine nodes, versus five after disclosure. The complete error and erasure curve reaches 320 at separation 128.
5. [Relative currents, moving caps and multiple overlaps](campaign61_collapse_glue.md) gives a tube of exact torsion order, an affine primitive for the ruling class, a marked flux jump of two and an extension of the historical bilinear homotopy to all finite overlap depths. On $n$ ordered charts its top Whitney test is $(-1)^{n(n-1)/2}/(n+1)$. The sign and nonclosed term are tested on actual forms in [the simplicial check](sixtyone/collapse_overlap.py).
6. [A moving Kummer cut with an exact forcing](campaign61_collapse_kummer.md) returns to the actual historical elliptic strip, carrying its marked endpoint. In the raw sign convention $L_3 I=4i(a-1)/(a+1)^2$, precisely the earlier cut finite part even though the original unsubtracted integral diverges. The earlier normalization constant is $4\pi$. The regular strip remainder has an explicit bound. On a marked upper unit arc an expected maximum of two readings excludes every integral Kummer period, including at a stated rational complex parameter. The [symbolic check](sixtyone/collapse_kummer.py) verifies the moving-domain identities independently of the earlier ambient primitive.

## What moved between the lines

The new information in the bridge is the operation that **creates** the observation. In the graded calculation, deletion of a site is forced by the missing coordinate of a pole evaluation. Equal-color blocks are forced by the integral Hodge level of that evaluation. This explains the appearance of the same signed transversals as in [LVIII](campaign58_horizons.md). In reverse, that basis predicts which paired coordinates to use in a finite quotient. The geometric lower bound actually realizes the entire kernel. A next test is to split the six equal coefficients into two unequal blocks and predict both the changed critical tracks and the new deletion kernels before using a quotient.

The two-cube incidence also distinguishes rotating a parameter from continuing a marked measurement. Two sums fit both a zero transport and the genuine return. Choosing a weight-two cube character distinguishes them and realizes the historical pure receiver. Feeding a word back to those loops reproduces the shortest separator including inverse controls. Next test the second and third chambers with one coefficient perturbed. Require actual ordered intersection readings before using the cyclic braid of critical values as a proxy for class transport.

Finally, the raw Kummer kernel converts transport into an expectation of a maximum. Retaining a pair of angular signs gives an exact period inequality where a single endpoint would have left a moving lattice ambiguous. In reverse, the closed period lattice supplies a target and a hard threshold for a Green comparison. The next control should move off the unit circle, where the calibrated phase no longer makes the kernel positive. The integral separation proof must then be replaced or rejected. A bound on the same integral is insufficient to identify an arbitrary real regulator.

## Reproduction and source control

Run the [entry point](sixtyone/collapse.py) from the repository root with Python and SymPy available.

~~~sh
python -B -m composition.sixtyone.collapse --out /tmp/collapse.json
cmp /tmp/collapse.json artifacts/campaign61/collapse.json
python -B -m unittest -v test_composition61_collapse
~~~

The supplied [historical digest table](lxi_hodge/README.md) includes Theories 147, 329 and 331. The additional historical files used for the native strip and signs have these SHA-256 digests in the same tree. The replay is independent of historical disk paths.

| Source | Digest |
|---|---|
| Theory 323 | 846108993a0cb4123653d05bab1252056d88dd5c79bf3503692e2adf42aba7de |
| Theory 325 | 4cee6c7c0fc07499e61fb1b339d062f347f15a37b784266da34ca36c672ad04c |
| Theory 326 | 854966150f4a34e1b4121a6ebc41023e8e0b5616fe9092bd4579dc46222c9008 |
| Theory 327 | 83eaa97a858b070f61f97b0c1004ed5f8e918d66b29885a49b2e2c4b85ae3c99 |
| Theory 328 | b7662cfa534b0f930ecaa90f4beea929c321a6074cff448d94b78c825eb3d34d |
| Theory 330 | af53651ffc1a619f926d37850618d01dcaf79a6b9910bba9e1b3dc2dd00c55a1 |

## Research omissions and constraints

### Policy restrictions

None for this support and membrane study.

### Interrupted investigations

No numerical or proof target here remains interrupted. An early scalar pencil check incorrectly reused the last vector for every row through delayed evaluation. Materializing each row and comparing actual opposite purchases corrected it before the archived runs.

### Mathematical obstacles

The all-branch result concerns this symmetric family. The integral classification on the first branch and the quartic producer indices do not determine general integral Hodge realization on weighted quotients. The marked braid block has no proved saturation in the entire variation. The Kummer inequality excludes integral periods at the named points. Non-torsion at one fixed algebraic point and evaluation of the full real or rational regulator remain separate questions. The singularity assertion on the full linear system uses its nontrivial vanishing-cycle hypothesis and the stated Deligne lift.

### Technical limitations

The finite calculations use exact arithmetic. Geometric intersection, mixed Hodge and descent arguments are written mathematics and rely on the cited background results. The native homotopy concerns two form inputs on arbitrarily many opens, with no arbitrary product of singular currents. Historical data were read in place. The tests do not replay entire historical campaigns.

### Scope deviations

The all-branch weighted quotient, simultaneous integral normal-function comparison, full finite deletion curve, moving Kummer forcing and period-separation estimate extend the requested controls. The pentagon uses legal successive resolutions on $X$ and a separate common marked chain. It does not assert a pentagon of simultaneous resolutions of a singular four-cone fiber. The matched cut value was proved using transported differentials, without claiming a smooth global exact correction to the historical meromorphic primitive.
