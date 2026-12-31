# Why all twenty polarizations stop at twelve

[Guide](campaign60_calibrations.md) · [Prediction log](sixty/calibrations.md) · [Exact calculation](sixty/calibrationspolar.py) · [Products and projections](../artifacts/campaign60/calibrationspolar.json) · [Tests](../test_composition60_calibrationswires.py)

## One retained side suffices for an obstruction

Keep the [installed recursive 49](context/harmonics/recursive.md) and ask for the 16 readings of the inner quarter turn. Write $M$ for the seven old local products, $K$ for their span together with the four independent inner inserted readings, and $W\subset M$ for ordinary outputs. The completed separated address space $M\otimes K$ has dimension 77. All 16 target forms are in that space. Each of the [twenty banks](campaign59_polar.md) first installs 21 further products on the old outer addresses. Their span together with the old 49 gives exactly twelve target combinations. Four more are still requested on a missing inner mark.

Index the left input coordinates by outer row and contraction, inner row and contraction, written $(i,k,h,r)$. On the right use $(k,i,r,h)$ with outer column $i$, inner column $h$. Inside the real sixteen-dimensional spaces of linear forms take
\[
  L=\left\langle \sum_k X_{ik,kr}: i,r=0,1\right\rangle,\qquad
  R=\left\langle \sum_k Y_{ki,rk}: i,r=0,1\right\rangle .
\]
Allow **every** product with left form in $L$, including arbitrary right forms. These span $P=L\otimes\mathbb R^{16}$. The 120 physical purchases across the twenty banks all belong to $P$. The right version is $Q=\mathbb R^{16}\otimes R$. We obtain the following intersection dimensions over the reals by exact rational elimination.

| Address space | With $P$ | With $Q$ | With $P+Q$ |
|---|---:|---:|---:|
| $M\otimes M$ | 0 | 0 | 3 |
| $M\otimes K$ | 0 | 0 | 6 |
| $M\otimes\mathbb R^{16}$ | 0 | 0 | 12 |

For instance $P,Q$ each have dimension 64 and their sum 112. Take the 112 independent outer-address products with arbitrary inner entries, append either 64, then append both. The ranks are 176,176,212. Thus even if arbitrary inner coefficient forms are free on an arbitrary subset of outer addresses, no amount of additional purchases from $P$ can buy a new simultaneous output. In particular **all subsets, all orders, all mixtures of the twenty banks and all phases** fail on their own. The projected four-coordinate recoveries in the earlier experiment remain valid. They cannot transfer to the actual billing rule.

## What mixing the two sides buys

Now a purchase is one real product from either family. Quotient the six-dimensional intersection $J=(P+Q)\cap(M\otimes K)$ by the three already installed dimensions. For each of the five physical inner marks, allow arbitrary such purchases after the first 21 products. Prices count additional products beyond those 21.

| Missing mark in row-major order | Maximum complete readings | First 13th | First 14th | First 15th |
|---|---:|---:|---:|---:|
| $(1,0,0,1)$ | 12 | — | — | — |
| $(1,0,0,-1)$ | 15 | 4 | 8 | 12 |
| $(0,1,1,0)$ | 14 | 4 | 8 | — |
| $(1,1,0,2)$ | 12 | — | — | — |
| $(2,0,1,1)$ | 12 | — | — | — |

In particular the first estimate of six for a useful purchase can be improved to four. This is a genuine change in the earlier space of legal products. The numbers count the dimension of target combinations available at once, with all old products retained.

### Checking membership and attainment

Use the original address order. Project a basis of $M\otimes K$ modulo $P+Q$, retaining the original 256 coordinates alongside. Row reduction on the projected coordinates leaves six rows in the kernel. Echelonize the original coordinates of these six in outer-bilinear-index then inner-bilinear-index order, normalizing each leading coefficient to one. The verifier retains the exact basis generated in this order by incremental elimination with the old seven first on each address. The [archive](../artifacts/campaign60/calibrationspolar.json) encodes these as lists of four products each. Call the coordinates $(a,b,c,d,e,f)$. The three odd-numbered basis vectors with coordinates $a,c,e$ are already in the 49. The others $b,d,f$ are independent modulo them.

