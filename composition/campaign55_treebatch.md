# Exact two-hit recovery sometimes needs linearly many batches

[Prediction](fiftyfive/disclosure_plan.md) · [LIV lower bound and examples](campaign54_readers.md) · [Extension](fiftyfive/treebatch.py) · [Integer checks](../artifacts/campaign55/treebatch.json) · [Delayed bank prices](campaign55_latebank.md)

**There is no bound on the number of adaptive batches needed to attain the two-hit bound plus one.** Take either of the two five-batch orbits on the four-cube and append $h$ binary decisions. With the following physical questions the exact number of individual readings is $2h+7$, but the batch count grows at least linearly with $h$. A batch is chosen entirely before any of its answers are received.

## The family

Use one of the masks 6650 and 7164 on the four-cube. The suffix $v$ is a four-bit word whose integer index is a set bit of this mask. The other input $u$ is an arbitrary length-$h$ binary word. Require full identification. Permit four individual suffix-coordinate questions. For each binary word $w$ of length below $h$ also permit the question
$$
                     \text{Does }u\text{ begin with }w1\text{?}
$$
This is again a subset of a cube with its coordinate queries. Prefix answers determine $u$ by descent. One answer may be flipped or explicitly invalid.

For a fixed truth, every rival must be distinguished **twice** even on a clean transcript. Otherwise its one lie can reproduce that transcript. A worst local two-hit cost $m$ gives a lower bound $m+1$ by the [last-reply argument](campaign54_readers.md#when-the-two-hit-bound-is-exact). Here $m=2h+6$. For $u=0^h$, compare the words with a single one. Each differs on exactly its own one question. Keeping the suffix fixed forces $2h$ separate reads. Holding the prefix fixed and taking a worst suffix forces the other six by the old local test. Conversely doubling the $h$ questions along the true prefix path certifies that prefix. Add any local six-read suffix certificate. A rival differing in both parts is also covered.

For attainment ask each successive prefix question twice. On a disagreement use a third read to settle the question and then read the rest of the prefix and all four suffix coordinates once, since the error is spent. An invalid reply can use the same budget. If all paired readings agree, use the seven-read suffix strategy. This takes at most $2h+7$ readings in at most $h+5$ batches. A disagreement after $j$ paired questions takes at most $j+1+(h-j)+1=h+2$ batches, even without combining stages.

## Why large batches cannot replace many rounds

Fix a suffix needing six local hits and follow the truthful histories of all $2^h$ prefixes. Each path still pays at least six suffix reads. Thus at most $2h+1$ prefix questions can occur on it. A batch of $q$ such questions has at most $q+1$ possible truthful answer vectors. Prefix cylinders are laminar, so one can specify the minimal positive cylinder or state that all are negative. Duplicate questions do not increase the count.

Let $F(t,r)$ bound the number of different truthful leaves with at most $t$ remaining prefix reads and $r$ rounds. Take $F(t,0)=1$. On choosing $q$, at most $(q+1)F(t-q,r-1)$ leaves result. Thus even when batch sizes depend on all earlier answers, $F$ is bounded by the maximum product of $r$ factors $q_i+1$ with $\sum q_i\le t$. Equalizing the integers gives the maximum. If $2h+1=qr+s$ with $0\le s<r$, then a necessary condition is
$$
          (q+1)^{r-s}(q+2)^s \ \ge\ 2^h .
$$
For $h>3$ even $h/3$ rounds are too few. The real product bound $(1+(2h+1)/r)^r$ increases with $r$ and at $h/3$ is $(7+3/h)^{h/3}<2^h$. At $h=100,1000,10000$ the integer condition requires at least 38, 377 and 3,770 batches respectively.

The solver reconstructs both orbits and their one-bit extensions. At $h=1$ the two systems have 18 and 20 hypotheses respectively. Each needs nine reads and **still exactly five batches**, with fifteen reads needed to make the entire procedure fixed. The growing lower bound is asymptotic. The integer product gives a necessary condition, not an asserted exact round count for larger $h$.

The connection to the [inspection word](campaign55_inspectionword.md) has two different mechanisms. Last-reply ambiguity controls the length on both systems. Nested question supports bound the number of histories one batch can distinguish here. For equality questions the same bound holds because distinct marker sets are disjoint, yet a truthful search for a minority can ask the full minority at once. Test a hybrid bank permitting equality at tree nodes as well as a few transverse suffix questions. A family with more than $q+1$ truthful patterns in one batch marks exactly where the laminar argument ceases to apply.
