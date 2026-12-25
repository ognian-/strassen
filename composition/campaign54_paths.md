# Paid stopping with parity questions at every length

[Price formula and independent bound](fiftyfour/pathprices.py) · [Thirteen lengths](../artifacts/campaign54/pathprices.json) · [Four-bit transcripts](fiftyfour/paritytree.py) · [Terminal probability certificates](../artifacts/campaign54/paritytree.json)

Keep [LIII's decisions](campaign53_information.md#paid-stopping-with-one-adversarial-error). Each of $n\ge1$ independent bits chooses between two opposed actions with unit loss for an incorrect decision. The third action is dominated. Abstention costs $c$ per bit. A private terminal coin is allowed after the hostile answer. Put $a=\min(c,1/2)$. There is one stop fee $s$ if any bits are unresolved. Every query is a binary parity, chosen deterministically from the public transcript. A protected answer costs $p$. An ordinary answer costs $u$, and at most one ordinary answer is flipped or erased. Prices are nonnegative. Minimize worst charge plus expected loss.

## Formula

Let $B$ be the least integer with $2^B\ge n+B+1$. The baseline is

$$V_0=\min(np,(n+B)u,na+s,nu+1+s).$$

For each $1\le m<b<B$ put

$$K=2^b-2^{b-m}-m,\qquad Q(t)=\min(tp,ta+s).$$

Then the **exact** bill is

$$\boxed{V=\min\left(V_0,\ \min_{m,b}\max\big((n+b)u,(K+m)u+Q(n-K)\big)\right).}$$

The first price in the maximum is paid on a disagreement. On agreement one can finish with protection or pay to stop. The expression for four decisions is simply

$$\min(4p,7u,4a+s,4u+1+s).$$

The only lengths for which the baseline always suffices are **1, 3 and 4**. At five, use $u=1/12,p=2/12,a=1/12,s=1$. The baseline costs $9/12$. Ask three individual questions and one parity. On agreement protect the last two. On disagreement locate one of four errors in two questions and ask both remaining bits ordinarily. Both branches cost $8/12$. With $p=3/12,a=2/12,s=0$ the same prices result using abstention on agreement.

## The upper bound

Protection, the [exact transmission construction](campaign53_information.md#paid-stopping-with-one-adversarial-error), immediate stopping and asking each bit once give the four baseline terms. For the other prices split $K$ bits into $m$ ordered groups of lengths $2^{b-i}-1$ for $1\le i\le m$. Ask each group individually followed by its parity. On agreement all its bits are correct. Stop checking as soon as the first disagreement appears. Exactly one error occurred in this group or its parity. Binary questions on subsets of the group locate it in $b-i$ ordinary answers, including the possibility of no data error. A flagged erasure can be handled by the same budget, or by rereading. All later bits are then safe at the ordinary price. The total is at most $n+i+(b-i)$ ordinary answers. If no disagreement occurs buy $Q(n-K)$. Here $K<n$ since $b<B$ and $2^{b-m}\ge b-m+1$.

## How much information is still missing?

Follow any transcript of an adaptive tree. Stack its actual parity rows. The kernel has dimension $d$. Every possible input belongs to a coset of this kernel. On a transcript consistent with no flip the base coset has all answers correct. Each still possible flip adds a separate coset, indexed by a unit vector in the image of the row matrix. Hence if there are $e$ possible flips their shifts are independent modulo the kernel. On an inconsistent transcript only spent errors survive. Their positions likewise give affinely independent cosets, since the corresponding unit vectors are affinely independent. After a flagged erasure there is just the kernel ambiguity of the remaining equations.

**Partial-information bound.** For $l+1$ such cosets with common kernel dimension $d$, even randomized terminal decisions cost at least

$$d a+\min(l a,1)+s[d+l>0].$$

Indeed let $t\ge d$ be the number of coordinates touched by the kernel. Take uniform conditional input within each coset. Each of these coordinates costs at least $a$ whatever the mixture of cosets. On the other coordinates the projected representatives have affine rank $r\ge d+l-t$. Choose $r$ pivot bits and $r+1$ independent projected points. For $r=1$ balance the pair. For $r=2$ a triangle contains an opposite pair. For $r\ge3$ each column has at most one point alone on its side. Delete a point which is never alone, possible because there are only $r$ columns. On the uniform distribution on the remaining $r$ points each bit costs at least $\min(a,1/r)$. Thus the total excluding $s$ is at least $ta+\min(ra,1)$, which implies the claim. A free cube with a star of $l$ single flips on separate bits attains the bound. Projecting to a scalar answer count can miss this distinction between free bits and competing error positions.

## Why the groups exhaust the optimum

If $p\le u$, even a clean path needs at least $n-d$ independent questions and $d$ free bits cost $da$. Complete protection or immediate stopping is optimal. Suppose $p>u$. It suffices to consider trees beating $V_0$ strictly.

If $a\le u$ any unresolved leaf costs at least $(n-d)u+da+s\ge na+s$, so all leaves must resolve. Otherwise a leaf whose partial bound saturates at one already costs at least $nu+1+s$. Every **spent** leaf left unresolved can therefore be finished without increasing cost. Indeed $d$ ordinary questions restore the free bits and $\lceil\log_2(l+1)\rceil\le l$ locate the coset. Independent affine representatives admit arbitrary binary labels by parity rows vanishing on the kernel, with constants corrected publicly. The cost fits $(d+l)a$. This argument also applies to the erasure branch.

Take a truthful path. A fresh row reduces $d$ by one. It preserves all earlier possible flips because both replies are possible on every coset. An ordinary fresh row adds one possible flip. A dependent row predicts the clean reply. Say it separates $j$ possible flips from that reply, and write $P_i=1$ if the row is protected, zero otherwise. Ignore rows separating none. Along the truthful path this check removes $j$ possibilities. On the opposite reply there are $j+1-P_i$ spent cosets, all of dimension $d$ at this point. A tree resolving all of them needs at least $d+\lceil\log_2(j+1-P_i)\rceil$ further binary answers in the worst case by counting.

Set $k_i=j-P_i$. A protected check removing just one flip has $k_i=0$. Count it as one protection but drop it from the check list, which can only lower the bound. Number the remaining $m$ checks in order. With $k=\sum_i k_i$, let $H$ count fresh protections and **all** protected checks. At the final clean leaf let $D=d+e$. Counting ordinary fresh rows gives

$$n=k+H+D.$$

The path costs at least $(k+m)u+Hp+Da+s[D>0]$, hence at least $(k+m)u+Q(n-k)$. This drops the payments for fresh raw rows left ambiguous and possibly other redundant charges. The terminal term follows from the unsaturated bound or exact completion. At check $i$ there have been $n-d$ fresh rows so far. The discrepancy branch therefore costs at least

$$(n+i+\lceil\log_2(k_i+1)\rceil)u.$$

When $m=0$ the clean bound alone gives a baseline term. Otherwise put $b=\max_i(i+\lceil\log_2(k_i+1)\rceil)$. Necessarily $m<b<B$ and $k_i\le 2^{b-i}-1$, so $k\le K$. If the reserve uses $p$ or $a\ge u$, replacing $k$ by $K$ only decreases the corresponding lower bound. For $a<u$ the stopping term already loses to immediate stopping. This proves the formula including ties and zero fees.

## When does branch-dependent payment matter?

For some improvement with a given $m,b$, the reserve price per bit, $x=p$ or $x=a$, must satisfy $K(x-u)>mu$ by comparison to its own baseline. Beating the ordinary exact price requires $(n-K)(x-u)<(B-m)u$. Thus $n< BK/m$. Conversely if this holds take $u>0$, $p=(1+B/n)u$ and a sufficiently large stop fee. Both terms strictly beat the baseline. The largest $K/m$ uses $m=1,b=B-1$ since the summands decrease. The criterion is $n<B(2^{B-2}-1)$. For $B=2,3$ this admits only two decisions. For $B\ge4$ even the largest $n=2^B-1-B$ passes, since $(B-4)2^{B-2}+1>0$. At eleven the grid misses a real improvement. In twelfths $(u,p,c,s)=(11,15,6,165)$ gives 164 against 165.

## Checks

The direct four-decision game uses all fifteen parities with either fee and keeps the actual survivors for both error budgets. Translations and permutations give 302 states and 4,217 distinct choices after removing self-loops. For each of 81 terminal sets at six abstention prices solve the finite game on all $3^4$ pure decisions. Rational probability vectors on both sides certify the values by direct inequalities. The archive stores these witnesses, which can vary with the LP implementation. All exact recovery caps with zero through four protected answers agree with the transmission bound. Across the 1,764 old settings parity beats individual questions 434 times and never beats the best separately reserved caps.

A second calculation uses only $(d,e)$ on clean transcripts and $(d,l+1)$ on spent ones. Use the partial lower bound for stopping, allow all dependent splits and fresh questions, and let spent states continue or stop after each reply. A spent split is optimized by balancing its cosets by monotonicity. This relaxation agrees with the formula at all 22,932 prices through length thirteen. The proof covers continuous prices. This analysis uses parity rows and deterministic public queries. The independent-shift property would need a new argument for nonlinear Boolean questions.
