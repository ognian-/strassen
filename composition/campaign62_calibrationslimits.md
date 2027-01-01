# Two limits where an extra comparison changes the inference

[Forecast](campaign62_calibrations.md) · [Checks](../test_composition62_calibrations.py)

## A logarithmic addition is compulsory

In [the skew reader experiment](campaign61_calibrationsreader.md), with either original mask, $2h+7$ replies, one flip or invalid reply and **no transverse calls**, the least worst rounds satisfy
$$
 R(h)=\frac{2h}5+\frac{\sqrt{8h}}5+\Theta(\log h).
$$
The positive lower remainder rules out a constant allowance. The matching upper is LXI. This conclusion requires the restriction to oriented queries. The earlier adversaries could allow either child.

Fix the suffix. Apply the [second subtree adversary](campaign58_calibrations.md) at the full height $h$. After each batch keep a maximum-height embedded complete tree among the truthful replies. Losing $k$ levels on $m$ questions consumes slack $m+5-4k\ge0$. At most $S=2h+7+5R-4h$ slack is available. Nontight batches lose at most four times their slack. Each tight run starts at a distinct integer slack $j$ and loses two or three levels in its first batch. Take the clean first response of the earlier proof, keeping a second subtree at distance at most one. Give the root response, all negatives, in each later tight batch of the run. The later height loss $d$ satisfies $4d\le S-j$ by truthful continuation on the second subtree. Every tight batch loses two or three levels.

Here is another bound on $d$. Immediately **after** the run's first batch let $K$ be the cumulative loss of height. Let $p$ be the longest positive literal prefix so far, possibly empty. Then $|p|\le K$ since the retained tree has $2^{h-K}$ leaves in that cylinder. The word $p$ followed by zeros realizes the entire transcript through the run. Indeed the only proper nonconstant membership questions are cylinders ending in 1. Earlier positives agree with $p$, earlier negatives cannot contain it, and later cuts are proper within the retained tree. Fixed suffix answers have no effect.

On a truthful completion on that word, every position after $p$ requires **two** questions testing its exact first 1 after $p$. Otherwise changing just that position to 1 changes at most one answer on this entire path. One flip on the changed word can then imitate it. Thus at most $2|p|+7$ calls throughout are available for anything else. In each later tight batch of the run, restrict to the right child of the current embedded tree. The first 1 past $p$ is constant there since the path to this child already includes a 1. To lose $k$ levels overall requires losing at least $k-1$ on that child. At least $2^{k-1}-1$ other calls are needed by the cut lemma. For $k=2,3$ these pay for at least half the loss. Consequently
$$
 d\le 4K+14 .
$$

Before a run starting at slack $j$ the total height loss is at most $100\cdot 6^j$. Indeed the first batch adds at most three, the others at most $4K+14$. Moving to the next start of slack $j+r$ allows at most $4r$ additional loss, with $r\ge1$. This proves the bound by induction, including a possible initial nontight stretch. For $0\le j\le \frac12\log_6 S$, the run therefore contributes only $O(\sqrt S)$ height instead of its allowance $3+(S-j)/4$. Missing runs save the entire allowance. Subtract at least $S/8$ for each such index for sufficiently large $S$ from
$$
 h\le4S+\sum_{j=0}^S(3+(S-j)/4).
$$
It follows that $S^2\ge 8h+\Omega(S\log S)$ and hence $S-\sqrt{8h}=\Omega(\log h)$. The timing of payment is essential. The second subtree prices unconfirmed work from **above** by future resources. The zero completion bounds it from the other end by how much distinct history has already been bought.

## The quadratic residual on the initial branch

