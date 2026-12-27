# LIV · Time, winding and loss on three labels

[Moving-centre protocol](fiftyfour/compression_plan.md#time-references-punctures-and-outages) · [Earlier calibration](campaign54_flows.md#what-the-original-5984-triples-reveal)

## Additional comparison registered after the five-site census

The census on the supplied 5,984 triples shows that the five earlier probes recover 5,422 classes on the fixed-compass moving chart when the reader has unpadded power. With full power they recover 5,880. For an extension, keep the same outer labels and increment rings, choose any locations avoiding all edges in the experiment, and require **every distinction** that an unbounded winding field adds to the chosen power. The field may itself leave ambiguity. Count all locations installed before any observation and independent copies of a site separately. Test one known erasure. I expect at least one of the four charts to have a strictly higher spatial installation price for unpadded power. Compare doubling a minimum installation with a fresh design under one loss.

With either power, ask separately how many readings the decoder needs if it knows the power before selecting a location, or receives the power only after reading. Keep the public outer labels and two radii available in both cases. Treat these as exact geometric calibration tests, outside the file splits. Use a linear placement on the same labels with the same public observations.

## What a time reference buys

**For every label bound**, either power and the full winding field leave at most two histories. The first-centre chart is always unique. For the other charts one chart-specific binary measurement suffices, fixed before observing the power. The need for a bit is real even on small boards. The price in spatial sites of obtaining the winding information is a separate question.

Write $d=b-a$, $e=c-b$, $S(i)=\operatorname{point}(i+1)$ on the square spiral and $r,s$ for the two ordered maximum norms of $S(d),S(e)$. The public data are $a,c,r,s$. The [placements](fiftyfour/tripleprobe.py) start at zero and pass through $u$ to $E=u+v$. Original sites translate the three spiral points by the first. The first-centre chart uses $S(d),S(d+e)$. Restart uses steps $S(d),S(e)$ with fixed compass, or turns the second by the inherited heading. Linear placement uses steps $(d,0),(e,0)$ and the same public spiral radii. Zero gaps are already resolved by the public data.

The full power gives $|u|^2+|v|^2$ and $u\cdot v+i\det(u,v)$. The two-bin unpadded power gives the first quantity and twice the real lag. Close the path by a chord for winding only. The missing imaginary lag is **twice the integral of the winding field** by signed triangle area. Thus either power with the whole field gives exactly the same partition. Every nondegenerate field recovers the marked path from the triangular support and its orientation. Each chart then recovers $b$ from $u$. It remains to handle collinear paths.

### A binary measurement for every chart

* **Original, first and linear** have a public endpoint. For $E\ne0$, full power fixes $\det(u,E)$ and $|u-E/2|^2$ by the energy. The first fixes the transverse coordinate and the second leaves at most a reflection in the perpendicular bisector. Use $2u\cdot E>|E|^2$ to select a candidate. This works even without winding given full power. If $E=0$ the public labels coincide. In the first-centre chart, collinear candidates would have to be $u=tE$ and $u'=(1-t)E$. Their common maximum norm $r$ forces $t=1/2$. Here either power with winding already suffices without the bit.
* **Fixed-compass restart** has a shell coordinate $q\in(0,8]$ for $u$, defined by $d=(2r-1)^2-1+r q$. It advances counterclockwise from the southeast corner excluded to the same corner included. For collinear steps the dot product tells whether their shell coordinates agree or differ by four modulo eight. On each half $q\le4$ or $q>4$ the sum $d+e$ is affine of positive slope $r+s$. The second half is exactly $u_x+u_y<0$ or $u_x+u_y=0$ with $u_x>0$. This bit resolves the branch.
* **Inherited restart** rotates the local east axis onto the dominant axis of $u$, with ties horizontal. Undo that rotation on both steps. Then $u$ becomes $(r,h)$ with $|h|\le r$ and $v$ becomes $S(e)=\pm(s,sh/r)$ in the collinear case. The real lag gives the sign and the energy is $(r^2+s^2)(1+h^2/r^2)$. Read $h>0$ to obtain $S(e)$, hence $e$ and $b$.

Sharp examples are the following pairs of middle labels for the same outer labels. Every pair has identical public data, full power and zero field.

| Chart | $(a,c)$ | Choices of $b$ | Pairs still tied through label 32 |
| --- | --- | --- | ---: |
| Original | $(3,18)$ | $4,5$ | 28 |
| Restart | $(1,7)$ | $2,6$ | 104 |
| Inherited | $(1,9)$ | $3,5$ | 64 |
| Linear | $(1,4)$ | $2,3$ | 896 |

With the class supplied, only a doublet needs the bit. The exact uniform totals are twice the last column. The earlier **horizontal-first sign** is different. On $(1,3,45)$ and $(1,9,45)$ with fixed-compass restart the steps are $((1,1),(-3,-3))$ and $((1,-1),(-3,3))$. Their common lags are $20,-6$ and both start rightward. The half-shell test works across this corner.

### When directions and winding agree

For original sites and either power, the ordered pair of step directions and the whole winding field induce **identical partitions** at every size. Use primitive signed rays, with zero separate. For nonparallel rays the public endpoint fixes both steps by linear independence. A zero field forces collinearity. The only possible doublet then exchanges $t$ and $1-t$ as above. If $0<t<1$, both paths have the same two forward rays. A repeated label is already public.

An overshoot doublet would put both the original start $A$ and end $C$ strictly between the two possible middle sites along the same line. All these points are in the closed square of radius $\|C\|_\infty$, since spiral radii are nondecreasing. As $C$ is on the boundary and strictly between the middle sites, both sites and $A$ must lie on the same side of that square. Neither $A$ nor $C$ can be a corner. The [spiral order](liv_pilot/shells.py) along each side between two noncorners is monotone, including the eastern side where the southeast corner comes last. Both intermediate labels must therefore lie between $A$ and $C$, a contradiction.

For first-centre and both restart charts the first ray alone and its public radius determine $u$. On the line, the ordered rays give nothing once repeats are known. Either power determines the unordered gaps from their sum and energy. The chronology bit $d>e$ handles every ambiguous case.

## Erasing each of the five installed sites

The pilot sites in order are $(6,1),(4,7),(-1,6),(-7,5),(-6,1)$ divided by 64. Entries count classes out of 5,984. “Base” includes one side observation and the public data, which alone give 2,022 classes. “Field” adds the entire winding observation. The middle columns add the five readings or the four surviving readings. No false readings occur.

| Chart | Power | Base | All five | Lose 1 | Lose 2 | Lose 3 | Lose 4 | Lose 5 | Field |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | Full | 5776 | 5848 | 5822 | 5841 | 5838 | 5842 | 5845 | 5956 |
| Original | Unpadded | 4811 | 5223 | 5119 | 5165 | 5176 | 5191 | 5197 | 5956 |
| First | Full | 5851 | 5944 | 5897 | 5939 | 5903 | 5944 | 5944 | 5984 |
| First | Unpadded | 4678 | 5617 | 5358 | 5529 | 5471 | 5614 | 5613 | 5984 |
| Restart | Full | 5560 | 5880 | 5835 | 5842 | 5852 | 5854 | 5857 | 5880 |
| Restart | Unpadded | 4220 | 5422 | 5212 | 5241 | 5276 | 5375 | 5380 | 5880 |
| Inherited | Full | 5474 | 5709 | 5709 | 5686 | 5682 | 5709 | 5709 | 5920 |
| Inherited | Unpadded | 4399 | 5357 | 5133 | 5219 | 5221 | 5302 | 5335 | 5920 |
| Linear | Either | 5088 | 5088 | 5088 | 5088 | 5088 | 5088 | 5088 | 5088 |

The directed spatial edge multiset, counting both moves including loops and excluding the closing chord, always gives 5,984 classes. The first edge starts at the origin. If both edges do, a loop there comes first, and two loops agree. Thus the ordered path is known even before considering winding. A marked first displacement also recovers the label on every chart.

In fixed-compass restart the horizontal-first sign resolves all 424 full-power doublets through label 32, including every erasure. With unpadded power it leaves 1,083 pairs before any probes and **226 pairs** even after all five. Among distinctions provided by the intact five, this sign fails to replace 174, 143, 82, 24 or 19 pairs after losing sites 1 through 5 respectively. Ordered directions replace them all. The [archive](../artifacts/campaign54/tripleprobe.json) gives the same controls for every row and loss, including conditional bit prices. Class loss and tied pairs count different things once a block has three or more members.

## The exact number of sites for all field distinctions

Install sites before receiving even the public data. Require recovery of the field given the public data and the specified power. Every site must avoid every path and closing edge in its chart. Each independent copy counts once. With one reported loss each required pair must be separated twice. These are fresh designs for the two requirements.

| Chart | Full | Full with one loss | Unpadded | Unpadded with one loss |
| --- | ---: | ---: | ---: | ---: |
| Original | 16 | 30 | 27 | 49 |
| First | 5 | 9 | 9 | 18 |
| Restart | 5 | 10 | 13 | 26 |
| Inherited | 6 | 10 | 15 | 30 |
| Linear | 0 | 0 | 0 | 0 |

All four spatial charts show the predicted strict increase. Original sites with unpadded power save five installations compared with duplicating a minimum panel. The field still leaves 28 pairs there. These quantities concern discrimination, independently of any coding cost.

### Why these finite certificates handle arbitrary locations

For a lower bound take just some pairs which agree on the public data and power and disagree on the field. Consider the segments of their nondegenerate triangles. The off-edge winding vector is constant on each open face. Every useful face is bounded because at least one winding is nonzero. Its boundary contains an open segment interval between consecutive cuts. Collect all endpoints and segment intersections, merging cut sets on collinear lines so overlap endpoints count. The [exact sampler](fiftyfour/_tripleprobe_geometry.py) takes an interior mediant $(X,Y)/D$ of each consecutive interval in homogeneous integer coordinates. It samples both sides at

$$
 \frac{(X,Y)\pm(1,K)/M}{D},\qquad
 K=1+\max |p|,\qquad M=1+\max |p+Kq|
$$

over **all** primitive supporting lines $px+qy=t$ in the chart. The perturbation is transverse to every line. For every line missing the mediant, the nonzero integer $pX+qY-tD$ keeps its sign. Hence both adjacent faces are sampled and even inactive boundaries are avoided. Extra samples in gaps between disjoint segments cause no problem.

The [witness file](fiftyfour/_tripleprobe.json) contains installed locations $[x,y,d]$ for $(x/d,y/d)$, pair identifiers $[a,b,b',c]$ and optional final integer weights. A mixed integer optimization supplied candidate designs and linear programming suggested packings. Replay uses only integers and rational ordering. Check every demanded pair on the installed sites. For a lower bound, if the weights sum to $W$ and one point hits weight at most $Q$, at least $\lceil mW/Q\rceil$ sites are necessary for multiplicity $m$. In chart order as in the table excluding the line, $W/Q$ is $702/48,9/2,5,10/2$ for full and $435/18,9,13,15$ for unpadded power. All eight two-hit values follow.

Three one-hit cases need stronger bounds. The original full, original unpadded and inherited full certificates restrict to 25, 37 and 10 required pairs. The sampler yields 74, 80 and 20 distinct nonempty sets of separated pairs there. For outstanding set $B$ choose any $i\in B$, try every cut $C$ containing $i$ and use $1+\min_C L(B\setminus C)$, with $L(\varnothing)=0$. This gives 16, 27 and 6 respectively. The [independent tests](../test_composition54_tripleprobe.py) recheck the designs with the pilot's horizontal-ray algorithm.

## Time of disclosure and the number of readings

Keep the public data known. “Before” means selecting and completing winding queries before the side arrives. “After” means selecting with the side in hand. The aim here is to preserve exactly the available winding distinctions conditional on that side. For the pilot this means whatever the surviving sites can do. For the whole field we allow a freely placed probe per query. In this last experiment the menu is local, with one location for every nonconstant partition of the current **starting** context by a point, sampled as above. It need not fit in a minimum global installation.

The table gives **maximum adaptive readings / minimum sum of adaptive readings** over 5,984 equally weighted histories. Optimize the objectives independently. The final column is the fixed-width cost of naming the side within each public class, maximum and sum in bits.

| Chart | Power | Five before | Five after | Free before | Free after | Side bits |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Original | Full | 1 / 281 | 1 / 144 | 2 / 707 | 1 / 360 | 4 / 13226 |
| Original | Unpadded | 2 / 2019 | 2 / 903 | 3 / 4443 | 3 / 2429 | 4 / 11880 |
| First | Full | 1 / 418 | 1 / 186 | 1 / 678 | 1 / 266 | 4 / 13398 |
| First | Unpadded | 2 / 4053 | 2 / 1962 | 2 / 4906 | 2 / 2721 | 4 / 11940 |
| Restart | Full | 3 / 1835 | 1 / 640 | 3 / 1765 | 1 / 640 | 3 / 12310 |
| Restart | Unpadded | 4 / 5312 | 3 / 2990 | 4 / 6548 | 3 / 3876 | 3 / 10386 |
| Inherited | Full | 2 / 1142 | 2 / 553 | 3 / 2014 | 2 / 1038 | 4 / 12454 |
| Inherited | Unpadded | 3 / 4957 | 2 / 2249 | 4 / 7031 | 3 / 3479 | 3 / 10848 |
| Linear | Either | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 3 / 11574 |

For example, restart with full power before disclosure needs 2,128 readings with a fixed subset per public class. Adaptation reduces that to 1,835. Binary replies cost at least 1,868 bits in total in the instantaneous model below. With a separately billed three-bit address per query, the optimum total becomes 7,408 bits. After disclosure all 320 resolvable doublets need one reading per member, 640 bits under a shared query tree or 2,560 with addresses. The side itself costs 12,310 bits under the stated convention. Directed edges alone cost 13,546 bits conditional on the public data, exactly the direct fixed-width middle-label cost.

The [selection algorithm](fiftyfour/_tripleprobe_timing.py) starts with histories grouped by the known information. A pair requires a test if the two histories have equal eventual sides and distinct target observations. A fixed subset must hit all such pairs. An adaptive branch terminates when none remain within it. Otherwise try every nonconstant test and recurse on its answer blocks. This includes tests that help choose later questions even if they immediately hit no required pair. For worst readings add one to the maximum child value. For total readings add the current population to the sum of child values. Induction on population proves both recurrences exact.

For binary replies the code at each question must decode immediately with the current context known to both parties. Two outcomes cost one bit each. With three outcomes one gets one bit and two get two bits. Give the shortest word to a deepest child for minimum worst depth, or to a largest child for minimum total. Minimize over trees again with a fixed-width address per query when billed. The five installed sites require three address bits, or two among four surviving labels after a reported loss. Free-placement addresses refer to the public local menu in that experiment, without charging for its construction. An isolated sensor lacking the shared answer context could always send two raw bits per winding. These traffic counts exclude transmission of charts, codebooks, the supplied public data and the loss notification.

### Reproduction and follow-up

Run `PYTHONPATH=. python -B -m composition.campaign54 tripleprobe` and `python -B -m unittest test_composition54_tripleprobe`. The archive's `pilot` rows start with the intact panel and then losses 1 through 5. Each timing row gives the number of active starting contexts, maximum menu size there, then peak and sum vectors. Their entries are minimum fixed-subset readings, adaptive readings, binary replies and replies plus addresses. Each control row records classes, tied pairs, intact distinctions still missing, peak and total bits for naming the control in its current class. `field_mark_bits` gives the binary supplement after full field disclosure.

A new connection runs from signed area to the cost of choosing questions. Removing one Fourier lag component leaves the full-field partition unchanged, yet raises the number of installed locations in every spatial chart. In the reverse direction, exact covering and erasure certificates measure which uses of the integral can actually be replaced by local winding samples. Next vary the board bound and ask whether a single panel can simultaneously minimize installation and conditional reading cost. Test a paid hybrid in which transmitting signed area competes with buying the extra sites. Keep the one-bit theorem as a recovery check and linear gaps as a control. The finite installation optima do not establish growth laws or file compression gains. Arbitrary corruption, hidden loss and asymptotic panels are outside this calibration.
