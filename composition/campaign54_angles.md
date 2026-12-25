# Campaign LIV · Is one sign worth buying?

[Prediction before signs](fiftyfour/prospective.md#angles--signs-still-sealed) · [Unsigned selection](../artifacts/campaign54/unsigned.json) · [Physical scores](../artifacts/campaign54/sectors.json) · [Independent replay](../artifacts/campaign54/sectorcheck.json) · [Tests](../test_composition54_angles.py)

The XL training rule from [LIII](campaign53_decisions.md#predicting-a-sign-after-an-unsigned-change) predicts minus on the coarse cell $K=((3,0),(2,0))$. At a sector price of $2/5$ it buys just this cell. It keeps minus for overlap 2 (three training rows), switches to plus for 3 (two) and abstains on unseen sectors. A wrong sign costs two, abstention one or two. Zero is a possible distinct sign.

Keep charts 0, 1, 18 and 20 as controls. Use the same two parenthesizations and all 221 still untouched transpositions in positions 21 through 241. Only two charts have two observations in $(K,3)$. A separate unsigned screen of 5,000 relabellings had 38 with two and one with three. For a test with more remaining observations the [controlled cohort](fiftyfour/_angles.py) chooses a common four-leaf clade geometrically, keeping the old physical operations. Fix the two larger exclusive labels by numeric mask order, require both to lie in that clade, and put the least singleton outside the two four-leaf blocks first. Exchange the next label among common clades of size four. Take both macro shapes on each of the 32 selected permutations. Each gives 14 paid-cell rows among 38. No sign went into selection.

[Physical evaluation](fiftyfour/sectors.cpp) keeps the 32,768-state graph and the 2,450 possible fourth terminals. On a tied optimum compare the smallest number of labels among the four whose deletion raises each side's cost, recording zero when even all four fail. Sum the signed difference over tied terminals before taking its sign. For each subset of the first three labels, keep bits for the possible fourth labels that can be avoided together with it by some optimum. A step removes its own label, a split intersects and alternatives take unions. A spare bit tests avoidance of the three-label subset alone. The common-clade graph independently checks avoidance of both exclusive labels. Replaying the original four-label reader separately agrees on all 591 control rows and all 285 fresh observations in $(K,3)$. Aggregates below use the stipulated observation multiplicities. Repeated inputs are dependent.

## Frequency alone would have given the wrong explanation

Use **fifths of a service unit** throughout the following prices. Gain is positive for a cheaper policy. Let $N$ count known paid rows and $a$ their sector-3 count. On the old conditional rates the net gain at training frequencies would be $2N$. Reweighting gives $10a-4N$ extra. Each actual minus in sector 3 removes 20 and each zero removes 10. Assign unseen sectors separately their coarse loss less abstention and the two-fifths reading fee.

| Population | Rows | Training rates | Frequency change | Reversals | Zeros | Unseen at rent 1 | Total at 1 | Total at 2 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Historical charts | 591 | 8 | 4 | −40 | 0 | −7 | −35 | −40 |
| Transpositions | 31,668 | 266 | 138 | −1,180 | 0 | −377 | −1,153 | −1,508 |
| Controlled | 2,432 | 1,136 | −92 | −2,580 | −10 | −1,146 | −2,692 | −4,332 |

[Charges and duplicates](../artifacts/campaign54/frequencies.json). Chart zero again loses $12/5$ service units on one known reversal. Removing repeated full physical rows in order, starting with training, leaves 30,209 transposition rows and gain −1,077 at rent one. Removing even repeated short views leaves 20,573 and −772. The controlled population has 2,432 distinct full rows but 1,216 distinct short views. Identical short views need not agree. Across 32 paired charts eight have different sign words in the positive sector. Of the 109 aligned positive-sector observations eight have opposite signs and one changes between minus and zero. Charts 276 and 277 have exactly the same entire ordered short views and overlap frequencies, yet the purchase earns −48 versus +2 at rent one.

## Charged correction

Consult the first $r$ signs in the trained positive sector and reverse the prediction on the remainder only on a strict opposite majority. Each sign inspection costs five fifths. In the **strict** comparison against the already purchased rule charge all the inspections and credit gains only on uninspected rows. In the service comparison the inspection itself serves its row. The comparison to coarse alone also charges every sector reading, including during selection of the rows to inspect.

| Population | $r$ | Signs inspected | Positive-sector remainder | Strict gain | Charts with strict gain | Service gain vs purchased | Service gain vs coarse, rent 1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Transpositions | 1 | 65 | 2 | −305 | 2 | 265 | −888 |
| Transpositions | 2 | 67 | 0 | −335 | 0 | 255 | −898 |
| Transpositions | 3 | 67 | 0 | −335 | 0 | 255 | −898 |
| Controlled | 1 | 64 | 154 | −150 | 19 | 200 | −2,492 |
| Controlled | 2 | 120 | 98 | −590 | 1 | 120 | −2,572 |
| Controlled | 3 | 162 | 56 | −670 | 6 | 230 | −2,462 |

At $r=1$ the controlled rule switches 35 times, with 19 wins and seven harmful switches on held rows before fees. Both sparse charts with a remainder win one service unit net against an already purchased rule. No controlled chart beats the coarse rule on the stricter remaining-row comparison at $r=1$. The prospective forecast of some wins is conditional on the comparison.

[Broader corrections](../artifacts/campaign54/signbills.json) include the most frequent historically negative coarse bin and all known fine bins carrying a nonzero sign. Ties in selecting the former go to the least unsigned name. At one sign per eligible fine bin and rent one the strict gains against already purchased predictions are respectively −3,725 and −20,260 across transpositions and −1,160 and −1,920 under controlled changes. Reading all sectors adds $2$ fifths per row against the coarse comparator. The numerical archive includes all three inspection limits, both rents, both duplicate controls and exact uniform sampling without replacement. For example, on controlled positive sectors one uniform sign gives expected strict gain −92, compared to −150 in case order. With $o$ opposite, $s$ same and $t$ neutral signs, a sample of counts $(i,j,k)$ has weight $\binom oi\binom sj\binom tk$. A strict opposite majority gains $10(o-i-s+j)$ before fees on the other rows.

[Transfer across parenthesizations](../artifacts/campaign54/otherchart.json) gives a separate control. Use the first sign in one shape to predict the other. In the two directions the raw gains on the 109 target observations are 200 and 240, just 60 and 90 when excluding the matching pilot positions. Even with the destination sectors already paid, charging the source's 448 sector reads and 32 inspections gives −856 and −816 on the full destination. The pairing shows why a useful signal need not pay for its collection.

## Exact worst-case value of signs once frequencies are available

For a different decision, choose whether to enable the old purchase rule on a whole future use of the same chart. Let the frequency survey already be available. If bought separately it adds two fifths per paid-cell row. Allow all sign completions independently, a relaxation of physical realizability. Work in ordinary units here. For $a$ sector-3 rows, $b$ unseen paid rows and $m$ paid rows overall, the gain from enabling is

$$
d+\sum_{i=1}^a u_i+\sum_{j=1}^b v_j,\qquad
d=-2m/5+(1-\mathrm{rent})b,\quad
u_i\in\{-2,0,2\},\quad v_j\in\{-1,1\}.
$$

With residual center $x$ and remaining radius $R$, committing according to the sign of $x$ has sharp worst regret $(R-|x|)_+$. For $r$ inspections set $w_r=2\min(r,a)+(r-a)_+$ and $S_w=\{-w,-w+2,\ldots,w\}$. With a cap $k$ and inspection cost $c\ge0$, the minimum worst regret **including** actual inspection cost is

$$
\min_{0\le r\le\min(k,a+b)}
\left\{ cr+\left(2a+b-w_r-\operatorname{dist}(-d,S_{w_r})\right)_+\right\}.
$$

Indeed the indicated $r$ largest radii attain the bound. For the converse the adversary can keep its partial sum at a nearest point of $S_w$ to $-d$ at every prefix of any query order. On adding a radius $h$ the allowed increments are exactly $S_h$. At a clipped endpoint follow the nearer extension. From an interior closest point the residual has magnitude at most one, so a nearest new point is reached by zero or a single unit toward the target according to parity. This works also at ties. Increasing $w$ by one decreases the remaining radius by one and changes nearest distance by at most one. Hence for any stopping time the actual inspected radius cannot give a smaller worst charge than $w_r$. No adaptive order improves this deterministic guarantee.

[Direct branch recursion](fiftyfour/anglebound.py) agrees in 199,840 checks. In the [64 controlled charts](../artifacts/campaign54/anglebound.json) with rent one, certifying an optimal action can require six through twelve signs. At cost one, a cap of three never beats immediate commitment in worst-case value. Unlimited inspection lowers the sum of those guarantees from 2,028 to 1,990 fifths. The next question is whether charging a few additional structural observations can restrict the completion set enough to change that guarantee. Keep charts 276 and 277 as the first obstruction.