Keep [LXI's independent formal chart](campaign61_calibrationschart.md), its scaling and identities for $J,Q,R$, with $J'_5=0$. Consider the surviving irrational alternative at $h=3,4$, $v=n$,
$$
 R'_{10}=u^8(n^2+8\kappa de),\qquad A=\kappa/n,\qquad
 L_h(a,0)=\lambda n^h.
$$
Write $C_j=[e^j]R_{10}(a,e,0)$ and $Z=n_0Y+2d_0Y^2-\kappa e_0$. Here and below arguments other than $a,e,y$ in the homogeneous parts are suppressed. The first residual obeys
$$
 C_j=0\quad(2\le j<h),\qquad
 R_9(a,0,0)+2au^6n^2+\frac{\lambda n^h}{a} C_h
                         =8\gamma d u^8
$$
for a constant $\gamma$. In particular the growing residual is impossible. The third pole survives this necessary comparison through bounded order. This narrows the possible lower readings and does not construct an implementation.

Use the actual scaled variables in the homogeneous parts before taking limits and $x=e_0/t$. The eleventh equation divided by $t^{10}$ gives on I
$$
 8d u^8 Z/t=
 \sum_{j\ge2} C_j x^j+
 t^{-1}\left(R_9(a,0,0)+2au^6 n^2+o(1)\right).
$$
Indeed $n_0/t=n$ and the square expands exactly in $nY+2dY^2$. The terms from $y=Y/t$ are $o(t^{-1})$. The cross term of $-a_0u_0^2$ with $u_0^4$ contributes the displayed correction. If $j<h$ is the first nonzero term, $Z=O(t^{1-j/h})$ here. On II $Z=O(1)$ by the same expansion with $a_0,Y$ bounded and the known $R'_{10}$. On large branches $Z=O(t^3)$ and $a_0^2-1=O(t^{-2})$.

Apply the all-branch integrality test of LXI to $(a_0^2-1)^h Z^h$ at growth degree $3h-j$. At an attaining I limit $tx^h\to\lambda n^h/a$, so
$$
 a^{2h}(\lambda n^h/a)^j\big(C_j/(8d u^8)\big)^h
$$
is integral in the direction ring. Its coprime denominator forces $d u^8\mid C_j$, impossible by degree $10-j\le8$. Now $Z$ is bounded on I. Apply the test to $(a_0^2-1)Z$ at degree two. On the attaining branch it gives divisibility by $du^8$ in the claimed identity. The factor $a$ in $C_h$ follows from the specified prime restriction. Equal degrees force the constant quotient. If a fast branch also occurs for $h=3$, its limit additionally forces $R_9(a,0,0)+2au^6n^2=8\gamma' du^8$, hence $C_h=0$ by the same coprimality.

**Controls.** The identities allow $R_{10}(a,e,0)=u^8(n^2+8\kappa de)$ and $R_9(a,0,0)=-2au^6n^2$, together with the old local examples for $J,Q$. These choices concern the selected coefficients only. For a vanishing initial slope take $Z$ without the $-\kappa e_0$ term. Its II growth can now be linear, still covered by the same power test. A nonzero quadratic $C_2$ at an attaining balance would require $d^h u^{8h}\mid C_2^h L_h(a,0)^2$. For instance $C_2=du^7$ and $L_h=u^h$ pass this divisibility. With a double zero of the fifth slice one has $x=O(t^{-1/2})$, so the quadratic is bounded already and no growing residual argument applies. The [27 local substitutions](campaign61_calibrationschart.md#reverse-tests-and-limits) still reverse under the invisible $a^3$ correction for both priorities. Our restriction involves the ninth reading coefficient explicitly, so it cannot be tested by those two leader lists alone. Next compare a bounded residual with its first fractional correction on all attaining branches.

## Ten writes still need four reads

[Signed frames and the 703 lists](campaign61_calibrationsorbit.md) · [Unrestricted centre replay](sixtytwo/calibrationsorbit.py) · [All twelve projections](../artifacts/campaign62/calibrationsorbit.json)

Keep the first concealed alphabet, twenty positions, one common linear sender and a known single erasure. After reduction modulo three **a column weight of ten still cannot provide three reads**. The four-read upper with two writes is unchanged. Here are the changes to the earlier proof, which used nine at several distinct points.

1. For a long six-check $Q$ choose a foreign letter active on it as in [LXI](campaign61_calibrationsorbit.md#from-20-arbitrary-positions-to-components). Its owning check $P$ must touch $Q$ if $Q$ has a second neighbor, by the following stronger argument. Every neighbor $R\ne P$ must itself be long and fully active. Then $Q,R$ must share two positions and their union uses all ten writes. No third check can touch this union at more than one position. Indeed such an attachment would consume a second cycle in the incidence graph, whereas the two common positions already give one. But $P$ must meet the active coordinates and its weighted sum on the column is zero, excluding a singleton. Thus the sole neighbor is $P$. The only connected shapes remain a star with short center or two longs sharing two positions. Leaves on a star cannot meet. A letter active on two leaves would therefore need twelve writes. Each attachment still uses at least two of the four central letters, so the two-leaf bound holds.
2. In a one-letter substitution, triples force any contribution on a retained component to activate the entire component, by [the old confinement argument](campaign61_calibrationsorbit.md#a-five-position-contribution-really-can-fit). A whole ten-set uses the entire allowance. It would have to serve its eight old letters plus the new one on ten positions, contrary to [the one-loss bound](campaign57_readbanks.md) on nine simultaneous letters. The isolated five-set obstruction by a pair needing one extra cancelling position is unchanged.
3. The [long-letter rigidity](campaign60_calibrationsreserve.md#why-the-long-group-is-always-rigid), signed exchanges, two connected ten-set exclusion and joins of isolated groups depend only on confinement and the component shapes. For the two-letter substitution returning to the receiver $7,\ldots,22$, two distinct attachments would again cost at least twelve. This preserves the final contradiction for the all-isolated case including the alternative group assignment. Thus only the one-star plus two isolated case requires a new computation.
4. The same 42 mixed assignments give the same twelve short label sets. As before the 120 maximal demands suffice for all 703 lists by restriction. Repeat the moving-frame test, now allowing **all** five central coordinates nonzero even when the private value is nonzero. There are 3,888 trajectories in the same conventions as LXI, of which 1,168 meet the previous weight bound. Enumerate the weight-three-or-less words in six compressed coordinates and require a word avoiding each of the first five coordinates on each requested letter and annihilating the other requested columns. Again zero trajectories pass for every one of the twelve sets, even before imposing the long-letter demands.

These are two different mechanisms. A constant on a whole ten-set becomes affordable, yet saturating it exhausts the remaining positions for its new letter. Full activation of a center is affordable and materially changes the list of legal frames, yet the smaller receiver lists still eliminate it. The next write allows adjacent active sixes sharing **one** position. Check a three-cycle of long supports with a signed product around the cycle before extrapolating the shape argument.
