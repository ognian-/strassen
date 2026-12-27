# Campaign LIV · How many paths can one word of distances hide?

[Moving centres](campaign54_flows.md) · [Path counter](fiftyfour/pathfront.py) · [Coordinatewise reduction](fiftyfour/pathfront.cpp) · [All levels and witnesses](../artifacts/campaign54/pathfront.json)

**In a square spiral on $n$ sites the largest ambiguity of an ordered path, allowing arbitrary length, has logarithm asymptotic to $\tfrac12\sqrt n\log n$.** A fixed finite board therefore has a ceiling. Permitting a backward jump at regular intervals changes the growth in word length altogether.

Start at label 1. Visit a nondecreasing sequence of labels, reading at each step only the distance between the two sites in the *original* embedding. Repeats cause zero readings and are then forced. The output must specify the label sequence. This is a question about geometric words. The numerical dictionary remains the [finite three-entry book](campaign54_bytebook.md).

## The extremum on 32 sites

Each row gives the worst list over *all* lengths and positive radius words, including the empty word. In the first column the word can use only unit distances. The next column permits any distances. In the fourth column the first label is unobserved, with the remaining steps nondecreasing. In the fifth, that first label is reached by an unrestricted jump of known radius from a known previous label. Take the worst previous label.

| Board | Unit from 1 | Any from 1 | First label free | Previous and radius public |
| --- | ---: | ---: | ---: | ---: |
| Square | 1,488 | 3,422 | 6,334 | 5,785 |
| Reverse square | 716 | 2,493 | 6,334 | 6,334 |
| Five-bit reversal | 74 | 1,110 | 1,700 | 1,301 |
| Marked integers from 1 | 4 | 4,032 | 10,240 | 10,240 |
| Marked integers from 2 | 9 | 1,344 | 2,304 | 2,304 |
| Hexagonal | 276 | 2,057 | 3,661 | 3,046 |
| Triangular | 64 | 157 | 384 | 224 |

For example the square winner from 1 reads $(1,1,2,3,4,5)$. The worst public incoming jump is of radius one from label 4 followed by those same six readings. Reversing the square order changes the answer from a specified start. It preserves the extremum with a free first label for **every** board size. Reverse the path, replace each label by its reverse position and reverse the radius word. This is a bijection. In linear coordinates every nonnegative difference determines the next label from a known start.

For positive $r$ form the strictly upper triangular matrix $T_r$ whose $(i,j)$ entry is one precisely for a forward step of distance $r$. Write $A_r$ for the unrestricted relation and $A_0=I$. The vector for a future word $w$ counts its lifts from every current position,
$$
             v(\varnothing)=\mathbf1,\qquad v(rw)=T_r v(w).
$$
The three free-radius objectives are its first entry, its sum and the largest entry of any $A_rv$. Each is monotone in the vector. At a fixed length retain the coordinatewise maximal vectors, with one witnessing word per vector. Every prepended operation is nonnegative, so discarding a dominated vector cannot reduce any of these maxima at any later length. This argument would not by itself justify dropping that vector in a *ratio* of two list prices.

After 31 positive steps a further one is impossible. Each component at depth $k$ is at most $\binom{31}k$, since a choice of increasing subsequence uniquely orders its positions. The [calculation](fiftyfour/_pathfront.py) uses 64-bit integers. It keeps 14,326 vectors over all depths on the square and 32,528 on its reversal. Each winning word is recounted directly without pruning. A slower exploratory calculation stopped its reverse-board pass at 4,264 vectors on layer 13. The compiled check completed all layers on all seven boards.

## A sharp leading term on growing squares

Let $M(n)$ denote the largest list from label 1 over the prefix of $n$ square spiral sites with the maximum-coordinate metric. Put $n_R=(2R+1)^2$. We prove
$$
          \log M(n_R)=2R\log R+O(R),\qquad
          \lim_{n\to\infty}\frac{\log M(n)}{\sqrt n\log n}=\frac12 .
$$
The base of the logarithm is the same throughout. Zero steps can be erased and restored from their locations in the public word.

