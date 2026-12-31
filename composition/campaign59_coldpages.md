# LIX · A directory that wins between consecutive fee trials

[First forecast](fiftynine/packetfront.md) · [Continuous trial](fiftynine/pageprice.md) · [Previous pricing](campaign58_preview.md#pages-pascal-and-the-polling-clock) · [Physical offers](fiftynine/coldpages.py) · [Advice](fiftynine/pageprice.py) · [All menus](../artifacts/campaign59/pageprice.json) · [Construction and polls](../artifacts/campaign59/coldpages.json)

## Install after one message

A sender knows the fee $p$ for each hit in the supplemental directory. Before the run it sends one of $k$ names. The receiver chooses the installation at the declared capacity. Minimize worst extra visits, including the fee and rebuilding the directory through the already installed pages, over the optimum knowing $p$ exactly. The same choice handles the whole run. First take the LVIII grid $0,1,\ldots,9$, then every real $p$ in that interval.

| Bank and disclosure | 1 name | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1,424 bits, grid | 96 | 12 | 0 | | | | | |
| 1,424 bits, real | 96 | 12 | 0 | | | | | |
| 1,488 bits, grid | 253 | 31 | 11 | 5 | 0 | | | |
| 1,488 bits, real | 253 | $107/3$ | $1162/69$ | $17/2$ | $128/55$ | 0 | | |
| Fee announced before capacity, real | 253 | 45 | 23 | 13 | $316/37$ | $128/55$ | $24/37$ | 0 |

In the last row each name permits a different installation at each capacity. The sender has to choose the name without knowing which will be used. The counts for exact advice go from three or six to **eight**, the number of cells in the common refinement. Just as in the [byte stream](campaign59_phaseletter.md), the number of bits for each experiment separately leaves the price of transferring a directory unknown.

At the larger capacity the missed layout has only **two literal records**, at keys $(8,5,149)$ and $(8,5,176)$. They occupy twelve bytes. Its complete bill is $234543+84p$. It wins strictly among the bill lines for
\[
 11/3<p<119/31.
\]
At the left endpoint it ties two other bills, with slopes 90 and 108. At the right endpoint it ties only the bill with slope 53. Neither 3 nor 4 sees this gain. Even with the grid and the real price asking for the same **three bits** of exact advice at this capacity, the grid understates the loss of using just two bits.

If the installation itself must be chosen without knowing capacity, the larger case incurs at least 672 extra visits at zero fee. Install the six-byte literal at $(8,5,176)$. Its line $235075+42p$ has excess 672 at zero, 473 at nine and at most 672 between them by convexity. The smaller bank is no harder relative to its own optimum. Thus no amount of fee information can improve the minimax bill under this stronger restriction.

## Why these are exact

Keep the nine old pages and the 1,368 bits including reserves, all 17,986 queries and the same supplement alphabet. For a queried key let $n$ be the cost through these pages, $q$ its multiplicity and $c$ the new cost if we install an optional record. The no-directory price is 235,607. Each record saves
\[
 q(n-c)-n-qp .
\]
The term $-n$ charges construction once. As in [LVII](fiftyseven/movement_calendar.py), consider every literal and both paid lengths of prefix when available. Skip nonpositive zero-fee savings. Taking at most one record per key, store the maximum zero-fee saving by exact bytes and total hits. Updating by decreasing capacity leaves old rows intact during a key. Dropping offers with greater or equal charge and no higher saving leaves seven and 25 bill lines. On the integer grid the implementation reconstructs the chosen installations and verifies the totals against actual traces. Retaining equal optimal **bills** suffices. Counting every tied implementation is a different question.

At tolerance $r$ the acceptable fee set for any layout is an interval. Indeed subtracting the minimum bill from an affine bill gives a convex function. An early name may specify one layout per possible capacity. Its acceptable interval is the intersection. Starting at the first uncovered fee, extend as far as possible in each bank independently, then take the shorter extension. Any cover has to reach this fee and can exchange its relevant member for the greedy choice without losing any future coverage. This works also at the shared boundary of two closed intervals since a finite cover of the rest must cover the boundary from the right. On the grid, one can equivalently minimize over consecutive partitions, checking just their endpoints.

For the real trial one can certify the optimum with rational arithmetic. Fix a sequence of plans, with consecutive intervals covering $[0,9]$. Each boundary has to satisfy
\[
 a+b x\le r
\]
for the difference of each incident plan from each rival, in each relevant bank. A whole block of constraints at one boundary gives lower and upper bounds on $x$, respectively decreasing and increasing in $r$. Feasibility in nondecreasing boundary order amounts to checking every lower bound against all current and later upper bounds, including the end constraints. Zero slopes impose integer thresholds. Nonzero slopes at contact give denominators at most twice the largest hit count, $D$. This remains true on minimizing over all finite sequences. Two different such rational values differ by at least $1/D^2$. The verifier narrows the price, recovers a candidate rational and checks actual coverage there and failure at $1/(D^2+1)$ below every positive candidate. All decisions use fractions.

## Reverse test on a paid latch

Return to the [three orders](campaign56_repeatflag.md) with one transient acquisition error. Keep the two lexicographic runs and the shuffle separate until the point of installation. Put independent unit-interval fees $x$ on a comparison and $y$ on an explicit use of the repeat symbol. Initialization and changes still send literals. At all four corners of the square the four-test latched device beats the other four latched devices for each order. Affinity proves the same throughout. Against omitting the latch, the three advantages of installing it are exactly
\[
 \left(\tfrac{14469}{16},\tfrac{1443}{8},\tfrac{6681}{16}\right)
 -991x\mathbf1-y(968,266,496).
\]
With the lost initial hint they become
\[
 \left(\tfrac{7227}8,\tfrac{5775}{32},\tfrac{13365}{32}\right)
 -990x\mathbf1-y(967,266,496).
\]

For advantages $a_i$, the price of being unable to condition a device on the order, summed over these three runs, is
\[
 \sum (a_i)_+ - (\sum a_i)_+ .
\]
A bit **per run** from a sender knowing the order suffices to attain the conditional price. On the two half-squares cut by $\sum a_i=0$ the expression is convex. Checking corners and axis contacts proves sharp maxima $6457/16$ at $(2003/3964,0)$ and $3223/8$ at $(91/180,0)$ respectively. At $(0,1/2)$ the price of forgetting the order vanishes in both trials. At $(1/2,0)$ it is $6289/16$ or $3135/8$. The simultaneous device price thus separates two charges that merely observing the total number of acquisitions would conflate. An unannounced empty response is never counted as a repeat symbol.