At each mark eliminate on the given 49 and 21, then eliminate on these and the requests together. At the second mark $b,d,f$ all lie in the larger space and stay independent modulo the smaller. At the third $b,d$ do so while $f$ is in the smaller. At the other three no combination of the new vectors gives a request modulo the smaller space. These rank checks give both arity limits and attainment, using four products from the archive for each new reading. Each listed product uses one of the two allowed forms. Specifically use the left pivots in $L$ to split off a matrix supported on $L$. The remaining rows belong to $R$. Extract the right pivots, then combine proportional terms in each part. Every listed coefficient is integral. Readout in this experiment uses the real span.

### Why each useful reading costs four even when shared

Read positions from zero. Write $A=a+ib,C=c+id,E=e+if$. Let $u_j$ be the coordinate vector at $j$ in a sixteen-space. Let the following vectors and their partners serve as complex unit vectors on each quotient. Partners are obtained by shifting every index up by one on the left, by two on the right. All six real vectors on each side are independent modulo that side's four-space.

| | Left modulo $L$ | Right modulo $R$ |
|---|---|---|
| $A$ | $u_{12}-u_{14}$ | $u_1-u_9$ |
| $C$ | $-u_2-u_6$ | $-u_{12}-u_{13}$ |
| $E$ | $-u_6+u_{14}$ | $-u_9-u_{13}$ |

A vector in $J$ is a real 16-by-16 matrix. Read columns $0,2,4,6$ after quotienting by $L$, and rows $0,1,8,9$ after quotienting by $R$. By the [projected entries](../artifacts/campaign60/calibrationspolar.json), columns zero and four and rows zero and eight respectively are
\[
  (\bar A,0,\bar E),\quad (0,\bar C,\bar E),
  \qquad (0,C,E),\quad (A,0,-E).
\]
Each has its multiple by $i$ alongside. Thus for any common family of lifts, the number of purchased products from $Q$ is at least twice the complex dimension of the span of the first two vectors across the family. Products from $P$ vanish on this projection. The reverse projection charges just the products from $P$ in the same way. Products belonging to both can be discarded in these two lower bounds.

If $j$ requested directions survive modulo the 49 and 21 then $(b,d,f)$ range over at least $j$ real dimensions. For $j=1$ the two projected spans each have dimension at least one. For $j=2$ some linear combination has two active complex coordinates, giving dimension at least two on each projection. For $j=3$ a complex linear equation on either projected span would force three constant complex multiples of $A,C,E$ to agree up to signs on the whole family. None of the three coordinate functions vanishes identically. A nontrivial equation therefore makes all three proportional over $\mathbb C$, giving at most two real dimensions in $(b,d,f)$. This proves the claimed $4j$ lower bound. It also applies modulo just the old 49.

## Returning the result to the original address tariff

For each mark keep its three installed variants and choose any fourth local product in $K$ completing their inner coordinates modulo $M$. Such variants exist by the [inner list](campaign59_filters.md#the-two-lists). Allow one purchase per outer address for this fourth product. Each purchase then adds the corresponding outer scalar product modulo the old 49 and 21. Over **all** subsets of size $s=0,\ldots,7$, the best additional ordinary output dimensions are
\[
                0,0,1,1,2,2,3,4.
\]
Indeed for a subset $D$ compute $|D|+4-\operatorname{rank}(D\cup W)$ directly. In particular with separated purchases the thirteenth answer arrives at 23. At that price the old phase bank could only certify an exterior cancellation on one order.

Even adding *both* polarizing families to this seven-address menu leaves these best values unchanged through price 28. Any useful sum of polarizing terms must still land in $J$, since every other available form and every request lies in $M\otimes K$. With at most seven purchases it can add at most one dimension modulo the 49 and only after spending four. The remaining zero to three separated purchases supply at most one further direction. This already loses to separated purchases alone. In particular the left/right phenomenon cannot explain a saving on that completion.

This exclusion assumes the prescribed first 21 products and the indicated menu. It does not impose a new lower bound on unrestricted mixed purchases, whose [known additional price](campaign59_cross.md) remains 23 through 28. Try a second independent choice of coupling of the two contraction indices and vary the first 21 too. The reverse test asks whether the number of shared terms can again be read from two projections that charge disjoint purchases.
