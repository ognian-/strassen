# A change of basis restores every physically allowed direction

[Prime and parity census](campaign56_physicalodd.md) · [Panel](fiftysix/witnessbasis.py) · [Integral bases with labelled records](../artifacts/campaign56/witnessbasis.json) · [Checks](../test_composition56_witnessbasis.py)

The [forecast](fiftysix/physical_contract.md) specified particular columns. At fourteen sites the finite counts rule out many of them even when their entire support occurs. This follow-up asks whether a loss survives a change of integral coordinates. **Every tested population spans its whole support lattice, including the two where every original column fails.**

| Mark, radii | Named columns fitting | Support rank | New primitive basis size | Individual records per side, min–max |
|---|---:|---:|---:|---:|
| Prime 6144–12287 | 1 |12|12|9–101|
| Prime 12288–24575 |19|22|22|9–41|
| Prime 24576–49151, restricted |1|20|20|9–53|
| Shortcut $s=6$, 4096–4351 |3|17|17|9–51|
| Shortcut $s=6$, 5120–5375 |0|15|15|9–50|

The prime observations shift exactly under the change of centre. Corresponding labels follow by decreasing each start by one since the first and last starts have zero prime marks. The two shortcut centres were tested independently. The restricted row uses only steps divisible by 210.

## A finite criterion

For the fourteen-site [LV lattice](campaign55_oddmotion.md#integral-coordinates-for-the-odd-part) take the matrix $M$ of rows of $C$ on one member of each distinct reflection pair of necklaces. Let $N_i$ be the smaller supply in the pair. Every active orbit has length fourteen. Thus an individual vector $u\in\mathbb Z^{22}$ is realizable by disjoint positive and negative banks exactly when
\[
                      |(Mu)_i|\le N_i.
\]
Necessity follows because the required weight at each of the two reflected orbits has opposite sign and equal magnitude. Conversely choose that many records from each orbit on the indicated side. This argument also allows rotations of the recorded words. The lattice permitted by support alone is the integral kernel of rows with $N_i=0$. It is saturated. The allowed **individual** differences form a bounded set. Their integral span can in principle have smaller rank or extra divisibility.

Compute an integral row basis $Y$ of the kernel by Smith reduction. Reduce the rows of $YM^\top$ with enlarged weights at scarce coordinates, tracking the unimodular operations. Take short signed sums in this reduced basis and check every original inequality again. This is a way to find witnesses. The certificate is independent of the choice of reduction. Every archived basis has the support rank and unit factors in the 22 coordinates, and each row is backed by actual labels. Thus the span equals the full kernel. For the first prime interval a signed sum of three reduced rows completes the search, for the restricted one a sum of two suffices. These are attained bounds.

For any selected row use the archive list at each representative $x$ through the first $|(Cu)_x|$ entries. Each entry supplies all rotations. Different rows are separate experiments. No simultaneous consumption of every listed population is assumed. The reverse test for larger intervals is now precise. Look for an integral direction lost even after changing basis, or a gap when the same physical supply has to cover all basis rows simultaneously.
