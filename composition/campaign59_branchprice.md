# LIX · Adaptive parities and the cost of a late prefix repair

[Prediction](fiftynine/branchprice.md) · [Earlier adversary](campaign58_calibrations.md#the-square-root-is-necessary) · [Revised reader](fiftynine/branchprice.py) · [Faults](../artifacts/campaign59/branchprice.json) · [Checks](../test_composition59_branchprice.py)

In the same one-flip-or-invalid model with either prefix mask and $2h+7$ total reads, let $R(h)$ be the optimum number of batches. Even allowing **adaptive** affine Boolean questions on the prefix, provided at most $o(\sqrt h/\log h)$ are asked on any path,
\[
 \frac{\sqrt 8}5\le\liminf\frac{R(h)-2h/5}{\sqrt h}
 \quad\le\quad \limsup\frac{R(h)-2h/5}{\sqrt h}\le\frac{12\sqrt2}5 .
\]
Select parities using all earlier replies. Two adaptive questions therefore preserve the lower constant. The constructive upper does not require transverse questions. The two constants still differ.

## Recover a full prefix before each new parity

Fix the hard suffix. The [embedded rank argument](campaign58_calibrations.md#the-square-root-is-necessary) chooses a truthful response preserving maximum binary embedding height after every ordinary batch. A general binary colouring of an arbitrary such embedding could destroy a large fraction of its height. What matters here is **how the embedding was reached**.

Work in free bits of a rightmost-pivot affine parametrization. The original prefix tests remain empty, constant or prefix cylinders. All earlier ordinary replies on the truthful path impose at most $q=2h+7$ membership or nonmembership tests. Their joint success region is a disjoint union of at most $1+hq$ full prefix cylinders. Indeed refine the trivial partition by splitting along each path to a tested prefix, adding at most $h$ pieces. If an embedding of height $a$ is retained there are at least $2^a$ feasible leaves. One cylinder therefore has height at least $a-J$ where $J=\lceil\log_2(1+hq)\rceil$. Restrict to that cylinder **before** imposing each new adaptive question. It need not lie inside the chosen embedding. Every leaf gives exactly the already issued answers. If the cylinder is taller than $a$, shorten it to $a$.

The new affine functional restricts to an affine functional of the remaining free bits. If nonconstant fix either truthful value and pivot on its rightmost bit. This costs one further height at most, and keeps the prefix property. For several in one batch do this jointly. Then treat all ordinary questions in that batch by the old cut lemma. Choosing the transverse answers first in this analysis is legitimate because every question in a batch has already been selected. No assumption is made about future questions.

Here is detailed slack accounting. With at most $b$ adaptive questions take
\[
 S=2h+7+5R-4h,\qquad
 S_*= S+8b(J+1)+b.
\]
At each rebase lose at most $J+1$ height freely per question. If the remaining ordinary part loses height $k$ with $m$ ordinary questions, charge $m+5-4k\ge0$. Add one artificial slack to each batch with a rebase to interrupt tight runs. Total charged slack is at most $S+4b(J+1)+b$. In any run with no such batch, the clean subtree $U$ and second subtree $V$ of the earlier proof are **full subtrees in the current embedding**. They need not be full prefix cylinders. At the start of the run the reply on $U$ also works on every leaf of $V$ with at most one flip. Later tight batches preserve all of $V$ because a cylinder reaching both subtrees contains all of $U$. The next rebase ends the run.

For precision about the continuation on $V$, retain its containing child cylinder at the run's first split and the previous transcript. Within it all $2^r$ leaves of the embedded $V$ remain valid, with $r$ its height. In the clean-pair case all of $V$ matches with the same flip. In the one-clean case on $V$ only a single cut varies, so one can instead allow either value at that position, omitting that one test. Earlier answers are all truthful and the later tests are disjoint from $V$. Include the prefix containing $V$ by restricting the ambient tree to it before the partition bound. Thus the same $J$ bound applies when rebasing, even if some ordinary batches have intervened on that continuation.

If $j$ slack units have already been spent before the run, and the batches after its first lose total height $d$, the main transcript costs at least $4(h-r+d)+j-4b(J+1)-b$. A truthful continuation in the second subtree still requires at least $4r-4b(J+1)$ more. Thus $4d\le S_*-j$. Initial slacks of runs are distinct integers. Nontight batches lose at most $4S_*$ ordinary height, and rebasing accounts for at most $b(J+1)$ more. Hence
\[
 h\le b(J+1)+\frac{S_*^2+57 S_*+24}8.
\]
For the stated $b$ this gives the lower constant. Without the second subtree this would only give the old first-order round bound.

## A smaller buffer and a bounded chain

Keep the [pending-region invariant](campaign58_calibrations.md#certifying-only-the-unresolved-suffix). After $t$ proposed letters on $q$ calls let $s=2t-q$. Let $d$ be the length of the pending suffix, counting from the last uncertified one or consisting entirely of zeros. The first fault creating a false prefix prevents all later genuine positives. Each full-level batch is checked against its complete pattern. These facts give the same truthful restart point $t-d$ as before.

Fix $B\ge6$, $K=\max(4,\lfloor\sqrt B\rfloor)$, $L=\lceil 5B/4\rceil$. Use paired ending when fewer than $L+K$ letters remain, first verifying pending tests in chunks of at most $L$. Otherwise bootstrap with single tests until $s=B$. Thereafter use these rules.

1. When $d\ge B+L$, repeat the first $L$ pending tests. Agreement reduces $s,d$ by $L$. Reset the next chain size to two.
2. With $d\le s-4$ use all one-child cylinders through two levels if $s=B$, three otherwise, gaining one or losing one unit of $s$. Reset the next chain size to two.
3. Otherwise test the one-child cylinders down a zero chain, starting at **two**, doubling after an all-negative batch and capping at $K$. A positive at position $j$ of a batch of size $k$ gives $j$ letters and changes $s$ by $2j-k$. Restart the next chain at two.

Always $s\ge d$, $d<B+L+K$, and after bootstrap $s\ge B$ until ending verification. For the last assertion at a chain positive the preceding negative batches since the last reset have already supplied at least $k-2$. An impossible or invalid main reply spends the fault and certifies the current prefix. That batch cost at most $s+1$, so take a truthful single and then alternate two and three complete levels. On any verification disagreement restart truthfully from $t-d$. Verifying $k\le L$ tests has left a deficit of $2d-s+k\le d+k$ calls above twice that restart position. At least $L$ letters beyond the tentative prefix remain, since the last main batch started with at least $L+K$ and advanced at most $K$. Use singles to clear a positive deficit, then complete levels in pairs. A late paired disagreement spends the fault and permits truthful singles from there. The final four truthful or seven protected suffix calls remain available.

For the constant, measure surplus in batches over $2/5$ times the number of proposed letters. The bootstrap costs $3B/5$. Depth two has surplus $1/5$, depth three saves $1/5$. Between any two depth-two batches there is a depth-three one unless a partial verification intervenes. Indeed every chain ending in a positive gains nonnegative net $s$.

Cut the run after bootstrap, every successful partial verification and every chain positive. Within each piece come full levels, then a chain if needed. Its negative steps increase $s,d$ equally, so a return to full levels within that piece is impossible. At all piece starts $s\le B+L+K+2$. Indeed before any chain $s\le d+3\le B+L+2$ and it gains at most $K$. Full levels never raise the start beyond this bound. A piece starting just after verification has $s\le B+K+2$ and after a chain positive has $d=1$.

For all sufficiently large $B$, **every successful partial verification is preceded in its piece by at least two all-negative chain batches**. Otherwise at most two letters came from the chain, so full levels had to reach $s\ge d\ge B+L-2$. This is impossible from bootstrap or the previous verification. After a positive, full levels would have supplied at least $B+L-3$ letters. Reaching this high $s$ excludes any depth-two step, since all subsequent full levels would then keep $s\le B+1$. Thus at least $(B+L-3)/3$ units would already have been spent from $s$, exceeding $K+4$. This proves the claim. Two negative batches cost two for six letters, saving $2/5$, and later negative batches cannot worsen this. They pay the possible extra depth-two surplus of $1/5$ after each partial check.

A chain ending with a positive has surplus at most $4/5$. With the first positive in batch one, two or three the least advances are one, three and seven letters. Any later batch raises the minimum advance by at least four. A chain ending at the final check without a positive costs at most a constant surplus. The partial checks each settle $L$ distinct letters. For every chain ending in a positive, charge its surplus to the $d\ge B-3$ pending letters **just before the positive batch**. They have not already been verified, and the positive permanently settles them. These two types of charges have disjoint addresses. A later fault cannot undo a letter already certified. Their total surplus is bounded by
\[
 h\max\{1/L,4/(5(B-3))\}=4h/(5B)+O(h/B^2).
\]

A late restart may lose $d$ tentative letters and spend at most $d+L$ truthful singles. The surplus against final correct length increases by at most
\[
      2d/5+3(d+L)/5\le B+8L/5+K=3B+o(B).
\]
The paired ending has fewer than $L+K$ letters and fits the same allowance even with a final invalid symbol. The ending verification uses a bounded number of chunks. Together this gives
\[
 R(h)\le 2h/5+18B/5+4h/(5B)+o(B)+O(h/B^2+1).
\]
Choose $B$ nearest $\sqrt{2h}/3$. The [replay](../artifacts/campaign59/branchprice.json) retains all 128 seven-letter words and five structured words at each of lengths 44 and 81. It tests 3,008 single flips and 3,008 invalid answers, including the last possible paired reply and disagreements during partial and final verification. These small instances check correctness. The limiting comparison uses the proof above.

An adaptive change of coordinates has a price bounded by a logarithm of the number of cylinders already specified. A physical reread has a different price governed by how much still fits on the second possible history. It would be useful to know whether the logarithmic loss per rebase is necessary for many adaptive choices, and whether a variable reserve matched to the remaining height closes the gap between the constants.
