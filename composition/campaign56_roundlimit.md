# Exactly two batches per five prefix bits in the limit

[Prediction](fiftysix/decision_plan.md) · [LV family](campaign55_treebatch.md) · [Checker](fiftysix/roundlimit.py) · [Finite controls](../artifacts/campaign56/roundlimit.json) · [Tests](../test_composition56_roundlimit.py)

For either mask 6650 or 7164 let $R(h)$ be the minimum worst number of batches at the optimal budget of $2h+7$ replies. Then
$$
 \left\lceil\frac{2h-1}{5}\right\rceil \le R(h)
 \le \frac{2h}{5}+O(h^{3/4}).
$$
In particular **the asymptotic constant is $2/5$**. The family has a length-$h$ binary prefix queried by membership of cylinders ending in 1. Suffix queries are the four individual coordinates of the chosen mask. A single reply anywhere can be flipped or flagged invalid. All questions of a batch are chosen before that batch is answered. The LV individual-read bound and its seven-read suffix policies remain in force.

## Why the number of patterns understates the obstruction

Take a full binary tree of height $a$. The rank of a leaf subset is the greatest height of a full binary tree embedded among those leaves, allowing edges to be subdivided and the root to move down. The empty subset has rank $-1$ and a singleton rank zero. At an internal node take the larger child rank if the two differ and add one to a common nonnegative rank if they agree. Two empty sides remain empty.

**Cut lemma.** For $0\le r\le a$, at least $2^{a-r}-1$ edges must be cut to make every connected component's subset of original leaves have rank at most $r$. At equality the component of the original root has rank $r$.

For $a=r$ this is immediate. Otherwise consider each child tree separately. Each needs $P=2^{a-1-r}-1$ internal cuts. If both root edges survive and both child counts equal $P$, induction gives rooted ranks $r,r$, too large together. Thus another cut is necessary. With just one extra cut either one child detaches and the other keeps rooted rank $r$, or one retained child has its minimum count and hence rooted rank $r$. The surviving root has rank $r$ either way. Cutting just enough top-level edges to separate the $2^{a-r}$ complete subtrees of height $r$ gives equality, for instance by cutting the right-child edge at each internal node above them.

A batch of $q$ cylinder questions deletes at most $q$ edges. Truthful responses select the component containing the leaf. Repeated questions need no further cut. On an already embedded full subtree each new cylinder gives the whole set, the empty set or a cut on an embedded edge. Thus from any rank $a$ some truthful answer preserves rank at least $a-\lfloor\log_2(q+1)\rfloor$. This bound conditions on an **actual** surviving subtree and composes even after highly unbalanced batches.

Fix the suffix requiring six local hits in the LV certificate. On every truthful path at most $2h+1$ prefix reads can occur. Follow a maximum-rank child throughout. Identification requires rank zero at the end. Use
$$
 4\lfloor\log_2(q+1)\rfloor\le q+5.
$$
Indeed at rank increments $k$ check $4k\le 2^k+4$, with equality at $k=2,3$. Summation gives $4h\le 2h+1+5R(h)$. At 10,000 bits this gives 4,000 batches compared with the LV pattern bound 3,770.

## An error-detecting block

The construction uses location as well as counts. After any proposed prefix $w$ of the current block, each step along that prefix has its direct cylinder question on record. If the step ended in zero the query was about the corresponding one-child. To certify the entire block it is enough to repeat the query at the **last positive** and all subsequent zeros in one batch. If there was no positive repeat every zero. Two yes answers at the last positive certify that entire prefix. The subsequent pairs of negative answers certify the remaining letters by induction. A disagreement, impossible batch or invalid reply proves that the error is spent. Earlier blocks remain known. When working below a known prefix, prepend it to every query.

For a block of length $M=b^3$ choose $b\ge3$ and $L=b^2+4$. After $t$ tentative letters and $q$ queries put $s=2t-q$, and let $d$ be the number of repeated questions needed for this certificate. Start at $s=d=0$. Maintain $d\le s$. At each step take the first applicable rule.

