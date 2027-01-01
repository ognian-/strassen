# Two unpaired histograms after a physical insertion

[Predictions](campaign64_movement_predictions.md) · [Direct check](sixtyfour/movement_unpaired.py) · [Physical controls](../artifacts/campaign64/movement_unpaired.json) · [Tests](../test_composition64_movement.py)

## One binary choice replaces the entire pairing

Keep the [interval model and purchased site of LXIII](campaign63_movement_mark.md#one-paid-cut-without-a-mark). Delete every correspondence between old and new readings, retaining just two histograms on the same $n$ active jobs. **The only possible ambiguity is which of two masses is that of the exposed line.** One extra binary answer always suffices. Frequently the two histograms alone solve the problem, in particular whenever every outside point is simple, the two nontrivial masses coincide, or either candidate fails a test below. No example requiring the bit is known.

Write $C(i)=\binom i2$, $J(i)=\binom i3$. For the original triple count $d$ per job retain the multiset of deficits $D=C(n-1)-d$. For the second reading retain separately $R=n-$ the number of admissible omission partners of that job after omitting the new job. These are measurements on actual interval boards. As before one can expose either long line, and the inactive count is separate. If the simplification is uniform the [degree-only inverse](campaign61_movement_sites.md#no-long-line-requires-no-further-reading) already applies.

Use the [contraction bound](campaign61_movement_sites.md#one-position-with-an-anchor). The simplification has one or two long lines and every contraction has at most two nonsingleton nonloop classes. On the exposed line $L$ of mass $M$, $R=M$ on every job. Outside it $R$ is the actual multiplicity, so there is at most one heavy point of weight $q>1$. Set $q=0$ if absent. The second histogram lists each of $M,q$ with its own multiplicity, aggregating if equal, and $l=n-M-q$ ones. We prove that **given which is $M$**, the first histogram can be paired to the second. Then the old anchored inverse followed by the [two-degree theorem](campaign61_movement_singular.md#two-numbers-per-job-globally) recovers the entire triple system up to permutation.

### The deficit identities

Write $T=n-M$, $\delta=C(M-1)+C(q)$ and $E=\sum_{v\in L}C(w_v)$ for point weights $w_v$. Every exclusive light on $L$ reads $\delta$, and one exists. On a single line an outsider contraction allows at most two heavies there. On two lines contraction of an exclusive point on the other line allows at most one exclusive heavy on $L$, and at least two points are exclusive. In particular $E<C(M-1)$. Write $A=C(q)+E<\delta$.

* On a **single line**, an $L$ point of weight $w$ reads $\delta+(w-1)T$. Exterior lights read $A$, and the heavy, if present, reads $A+(q-1)(n-q-1)$.
* With two lines first suppose $q=0$ or the heavy belongs to the **other line**. Let $h$ be the shared mass, zero for disjoint lines, $x$ the exclusive heavy mass on $L$ or zero, $b$ the number of other-line exclusive lights, $B=b+q$ the other-line exclusive mass and $g=l-b$ the number of exterior lights. Here $b≥1$, $B≥2$, $E=C(h)+C(x)$ and $P=C(B)-C(q)>0$. The readings per job are
$$
\begin{array}{c|c|c}
\text{point}&\text{multiplicity}&D\\ \hline
\text{exclusive lights of }L&M-x-h&\delta\\
\text{exclusive heavy of }L&x&\delta+(x-1)T\\
\text{shared}&h&\delta+(h-1)T+P\\
\text{exterior lights}&g&A\\
\text{other-line lights}&b&Y=C(B-1)+E+h(B-1)\\
\text{other-line heavy}&q&Z=Y+(q-1)(n-h-B)
\end{array}
$$
  Ignore zero multiplicities. In particular $A<Y$ since $b=1$ requires $h>0$ when $q>0$, and $Z>Y$ when present.
* If $q>0$ is **outside both**, contractions force disjoint lines with only lights. Put $b≥3$ lights on the second and $g=l-b$. Besides the $M$ copies of $\delta$, there are $g$ copies of $A=C(q)$, $b$ of $D_0=A+C(b-1)$ and $q$ of $Z_0=A+(q-1)(M+l-1)$.

These formulas count missing pairs after fixing one job. For instance on the shared point count first all failures due to the exposed line or parallel pairs, then the $P$ distinct-point pairs across the other line away from the intersection. Each dependent triple contributes to three deficits. Thus the measured total
$$
 S=\tfrac13\sum D-J(M)-J(q)-C(q)(n-q)
$$
equals, respectively,
$$
  T E,\qquad T E + J(b)+qC(b)+hP,\qquad J(b).
$$
The second formula adds exactly the triples on distinct points of the other line. In particular it charges two separate dates of a repeated point as parallel before pricing line membership.

### Inversion when an outside heavy, if present, lies on the other line

First compare two solutions of the middle type. Count jobs below $\delta$.

* If the count is $T$ all outsiders are known, with the largest $q$ jobs among them assigned to the heavy if present. If the count is $l<T$ then again all lights are below, the heavy at or above. Otherwise $Y≥\delta$ and the low count is exactly $g<l$. In every unsolved case we know $g$ and $b$. With $l$ jobs below, two distinct low bins mean that the first has size $g$, and just one means $g=0$.
* If $g>0$ read $E$ from $A$ and then $h$ from $S$. This fixes $Y,Z$, hence the outside multiset. If $g=0$ then $B=T$ and $S$ fixes $E+Kh$ with $K=P/T>0$. As $h$ increases the value of $Y$ increases strictly with slope $T-1-K$. When present $Z$ increases with slope $T-q-K>0$, since $K=b(T+q-1)/(2T)<b$. Thus if $Y<\delta$ has already been observed then the solution is fixed.
* The remaining case has $g=0,\ Y≥\delta$. Suppose two possible solutions had $h_1<h_2$ with difference $d$. If $Y_1>\delta$, equal counts at $\delta$ imply $x_1-x_2=d$. Comparing $E+Kh$ now gives $x_1=h_2+K$ and $x_2=h_1+K$. The second exclusive-heavy reading equals the first formal shared reading $\delta+(h_1-1)T+P$. This exceeds $Y_1$ by $C(M-1)-E_1+h_1-1$. Even when $h_1=0$ it is positive since then $x_1>x_2≥2$ and $x_1≤M-2$. Every other reading of solution two above $\delta$ exceeds $Y_1$ too. There is no place for its $b$ copies.
* If $Y_1=\delta$ instead, equal multiplicities imply $x_1-x_2=d+b$. The two shared and the two other-line heavy values, where present, increase strictly. The new shared reading is above $\delta$. Hence the first exclusive heavy must reach at least that new shared value, so $x_1≥h_2+K$. But
$$
 C(x_1)-C(x_2)=d(h_1+h_2+2K-1)/2.
$$
  Already $C(x_1)-C(x_1-d)$ reaches the right hand side. Passing down another $b$ steps increases it strictly unless $x_2=0$ and $x_1-d=1$. Then $b=1$, and $x_1≥h_2+K$ forces $h_1=0$. Such a disjoint second line would have at most two points.

This determines the joint readings even with unknown shared mass. For a single line alone, $S$ determines $E$, so all exterior values are known. Compare this with the middle type. If $l=0$ only the single line is possible. If all $T$ are below $\delta$ both assignments coincide. Otherwise the low count must be $l$ with $q>0$. The single line puts every light in one low bin, forcing $g=0,\ b=l$ in the middle model. Equality of that bin gives
$$
 E_{\rm single}-E_{\rm middle}
   =q(b-1)+C(b-1)+h(B-1).
$$
Multiplying by $T=B$ strictly exceeds $J(b)+qC(b)+hP$ by the same formulas. For $b=1$ one has $h>0$. Thus the totals could not agree.

### Excluding confusion with an exterior heavy and two disjoint lines

For this last type $S=J(b)$ determines $b$. Suppose it imitates another type with the same $M,q$. In the middle type denote the light counts by $b',g'$. Since $q>0$, the total forces $b'<b$, hence $g'>g$.

1. If $D_0<\delta$ and $Z_0<\delta$, all $T$ are below and every $L$ job reads $\delta$. Any competing solution must have $E=0$ and no shared point. It gives more than $g$ jobs at $C(q)$, impossible.
2. If $D_0<\delta≤Z_0$, the $l$ low readings have minimum multiplicity $g$ when $g>0$, too few for the middle type and also too few for a single line. If $g=0$, the middle type has two low readings since $0<g'<l$. The single line would have $E=C(b-1)$ and $TE>J(b)$.
3. If both $D_0,Z_0≥\delta$, the low count $g$ is too small for either alternative.
4. If $Z_0<\delta≤D_0$, necessarily $b≥M>q$. Thus $g+q<l$ and the only possible rival has $g'=g+q$ with one low bin. This forces $g=0$, $b'=b-q$, and $E'=(q-1)(M+b-1)$. But $TE'>J(q)+(b-q)C(q)=J(b)-J(b')-qC(b')$. Again the totals disagree.

Consequently at most the order of the masses can be missing. One quick a priori exclusion is useful. For distinct candidate masses $m<Q$, the smaller one cannot be the line if $m<3$. If $Q-m>C(m-1)$ the two orientations cannot coexist either. Indeed a line of mass $Q$ would require a light deficit $C(Q-1)+C(m)<C(Q)$, whereas the smaller line with exterior heavy $Q$ permits no deficit below $C(Q)$. These tests apply before the general reconstruction.


### What the physical experiment supplies without that bit

Generate every [guarded two-line model](sixty/movement_lines.py) with a long line through twelve active jobs and test both choices of exposed line. Compute the deficits twice, from the formulas and from the actual allowed triples. Check the reconstructed triple system. Use only the sorted deficit and $R$ lists to build the inverse. The 3,025 exposures have 2,869 different marginal records and **no collision of required mass or recovered system**. At twelve alone there are 86 exposures with a larger outsider, 63 with equal masses, 44 with a heavy outside both lines and 768 with nonempty intersection. These counts overlap.

Then generate three-site interval boards and insert at genuine cuts. All 397 full boards pass, including 171 with one exposure and 41 with two. The lookup also succeeds at both choices on the [larger outsider](campaign63_movement_mark.md#one-paid-cut-without-a-mark) $(3,7,5)$ and three other disjoint controls, and with shared weights 1, 2 and 7. The result through twelve checks the new formulas against the matching and inverse procedures. The [earlier degree-only enumeration](campaign61_movement_search.md) already recovers the required system through 57 active jobs even without a purchased site. The new comparison also asks which line mass was exposed. The latter remains open in general, as does eliminating the last possible orientation bit in this theorem.

## A third outage of unknown date

[Public-ticket verifier](sixtyfour/movement_outage.py) · [Policies and controls](../artifacts/campaign64/movement_outage.json) · [Prior third deadline](campaign63_movement.md#the-third-outage)

**The first question has to change, yet the stock price does not.** Keep all 650 tickets, the five distinct supplemental tests and one possible lie shared with the public word. One vulnerable address disappears after each of the first two answers. A third loss can occur after any answer from two to five, inclusive, even on a date chosen from all evidence so far. The answer is delivered before the loss and remains available. All unused physical addresses removed are disclosed, while the later outage schedule is never promised. The stricter window from three to five and the fixed double loss after answer two serve as controls.

Use the redesigned [twenty-stock](../artifacts/campaign62/movement_global.json) plus 1420. The installed vulnerable addresses are 1418,1420,1428,1429. This same stock suffices even against adaptive timing. The lower bound 21 follows from the [forced ordinary opening and single-use voucher](campaign63_movement.md#a-deadline-on-a-retained-name), since the calendar with losses after answers one, two and three is included. In particular this is sharp both for the three-to-five and two-to-five windows. With the fixed double loss after answer two, a twenty-stock has at most three vulnerable names, using the older necessary conditions already under two consecutive failures. On the hard ticket it must open ordinarily, leaving just the second answer as a possible vulnerable reply. The failed voucher gave strictly more, so this control also costs 21.

At a node remember two disjoint sets of histories with their lie still available or already spent, the unused addresses, depth and whether the third loss is pending. With $d$ replies remaining, require the sum of $d+1$ per label having a clean history and one per other live label to be at most $2^d$. For necessity fix a possible loss schedule and remover. A clean history admits one transcript with no lie and one for each possible lie date, distinct at the first discrepancy, padding terminal nodes if needed. No two required labels can share a transcript. For each permissible next address try both answers. The wrong clean histories transfer to spent. For **each** answer try all sets of new losses, including withholding the third or paying it immediately if legal. Removing as many unused names as possible is worst. No suppression of equal-response actions is needed while timing still affects a future available name. Once no further loss can affect the tree, complementary addresses are interchangeable after interchanging their two branches. A constant test at that point can be omitted. This gives a finite exact recursion.

Rebuild the history table by the prior independent 95-tip replay. Of 650 tickets, 644 still admit ordinary-only trees. Keep the 573 inherited ordinary trees and redetermine the 71 ordinary repairs. On the remaining six the following first choices work without notice of the wear date.

| Ticket | Third after 3–5 | Third after 2–5 |
|---|---|---|
| 4,294,983,684 | 1341 or 1425 | 1341 or 1425 |
| 7,717,535,748 | 487 or any installed vulnerable name | any installed vulnerable name |
| 7,851,753,476 and 7,985,971,204 | 487 | 487 |
| 17,179,869,223 and 17,448,304,679 | 460 | 460 |

The first two rows list *every* winning first address. The other rows list one witness per ticket. On 7,717,535,748 the clean pair differs exactly on 487 and the four installed vulnerable names. After an ordinary opening and adversarial losses 1 then 2, at most **one** vulnerable distinction can be used, leaving two total. Three are needed against a lie. A vulnerable opening instead retains a second such answer before the double loss and 487 remains available. At most two vulnerable answers are guaranteed, because even using them at both first opportunities leaves none after the double loss. On the hard ticket at most one is guaranteed due to the compulsory ordinary opening. At the later deadline, 487 first can still save two vulnerable answers. This explains the failure of the forecast that an earlier loss would force a larger stock. The first action is a resource even when the paid inventory stays unchanged.

## No 1423 costs exactly one additional address

[Grouped and physical searches](sixtyfour/movement_prices.py) · [Call counts and stop indicators](../artifacts/campaign64/movement_prices.json) · [Nineteen priced demands](campaign63_movement.md#a-separate-lower-test-when-1423-is-absent)

The separate two-outage problem **without address 1423 costs exactly 21**. Rebuild all 26,395 original distance demands. Under two successive losses at stock 20 retain the compulsory ordinary names $1341,1424,1425$ and the earlier forced three vulnerable names, excluding 1421. From each demand subtract the ordinary compulsory hits. Credit each demand independently with the most vulnerable hits that could survive, at most $\min(2,\lceil s/2\rceil)$ for $s$ eligible vulnerable hits. The remaining fourteen ordinary names must serve all the resulting 9,889 inequalities, including the forced hit in $A$. None of these relaxations assumes a common strategy across different public tickets.

The previous literal 19 prices give total demand 164 and highest column price 12. Thus each eligible ordinary name earns at least eight, leaving 457. Here the defect of almost identical prices becomes useful. **Group first on price incidence alone**. The resulting 53 signatures may be used repeatedly up to the number of actual names they represent. On every unpaid demand charge a whole hit per use if *any* representative can hit it. This overcredits a signature, potentially using different representatives for each remaining obligation.

In this relaxed search retain a demand whenever none of the first 128 retained subsets dominates it after restricting to the 457 names. This version keeps 1,592 masks including redundant obligations at different demands on the same support. At every node with $k$ slots left the slack is $12k$ minus the positively weighted unmet total. Drop any signature whose price on the remaining unmet rows is below twelve minus the current slack. Taking it even once, before all other columns, would make the remaining total unaffordable. For a required row branch on its first chosen signature in index order, forbidding earlier alternatives in that row. The same signature may still occur later in its chosen branch. A paid total of 164 prevents any completion before fourteen uses.

For each resulting signature multiset restore the **original** unmet demands from the root and retain every address of a purchased type. Now branch on actual distinct addresses with their own incidences, spending the matching signature quota at every use. Remove a type as soon as its last quota is paid. Again branch on the first selected address on an unmet row and remove the earlier alternatives. Failure even under the optimistic survival credits is a certificate against any 20-stock.

The relaxed search ends after **3,661 calls on 126 candidate multisets**. Reconstructing their representatives takes **11,275 calls**. Every one fails. Neither limit of 500,000 and 200,000 respectively binds. The earlier guard hit at 40,000 calls by assigning individual names too early. The [existing omission stock](../artifacts/campaign60/movement_stock.json) extended by 1418 and 1420 supplies the upper bound, with [both loss timings checked previously](../artifacts/campaign62/movement_second.json).

This is a reverse test for the histogram theorem. Knowing the mass classes on a line allowed reconstruction from anonymous deficits. Here **no** lift of an apparently feasible multiplicity list works. Yet deliberately forgetting the actual names before that last test gives the shorter proof.


### A deferred request for every receiver

Keep the [126 edited partitions](campaign63_movement.md#late-delivery-of-all-tied-labels), including all 114,649 individual winning pairs, their checksum and all 14,524 winning-group lookups. The late request now asks for **every** receiver membership after the first answers. Full installation at the start costs 245,447. Paying first-use headers and only the extra winning links costs 144,877, then supplying all missing links adds 101,945, for 246,822. No new scan is priced in this comparison. Add the common lookups, winning-relation storage if required and any charge for transmission separately. With an independent extra request of probability $p$, the all-at-once choice first ties the deferred one at $p=100570/101945$. This is a crossover between the two contracts only.

The two histogram observations and the group delivery both lose a name. On the line system an anonymous count of jobs with each required deficit can force nearly all of the pairing. In the reverse direction, store the aggregate group costs but defer the winning membership links in the actual partitions. The service now saves work only against the client who does not request the missing names. The same application of one-action foresight to the [knot gate](campaign64_movement_rounds.md) separates information about a future question from its actual delivery.