**Lower bound.** Take distances $1,2,\ldots,2R$. On each ring $r$ choose **independently** any position along its top side and any along its bottom side, including both endpoints. All chosen top positions precede all chosen bottom positions on that ring. From the preceding bottom to the new top the vertical gap is $2r-1$. From top to bottom it is $2r$. Horizontal changes cannot exceed these gaps. Consequently
$$
                       M(n_R)\ \ge\ \prod_{r=1}^R(2r+1)^2 .
$$
The logarithm of this product is $2R\log R+O(R)$ by summing $\log r$.

**Upper bound.** The square path through $n_R$ consists of $4R+1$ runs of lengths $1,1,2,2,\ldots,2R,2R,2R$, the last eastward run being truncated. Assign each site to the run which reached it. Its position on that run is the number of steps from the start, between one and the run length. Include the origin at position zero of the first run. Write $L=2R+1$. There are at most $L$ positions assigned to any run.

Fix the subsequence of runs containing visits, including the initial position. A jump can skip several runs. For any remaining run list define $f(p,W)$ to be the number of continuations from position $p$ on its first run reading the positive word $W$, visiting exactly the specified runs. Use
$$
       M_f=\max_{p,W} f(p,W),\qquad
       S_f=\max_W\sum_p f(p,W),\qquad
       \|f\|_*=\max(M_f,S_f/\sqrt L).
$$
On just the last run every step is forced by its length, so $\|f\|_*\le\sqrt L$. We show that prepending one visited run at run-index gap $s$ costs at most $4L^{s/2}$ in this norm. Write $M,S$ for the bounds on the later list and $M',S'$ for the enlarged one.

Let the earlier run have length $a$ and the crossing jump be the $j$-th distance $d_j$ in $W$. Write $D_i=\sum_{h\le i}d_h$ and $D_0=0$. Before the jump we are at $p+D_{j-1}\le a$. In particular $j\le L$. Let $y$ be the new position. Once $j,y$ are fixed the rest is counted by the later function at $y$ and the tail of $W$.

* **Gap one.** The distance is $\max(a-p-D_{j-1},y)$. If $D_j=a-p$, any $y\le d_j$ that fits may work. If $D_j>a-p$, $y=d_j$ is forced. For one $p$ there is at most one jump index of each kind. Thus $M'\le S+M$. For a fixed $W$, each equality index $j$ specifies a unique $p$, and the sum of those $d_j$ is at most $a$. The strict cases contribute at most one per $p$. Hence $S'\le2LM$. This is where keeping the summed bound improves the exponent.
* **Gap two.** The parallel lines have separation equal to the intervening run length, which is at least $a$. The first step at least that long has to be the crossing, unless it reaches the end exactly and the very next step crosses. Thus $M'\le2S$ and $S'\le2LS$.
* **Gap three.** The lines are perpendicular again. The crude bound gives $M'\le LS$. For fixed $j$, the distance $d_j$ must be attained on one of the two axes. On the first run's axis this determines at most two values of $p$ for any $y$, since the other run's coordinate on that axis is constant. On the transverse axis there are at most two $y$ for any $p$. Thus at most $4L$ pairs per $j$ and $S'\le4L^2M$.
* **Larger gaps.** There are at most $L$ choices for $j$ and at most $L$ possible $p$. This gives $M'\le LS$, $S'\le L^2 S$.

In every case $\max(M',S'/\sqrt L)\le4L^{s/2}\max(M,S/\sqrt L)$. The gaps sum to at most $4R$ and there are at most $2^{4R}$ choices of the visited runs. We obtain the upper bound $2^{4R}4^{4R}L^{2R+1/2}$. Monotonicity between consecutive full squares proves the limit.

## What changes for absolute rings

Even on the fixed 32-site board there is no corresponding ceiling for the absolute ring alone. Give the previous label 8 and require $k$ further labels on ring one, in nondecreasing order. They are $8^a9^{k-a}$ in word notation, for $0\le a\le k$. The list has $k+1$ elements. Each adjacent pair of cut positions differs at just one label. A fixed set of individual address digits must touch every position, and one distinguishing bit per position suffices. Adaptive disclosure is ordinary binary search on the cut, costing $\lceil\log_2(k+1)\rceil$ calls. The same sensors can be used, but only the adaptive schedule gets that number of calls. On such lists every local zero already announces a repeat. Thus the difference in memory comes from the observation as well as the geometry.