1. With $s<L$ or fewer than three letters left, ask one individual prefix question. This increases $s$ by one. The new $d$ is at most the old $d+1$.
2. With $d>s-4$, ask a chain of $k$ consecutive one-child tests down the all-zero continuation, $k$ the smaller of $b$ and the remaining length. On no positive advance by $k$. Both $s$ and $d$ grow by $k$. On a positive at position $j$ advance by $j$ through that one. Now $s$ becomes $s+2j-k\ge L+2-b$ and $d=1$.
3. Otherwise take a complete two-level batch if $s=L$ and a complete three-level batch if $s>L$. Ask all one-child cylinders within those levels. These cost three and seven queries, respectively, and change $s$ by $+1$ and $-1$. The increase in $d$ is at most three. Check the entire batch against the proposed local word.

Reject inconsistent responses at once, counting all questions already issued. On the final consistent transcript the verifying batch fits since $d\le s$. Thus at most $2M$ questions are ever spent on the block. Each tentative path represented before rejection agrees with some possible word, so the same bound holds on a rejecting batch.

### Counting batches

Every positive chain resets $d$ to one. Before the next chain $d>L-4$ is necessary. These positive chains number $X=O(1+M/L)$. Negative chains number at most $1+M/b$. Single questions contribute at most $L+bX+2$ since only a positive chain can push $s$ below $L$ after initialization. For the numbers $N_2,N_3$ of complete batches,
$$
 N_2\le N_3+X+1.
$$
Between consecutive complete two-level batches $s$ has to come down again. That requires a three-level batch or a positive chain. Since $2N_2+3N_3\le M$ there are at most $2M/5+(X+1)/5$ complete batches. Including verification the total is at most $2M/5+O(b^2)$.

## Recovery after a rejection

Take $b=\lfloor h^{1/4}\rfloor$ for sufficiently large $h$. Process blocks while at least $3M$ prefix letters remain at the start of the next one.

* If none reject, the remaining fewer than $3M$ letters use the [LV paired rule](campaign55_treebatch.md#the-family), including the suffix. This costs at most twice the remaining length plus seven and $O(M)$ further batches.
* If a block rejects, let $u\ge3M$ be the unfinished prefix length **including this whole block**. No further error is possible. Reread from its beginning. Use ordinary single questions for $3M$ letters, then alternating complete two- and three-level batches for groups of five, then singles for the final at most four. The $u-3M$ part costs at most $2(u-3M)$ questions and $2(u-3M)/5+O(1)$ batches. Even including the wasted $2M$, the total from this block is at most $2u-M$ prefix questions. Read the four suffix coordinates once in a batch.

All accepted earlier blocks used at most their own allowance. Their total overhead is $O((h/M)b^2)=O(h^{3/4})$. Rejection or final paired processing adds $O(M)$, proving the upper bound. The reserve of unfinished letters is essential. A rejection at the very last block could cost more than the remaining budget to resolve.

## Finite checks and transfer

The cut recursion keeps the root rank and total cuts up through height twelve. The tests also try arbitrary cylinder sets, including forbidden left cylinders, on all full trees through height three. The block recursion separately tracks worst questions and rounds on all tentative paths, with a verification batch. At $M=125,L=29,b=5$ this gives 250 questions and at most 79 batches. Small controls with $L=4,b=2$ deliberately exercise chains at short lengths. At eight letters all 256 honest scripts verify. All 2,750 flips and all 2,750 invalid replies trigger rejection. A rejected script then uses the truthful recovery rule. The individual read cap is exact, while finite optimal batch counts beyond the LV examples remain open.

The last-positive certificate exploits the original prefix relation. In [noisy equality inspection](campaign55_inspectionword.md), a yes can similarly collapse a long history but only isolates one marker. The cut lemma still applies if the inspection family consists of individual leaves on a binary tree. It fails as a description of arbitrary Boolean [neighborhood tests](campaign56_firstballs.md), whose two-bit batch could test two independent transverse partitions without revealing any of the prescribed cylinder edges.
