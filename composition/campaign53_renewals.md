# Campaign LIII · Which edit breaks the six-mark bound?

[Plan](campaign53_plan.md) · [LII control](../artifacts/campaign52/marks.json) · [Exact prices](../artifacts/campaign53/marks.json) · [Same answer sets](../artifacts/campaign53/unchanged.json)

One local change suffices. On the inherited height-18 tree, follow count answers $(0,1)$. The queried mask is 386, the entering warm mask is zero and the outgoing warm mask is 2. Change just that last 2 to 0. Pay for the requested slot on this read. Reacquire cold on the next read. The marked renewal at $(0,1,1)$ disappears and the worst bill stays 18. The stored instruction changes from 1546 to 1544, one bit. This is minimal both in exceptional nodes and in edited instruction bits.

A different *single* change can do substantially more when the questions themselves can change. One waiver of a compulsory digit leaves **one** mark in the entire tree. Two waivers suffice for zero. LII's lower bound for arbitrary exchanges of the old reset retentions therefore depends on which observations define the branches.

## Physical rules and edits

Use game 14 with 162 candidates, four count questions, the delayed first reset, quota three, zero double-slot rent and one-reset certificates. The initial warm and certificate masks are 1 and 0. A count must separate at least two answers. Use only currently varying positions except for the compulsory second digit, which can be prefetched. The first two questions have disjoint masks. Subsequently an overlap with the accumulated mask resets it to the new mask. A disjoint read adds its positions. The quota counts requests for the second digit. If the remaining quota equals the remaining number of questions, the current question must include it. An early legal terminal need not extend the path. On reaching a disclosure state, both revealed cases must be served, without consuming another question. At every leaf the whole surviving set must admit a common action in the relevant game.

For request $x$, let $n$ denote the two distinguished digit flags in it, $w,c$ the incoming warm and certified flags, and $k$ the kept flags. The old rule requires $k\subseteq w\cup n$ and $k\ne\varnothing$ when $n\ne\varnothing$. Keep all these conditions except for enabled instances of the following edits.

* **Release (1)** allows $k=0$ on a read with $n\ne0$, charging one exception and billing the slot during use.
* **Waiver (2)** allows omitting the compulsory digit when due, charging one exception and discharging one unit of quota. The answer is the count actually read.
* **Preload (4)** allows $k$ to contain a flag outside $w\cup n$. Charge an exception and a cold acquisition for each such flag.

On a reset the marked set is $M=(n\cup k)\cap(w\setminus c)$. The next certificate is $k\cap(w\setminus c)$. Without a reset the marked set is empty and the next certificate is $k\cap c$. For $u$ exceptions and a common nonnegative surcharge $f$, the path increment is
\[
 |x|+[n\cup k\ne\varnothing]+|(n\cup k)\setminus w|+|M|+uf.
\]
Here $|x|$ counts selected positions. This agrees with the inherited price on all old legal transitions. The path allowance is 18 throughout. Counts of marks and of exceptions are summed across *all* reachable nodes. A mark shared above a branch counts once.

## Three different freedoms

First freeze all original questions and groups while reoptimizing every retention. There are 27 question nodes. At zero surcharge the columns give the minimum total exception count under each upper bound on marks. A dash denotes impossibility.

| Permitted | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Original | – | – | – | – | – | – | 0 |
| Release | 6 | 5 | 4 | 3 | 2 | 1 | 0 |
| Waiver | – | – | – | – | – | – | 0 |
| Preload | – | – | – | – | 2 | 1 | 0 |
| All | 6 | 5 | 4 | 3 | 2 | 1 | 0 |

The fixed masks already request every due digit. With release alone any positive surcharge leaves at least four marks. Up to and including three, two releases achieve four marks and one achieves five. Above three nothing is saved. The corresponding preload threshold is two. On the fixed tree there are 22,599 retention assignments with five marks and a single release at zero surcharge.

Second, preserve exactly the subsets of candidates arriving at the original children. The [partition-preserving search](fiftythree/unchanged.py) tests all 1,023 nonempty masks per node against these sets. Reorder children according to the actual answer values and recompute every overlap downstream. Across 27 nodes there are 143 mask choices, including the originals, 16 single-bit alternatives, of which 14 delete the second digit. Minimize exceptions, then changed question bits, then changed retention bits. Each change is measured at the original candidate subset.

At $(0,1)$ the change from $(386,2)$ to $(130,0)$ deletes one request bit and one retention bit. It saves one mark with one waiver. With only such deletions allowed, three marks are possible at zero surcharge with four waivers. With every equivalent question allowed, three marks take three waivers, and zero marks take seven waivers, 25 changed query bits and seven changed retention bits. A single waiver still leaves five. Thus the improvement down to one mark needs a different partition somewhere. The partition panel uses integer fees zero through eight, stopping on each policy when no improvement remains.

