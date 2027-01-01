# LXI · Which triality histories can share a tetrahedral clock?

[Study](campaign61_waves.md) · [Prediction log](sixtyone/waves.md#before-absolute-trit-supplements) · [Acquisition and conflict calculations](sixtyone/waves_clock.py) · [Exact masks and counts](../artifacts/campaign61/waves_clock.json) · [Twelve-step common-height observer](campaign60_marked.md)

**Two adjacent reports no longer suffice. Two deliberately separated reports still do.** A query on the [two moving-centre paths](campaign61_waves_motion.md) may require distinguishing the orders $001002$ and $000000$, despite equal zero changes at all six starts between the original and tilted products. The cubic on either of the historical walks already distinguishes these at resonance. Other marked histories remain tied even through the full list if the height is restarted separately for each report.

## The physical inputs

Use the full sum-zero label set $h\in\mathbb F_3^6$, represented by $0,1,2$. Every member occurs in the integral [triality calculation](campaign60_frames.md). Instead of a publicly prescribed length-three schedule, use the six residues twice on one of the original walks $W=\text{EENDENENDDND}$ and $V=\text{EENDNDENDDEN}$. There are 486 hypotheses. The walk is unknown and the address zero is marked. Asking for position $d$ cyclically rotates the *tagged* walk by $d$. It does not choose a new origin for its residues. The three historical schedules with $021$ repeated twice and cyclically shifted are included. The old all-rotation control recovers all 46 cross-walk cubic ties.

Keep [the LX cubic and precision](campaign60_marked.md#the-measured-walk). For displacements $(x,y)= (1,0),(0,1),(-1,-1)$ use $p=(-1)^h x$ and $p'=-(-1)^h h y$ at resonance. Write $s,t$ for their respective prefix sums. The nominal response and slope have the form
\[
 R_0=CU-KV,\qquad R'_0=(\log 2)(CA+KB),
\]
\[
 U=\sum2^{2s-p},\quad V=\sum2^{2s},\quad
 A=\sum 2^{2s-p}(2t-p'),\quad B=-\sum 2^{2s}2t.
\]
Here $K=8+4\pi^2$ and $C=K(1+\pi/2)-\pi^3/12$. The code accumulates integers scaled by $2^{28}$. This deliberate use of the trits for both devices does not identify a Julia observer with a cubic. It permits a precise comparison of what one set of readings will predict about the other.

## Exact price at the first-order scale

Let $M\le H\le2M$ be the positive integer height and $\lambda_M=(2M)^{-3}$. Require separation by at least $c\lambda_M$ for some $c>0$ uniformly at sufficiently large $M$. A common height can differ between rival hypotheses, but it stays unchanged between purchases on one hypothesis. The [two height tails](campaign59_detune.md) show that the possible first-order detunings, in these units, fill a dense mesh of the signed intervals whose positive parts are
\[
 [d_0,8d_0],\ [d_1,8d_1],\qquad d_0=\pi-2\log2,\quad d_1=\pi+2\log2.
\]
These overlap. Independent restarts allow a different admissible detuning for every address. With public height the same detuning must serve both hypotheses.

The following entries are exact for the stated scale. “Best” counts fixed reports at freely chosen positions. Prefix lengths start with address zero and charge every position. Each joined task asks for **the answer for every indicated frame**, so the request may arrive after acquisition.

| Requested target | Best with common height | Number of best pairs | One pair | Prefix | Conflicting pairs after 0,1 | After all twelve with resets |
|---|---:|---:|---|---:|---:|---:|
| Joined, returns 1 and 5 | 2 | 44 | 0,3 | 4 | 28 | 126 |
| Joined, all eight and standard | 2 | 40 | 0,4 | 5 | 41 | 387 |
| Joined after correcting dwell | 2 | 40 | 0,4 | 5 | 41 | 387 |
| All six isolated answers per frame | 2 | 29 | 0,4 | 5 | 64 | 951 |
| Six differences alone | 2 | 29 | 0,4 | 5 | 58 | 800 |
| Entire tagged history | 2 | 26 | 0,5 | 6 | 71 | 951 |

At a published height a single cubic at zero suffices even for the full history. At exact resonance even all twelve leave 1,522 conflicting pairs for that task. These are counts of unordered pairs of hypotheses, with no probability interpretation.

**Checking the minima.** Since $C/K$ is transcendental, exact nominal ties are exactly the ties in both rational coefficients. For a tied pair compare the two slopes as rational linear forms in $C/K$. If both vanish the address is compatible with every ratio. If only one vanishes the pair separates there. Otherwise the ratio must have absolute value between $d_0/(8d_1)$ and $8d_1/d_0$. The checker uses the original dyadic enclosures of $\pi,\log2$ and verifies strict comparisons. Two acceptable ratios coincide precisely when their cross products agree in all three coefficients, again by transcendence. Thus the compatible fixed sets are exactly subsets of the masks formed from a single ratio group and the double zeros. With resets take their union. With a published height keep ratio one. These conditions are sufficient for failure at first order by the mesh property, and necessary by compactness, finiteness of the pairs and the uniform Taylor remainder. Downward closure of the masks for pairs with different requested answers tests every one of the 4,096 lists.

## Returning the first failures

For $000000$ and $001002$, the difference between the standard and untilted-return orientation zero indicators is zero at all six window starts. Their joined answers at powers 1 and 5 are $(0,1)$ and $(1,0)$. These are the first colliding states in lexicographic order for the differences versus the full vector of joined decisions. The first clock report on either walk separates. In reverse, $000012$ and $020010$ on $W$ remain compatible at all twelve addresses with resets, but their joined answers at those two powers are $(1,1)$ and $(1,0)$. Thus the moving observer supplies a distinction that the reset clock can genuinely lose. An independently hidden orientation cannot be read from the clock alone. Even fixing $000000$ leaves opposite joined outcomes at powers 1 and 5.

**When a report can be replaced by an absolute trit.** For a fixed schedule, each remaining conflicting pair requires reading a trit where its words differ. For a reported loss among those trits it requires at least two such locations. The archive checks all 64 choices. With a single shared pair at 0,1, recovering all isolated responses additionally takes three absolute trits, or five protecting against one erasure. For just the two actual returned orientations and their joined answers, the prices are two and five. With all twelve reset reports, five trits are still necessary for the isolated responses, four for the two joined answers, and all six to survive one erasure in either task. In contrast, with no limit on placement, moving the second shared report from 1 to 4 removes the trit bill for the isolated experiment. Recovering the **history** can fail at 0,1 even with all six trits because knowing those trits does not name the walk.

This gives a direct distinction between a calibration used to produce many outputs and a reported height used once. A next test is a common-height block with exactly one hidden restart, pricing the date at which a receiver should ask for its one extra report.
