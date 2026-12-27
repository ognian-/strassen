# How much directional information do pair counts forget?

This supplementary calculation follows the [frozen trial](campaign54_fileplan.md). It changes no file choice or forecast. We can separate the price of an actual message from the effect of inherited headings.

## Five bytes suffice for a paid reversal

On the first nine prime-valued bytes, fix both endpoints and the multiplicity of **every ordered transition**, including loops. Optimize the [sequential motion grammar](campaign54_motionplan.md) for the square and the signed line separately. Both can choose a fixed width or a mixture and use a literal at any record. Each can carry the frame or reset every record.

| Source in decimal | Square message in hex | Body bits | Line message in hex | Body bits |
| --- | --- | ---: | --- | ---: |
| 2 5 7 2 7 | `000000054000c73b8ee0` | 27 | `00000005440095b8ea` | 23 |
| 2 7 2 5 7 | `000000054000c75bad` | 24 | `000000054400c40f2b40` | 26 |

The two trails reorder the same four arrows. Each has a strictly preferred representation. After six header bytes and final padding the prices are 10 versus 9 bytes, then 9 versus 10. On the first file the line starts with `10010`, taking the predicted 3 with correction −1. The square starts with `110001` for the exact 2. That one-bit saving sets up another three bits on the second byte. On the second file both start with `110001`. The square spends six bits naming 7 while the line takes a nine-bit literal, keeping its old state. Subsequent choices reduce the difference to two bits. Both files would be cheaper as five plain bytes.

**This is shortest on the specified alphabet.** There is only one possible trail in each class through length three. At length four there are 72 nonsingleton classes, 144 files, no strict reversal. At length five there are 2,556 nonsingleton classes, 5,184 files, and exactly five classes with a reversal. The [search](fiftyfour/filewitness.py) calls the whole-file solver and decodes each winner. [All five classes](../artifacts/campaign54/filewitness.json) include every competing width and reset price.

The [independent test](../test_composition54_files.py) uses the older one-byte transition rule. To see why this suffices for file lengths through five, naming every byte exactly costs at most six bits apiece. A two-byte block has value at least 514 and any named residual has magnitude at least 491, so its gamma word costs at least 19 bits. Four-byte named blocks cost even more than the entire 30-bit bound. Fixed wider modes lose even with literal tails. In a mixture a wider literal can be replaced by individual literals without changing state when moving the entire path to width one. A two-byte named block costs at least 23 bits with width and name. Each remaining byte costs at least three, giving $23+3(n-2)>6n$ for $n\le5$. A mixture without any wider named block can thus be matched or improved at width one. Unpadded dominance still permits a tie after rounding.

## Extremal inherited hits at fixed measured transitions

For a byte string delete consecutive repeats, retaining one copy of each run. Give each consecutive triple $a,b,c$ of runs the score
\[
w(a,b,c)=[G(a,b)=c]-[L(a,b)=c]
\]
when all three bytes are named, and zero otherwise. Here $G,L$ are the predictions after moving from $a$ to $b$ with the [pilot updates](liv_pilot/frames.py). Both recover a heading from this change and hold it on a repeat. The sum $D$ ignores the first change and skips triples touching an unnamed byte. There is no access to the hidden walk. This statistic isolates directional information. It has no price for corrections, literals or a private choice of labels.

For each of the six [motion sources](fiftyfour/compression_plan.md) take **all** strings with that source's first and last bytes and directed pair counts. Positive scores favour the square. The Euler column uses the one registered deterministic rearrangement. The last columns refer to the uniform law on this entire finite set, independent of how the registered rearrangement was sampled.

| Split and family | Minimum | Original | Maximum | Euler | Uniform mean | Standard deviation |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 · square | −1,562 | 2,306 | 2,469 | 94 | 84.09 | 37.71 |
| 2 · line | −2,158 | −2,012 | 1,372 | −371 | −396.97 | 39.69 |
| 2 · persistent | −1,680 | 2,578 | 2,642 | 125 | 81.47 | 39.27 |
| 3 · square | −1,251 | 2,290 | 2,439 | 152 | 150.59 | 35.79 |
| 3 · line | −2,172 | −2,024 | 1,421 | −390 | −384.10 | 40.00 |
| 3 · persistent | −494 | 2,631 | 2,686 | 603 | 583.07 | 30.49 |

Every fibre realizes both signs. The strongest apparent square advantage among the shuffled controls, 603, is under one standard deviation from its own conditional mean. On all six originals the fraction of the fibre at least as far from its mean as the original is less than 0.000604, by the second moment alone. These are exact conditional bounds on finite populations. The diagnostic was chosen after registration and the sources themselves plant directional signals.

### Extremal certificate and the missing connectivity constraint

Write $m_{ab}$ for nonloop multiplicities, augmenting them by one arrow from a sentinel to the start and one from the end back to the sentinel. At each real $b$ solve a transportation problem with incoming row sums $m_{ab}$, outgoing column sums $m_{bc}$ and cost $w(a,b,c)$, or its negative. Sentinel turns have zero cost. Any trail gives integral transports. A pair of potentials $p_L(a),p_R(c)$ with $p_R(c)-p_L(a)\le w(a,b,c)$ certifies a lower bound by summing against the margins. The [solver](fiftyfour/_fileturns.py) checks this inequality and exact equality of primal and dual sums for both signs at each vertex.