Third, allow every legal question tree. At zero surcharge the new optimum is as follows.

| Permitted | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Original | – | – | – | – | – | – | 0 |
| Release | 5 | 4 | 3 | 2 | 2 | 1 | 0 |
| Preload | – | – | – | 3 | 2 | 1 | 0 |
| Waiver | 2 | 1 | 1 | 1 | 1 | 1 | 0 |

A two-waiver example asks mask 532 first and omits the second digit on masks 2 and 129 after answers 1 and 2. Its worst price before surcharge is 17. The one-waiver example starts with 772, waiving at $(2,1)$ on mask 648. The trees are in the first interval of the corresponding mode in the archive. They are replayed as complete preorder words. A positive instruction encodes $4x+k$, zero a valid terminal and $-2$ the two continuations after disclosure.

## Exact continuous price

Enabling the waiver makes the other two edits redundant **in this optimization for this game**, at every common surcharge. With release and preload alone, release attains their joint minimum everywhere. The following table covers waiver alone and all three mixtures containing it. Each row begins just above the previous endpoint and includes its own endpoint. The first row includes zero.

| Upper endpoint | 0 marks | 1 | 2 | 3 | 4 | 5 | 6 |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 2 | 1 | 1 | 1 | 1 | 1 | 0 |
| $3/2$ | 3 | 2 | 2 | 2 | 2 | 1 | 0 |
| 2 | 4 | 3 | 2 | 2 | 2 | 1 | 0 |
| 3 | 5 | 4 | 3 | 3 | 2 | 1 | 0 |
| $10/3$ | 6 | 5 | 4 | 3 | 2 | 1 | 0 |
| $11/3$ | 8 | 7 | 5 | 3 | 2 | 1 | 0 |
| 5 | – | – | 5 | 3 | 2 | 1 | 0 |
| 6 | – | – | 6 | 3 | 2 | 1 | 0 |
| 7 | – | – | – | – | 2 | 1 | 0 |
| unbounded | – | – | – | – | – | – | 0 |

With release alone, zero through two marks disappear at every positive surcharge. Three marks require three releases up to one and four up to two, then become impossible. Four or five marks remain attainable with two releases or one through fee four. With preload alone, three marks need three changes at zero and four through fee one. Four or five marks remain attainable with two preloads or one through fee three. Beyond the stated thresholds only the six-mark control survives.

## Proof by finite recursion

The [global solver](fiftythree/renewals.cpp) retains the full candidate set, disclosure stage, remaining depth and quota, accumulated used positions, heat, certificate and remaining path allowance. At each state keep a vector indexed by total mark allowance zero through six. A legal leaf costs zero for every entry. At a question subtract its own physical charge from the path allowance **for each** child. Add its marks and exceptions once, convolving the child exception vectors by minimum over splits of the remaining mark budget. The disclosure step has two children and no direct cost. The minimum over all choices gives exactly the desired vector by induction on remaining questions and the single possible disclosure. The [fixed-tree calculation](fiftythree/_warm.py) implements the corresponding convolution with exact multiplicities.

For the last question, keeping exactly the needed flags is weakly cheapest. There is no further use of any off-request flags. Pairwise contradictions eliminate some candidate masks, then the code tests whole answer sets on every survivor, including both disclosed games when appropriate. For the penultimate question take the largest final-read floor over all its answer sets before paying positive thermal charges. This bound ignores the quota and warmth and is used only to prune. The implementations before and after this filtering agree on the baseline and release controls. Separately, the Python verifier reconstructs every stored tree directly from the 162 raw observations and terminal sets.

For the continuum, any path has at most four reads and at most three changes per read. Its intercept is integral and its slope in the surcharge is between zero and twelve. Every finite feasibility endpoint therefore belongs to $\{p/q:0\le p\le18,\ 1\le q\le12\}$. Feasibility is closed at equality. The [driver](fiftythree/marks.py) scales the allowance by the denominator, solves on this exact grid and skips a gap only when monotone endpoint vectors agree. The evidence includes the tested grid and the attaining paths at the right endpoints. A surcharge above 18 bans all exceptional transitions. This argument explains how three different fractional endpoints can be certified without floating-point sampling.

The comparison with [readiness](campaign53_readiness.md) cuts both ways. A changed Boolean signal may be cheap to update when it is a function of public gate labels. A change to a query that preserves every original answer group can still alter which labels collide at the next reset. Sufficiency for the terminal task, for future queries and for maintaining a resource bound are three separate checks.
