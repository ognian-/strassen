# LV · A decision on two spectrum displays

The [frozen test](fiftyfive/polechoice_plan.md) asks which display is larger, using **two leading digits each** of the pole coefficient $S_{2,2}$ and ordinary length $H_{12}$, ties to the length. It takes four bits in the worst case, even with adaptation and all 38 registers available. The best expected service for uniform lists takes $31444/12376$ bits, about 2.54. A **single register** needs 17 bits, already more than a direct address of the whole list.

Follow [LIV's tariff](campaign54_polebits.md) exactly on all 12,376 sorted six-entry lists with repetitions from 1 to 12. Subtract the public minimum per instrument and divide by the least power of two strictly above the spread. Use exact leading binary digits, terminating dyadics in zeros. Every visit buys the next digit even if implied. Both parties infer the next register from the transcript. Charge the policy separately. These comparisons concern the public displays, since comparing the raw pole and length as dimensionally equal quantities would have no such interpretation.

## Fixed and fitted questions

The two-digit decision has 64 positive answers. The only cheapest fixed allocations are two digits of each requested display, with $S_{1,0}$ interchangeable with $H_{12}$. The cheapest single cuts are on $S_{2,2},S_{3,2},S_{4,2},S_{5,0}$. Reading $S_{2,2}$ until it recovers the *entire list* would need 26 bits. Over all registers the [full list](campaign54_polebits.md) costs 24 fixed, 18 adaptive in worst case and 14 by direct rank. If the sender sees the list and may just announce the decision, one bit suffices.

Fix the worst-case digit budget at four. Let $t$ be the probability of answer one, uniform within each answer class and with exact decisions required on **both** classes even at the endpoints. Write $(x,y,z)$ for the sums of depths on all negative and all positive lists respectively, and the number of bits for the policy. There are exactly two nondominated triples.

| First visit | $x$ | $y$ | $z$ |
|---|---:|---:|---:|
| $S_{2,2}$ | 31,292 | 152 | 47 |
| $H_{12}$ | 40,262 | 152 | 38 |

The expected digit price is $(1-t)x/12312+ty/64$. So the fitted policy is stable for every interior prior if already installed. On $N$ records the first row wins including storage exactly when $N(1-t)8970>9\cdot12312$, ties at equality. Even when the fixed four-bit comparison rule is public for free, the first policy recovers its 47 installation bits at **33** uniformly drawn lists in expectation. With only one digit per operand the direct two-bit test is again sharp for worst-case adaptive and fixed queries, a single register takes at least five, and the expected optimum has triple $(12328,104,20)$ on classes $(12324,52)$.

## A switch even with free installation

In a subsequent control, ask whether the two-bit length display is **strictly** larger than the two-bit pole, giving a tie to the pole instead. Vary the length from $H_2$ through $H_{12}$. With the same four-bit ceiling, only lengths 2 and 3 have an interior switch in the expected optimum without storage. The respective priors are $61770/62023$ and $61660/61891$. The first case has 22 negatives and 12,354 positives. Its only nondominated triples are

| First visit | $x$ | $y$ | $z$ |
|---|---:|---:|---:|
| $H_2$ | 62 | 25,419 | 56 |
| $S_{2,2}$ | 72 | 25,396 | 47 |

For the first policy to repay its additional installation the exact criterion is
\[
N\left((1-t)\frac{10}{22}-t\frac{23}{12354}\right)>9.
\]
At equal class weights it wins for 100 lists and loses for 20. Under uniform **lists** the second policy wins for every positive batch size. The fixed four-bit answer uses $H_2$ and $S_{2,2}$ equally. A single cut requires 18 bits.

This gives the reverse test for [digit coding](campaign54_sender.md). The decision classes and the pair separations stay fixed. A change of prior alone can switch the first reading. Holding the prior fixed while charging policy storage can reverse it again. The original decision is a control for which the first switch disappears. The [Fox sign comparison](campaign55_twin.md) has the analogous prior dependence even though minimax disclosure there is worthless.

## Exact checks

[Build](fiftyfive/polechoice.py) all 52 proven leading digits again with the same integer logarithm enclosures. Opposite answers adjacent in a sorted register witness the longest shared prefix between opposite classes. A null cut in the [archive](../artifacts/campaign55/polechoice.json) means unresolved through 52 digits. For fixed purchases enumerate nondecreasing register sequences, retaining only groups still mixing answers. Since buying the two requested operands directly is feasible, this covers every cheaper allocation.

For fitted policies remember the surviving lists in both classes and how many digits have been paid on each instrument. Try all 38 next digits, recurse on the two partitions, and add their triples, charging the current counts and seven storage bits for the node. A leaf takes two storage bits. Drop a triple if another is at most as costly on every coordinate. These operations preserve every optimum for nonnegative weights by induction. At the root, remove storage cost to form the lower convex envelope of depth sums for the prior sweep. The installed policy code is preorder, leaf flag 0 followed by the answer, branch flag 1 followed by a six-bit register index and the two subtrees in zero-first order. The [saved words](../artifacts/campaign55/polechoice.json) for the frozen decisions and $H_2$ are parsed and applied to every list. The code defines a specific tariff, with no claim of shortest possible program. Average-optimal questions with a looser worst-case ceiling remain open.

Replay with `python -B -m composition.campaign55 polechoice` and `python -B -m unittest test_composition55_polechoice`.