For an integral transport make a directed graph on **arrow types**. Each unit assigned to $(a,b,c)$ gives a transition $(a,b)\to(b,c)$. The degrees force one open trail from the starting sentinel arrow to the ending one, possibly with separate circuits. Weak connectivity of the support is exactly the missing condition for one trail. At a shared centre exchange two successors in different components if their price sum stays fixed. This splices two walks while retaining all margins. Every extremal transport here joined at zero extra cost in at most thirteen exchanges. Restore all loops at the first visit to each corresponding byte. The solver checks the recovered string, pair counts, endpoints and score. The [receipts](../artifacts/campaign54/fileturns.json) include digests for every witness.

The local relaxation can fail. The unique string with the arrows and endpoints of $(2,3,2)$ scores one. At byte 2 the transport can join the two sentinel arrows directly and route $3,2,3$ on a separate circuit, giving total score zero. This also explains why a successful splice is a substantive certificate.

There is a general finite error bound for this relaxation. With $c$ weak components, even if a zero-cost exchange is unavailable, $c-1$ exchanges suffice at a penalty of at most $4(c-1)$ in either direction. Indeed a centre shared by different components must exist as long as two remain, since the original byte graph admits one trail. Take the open trail or an Euler circuit in each of two such components. Cutting at a common centre and cross-pairing the successors yields one walk. Only two scores in $[-1,1]$ change. Every component away from the sentinel uses at least two distinct nonloop arrow types. Thus if $q$ nonloop types occur then the penalty is at most $2q$, irrespective of multiplicities. On a fixed alphabet the possible discrepancy per byte vanishes for long streams.

### Uniform moments from marked turns

For the unaugmented run graph let $e$ be the end, $r_b$ the number of visits to $b$, $s_b=r_b-1$ and $\ell_b$ its deleted loop count. On the nonroot vertices take the outgoing Laplacian $L$ with diagonal $r_a$ and off-diagonal $-m_{ab}$, and write $\tau=\det L$. Here $m$ excludes loops and sentinel arrows. The exact number of original strings is
\[
N=\frac{\tau\prod_b s_b!}{\prod_{a\ne b} m_{ab}!}
   \prod_b {s_b+\ell_b\choose \ell_b}.
\]
To see this, distinguish all arrows. The last exits at nonroot vertices have to form a directed tree towards $e$. In the row expansion of $\det L$ choose one outgoing arrow per nonroot vertex. A cycle makes these difference rows dependent. A rooted tree gives determinant one by ordering vertices towards the root. Thus $\tau$ counts these choices. Retain the last exits and order the remaining outgoing arrows freely. Following those lists can only stop at $e$ by the degree differences. Any unused outgoing arrows would form a balanced remainder, forcing the unused last exits to lead all the way to $e$, where no unused arrow remains. This proves the labelled count. Divide out permutations of parallel arrows and distribute the deleted loops among visits. Every run trail has the same number of expansions.

For a marked turn $t=(a,b,c)$ of nonzero weight, choose its two labelled arrows and merge them into one distinguished $a\to c$ arrow. This contraction is reversible. It removes one visit at $b$ and updates $L$ by $u_tv_t^\top$, where $u_t=e_a-e_b$, $v_t=e_b-e_c$ and the root coordinate is zero. Set $h(t,u)=v_t^\top L^{-1}u_u$. The determinant ratios for one and two updates are
\[
J(t)=1+h(t,t),\qquad J(t,u)=J(t)J(u)-h(t,u)h(u,t).
\]
These follow by eliminating either block in a matrix with diagonal blocks $L,I$ and off-diagonals $U,-V^\top$, where columns of $U,V$ give the indicated updates. A disconnected contraction contributes zero. The [implementation](fiftyfour/fileturns.py) uses the integer adjugate and exact fractions. It checks $s_b\ge3$ for all centres of scored turns, so no contracted centre disappears.

* A single turn has expected count $m_{ab}m_{bc}J(t)/s_b$. Weight by $w(t)$ for the mean and $w(t)^2$ for the diagonal of the second moment.
* For ordered turns $t=(a,b,c),u=(i,j,k)$ on four distinct labelled arrows, count choices without replacement, even when arrow types coincide. Multiply by $J(t,u)/(s_b(s_j-[j=b]))$ and both scores.
* For adjacent turns $(a,b,c),(b,c,k)$ choose three distinct labelled arrows. The second contraction acts on $(a,c,k)$ following the first shortcut. Use $J(t,(a,c,k))/(s_b s_c)$ and both scores, and double for the reverse order of marking.

These three cases exhaust the square of the score. Subtract the squared mean and divide by the squared observed deviation for the two-sided bound. The independent enumeration checks 162, 1,440 and 288 complete strings on three smaller graphs, covering open trails, closed trails, loops and coincident arrow types.

## Return to other lines

Two marks suffice here to expose what a one-step marginal omits. A second-order correction for overlapping marked paths is essential even on a graph with one vertex per observed byte. In the reverse direction, transport and connectivity give separate certificates for cost and realizability. Next test this pair of certificates on ordered exchange histories with shared endpoint counts. Use the exchange line's shortest continuation search to ask how many extra marked turns would force the same optimal frame. For these six sources the calculations leave open the full distribution of scores and extremal **optimized file prices** over each fibre.
