# Sending the order of a balanced walk

[Site prices](campaign54_walkfaces.md) · [Failure panels](campaign54_walkmenus.md) · [Traffic comparison](fiftyfour/compression_plan.md#cost-of-sending-a-whole-ordered-reading) · [Computation](fiftyfour/walkbits.py) · [Data](../artifacts/campaign54/walkbits.json)

Even if the receiver has **every directed spatial count**, the worst-case number of bits for restoring the order of $n$ copies each of $E,N,D$ is

$$
 3n\log_2 3-\Theta(\sqrt{n\log n}).
$$

This holds for both based and free loops, with unrestricted indexing and zero error. Thus the savings grow without bound while the saved *fraction* tends to zero. The same side information changes the worst number of installed locations from quadratic to linear when available before installation. Bit traffic and installation can have different leading orders.

This is a deduction on the specified walks. It does not rely on a probabilistic model for the input or assert priority. The finite comparison below charges several actual reading formats.

## Upper bound on the number of indistinguishable histories

Set $L=3n$. Work in nats for this proof. For a fixed directed multiset let $v_x$ be departures from lattice site $x$ and $a_{xi}$ the departures in direction $i$. Arrivals also total $v_x$. Ignore sites with zero visits in products. The based word specifies a local list of exits at each vertex. Reading the lists in order from the origin reconstructs it, so the number $B$ of based words satisfies

$$
 B\le \prod_x M_x,\qquad M_x=\frac{v_x!}{\prod_i a_{xi}!}.
$$

Let $\Delta=L\log3-\log B$. It pays two separate lower bounds.

1. $\Delta\ge c\sum_x\log(1+v_x)$ for an absolute $c>0$. Each $3^{-v_x}M_x$ is a probability bounded by the maximum point mass of a binomial with parameters $v_x,1/3$. The latter is $O(v_x^{-1/2})$ by Stirling's bounds at its mode $\lfloor(v_x+1)/3\rfloor$ and strictly below one at every positive size.
2. $\Delta\ge H=\sum_{xi} a_{xi}\log(3a_{xi}/v_x)$, using zero for an empty term. This is the multinomial bound obtained by sampling exits with probabilities $a_{xi}/v_x$. Reversing the edges preserves $H$, as it depends only on the edge and vertex multiplicities separately.

Write $f(x)=\sqrt{v_x}$ with zero extension. For $p,q\ge0$ the inequality $p\log(p/q)-p+q\ge(\sqrt p-\sqrt q)^2$ follows by applying $u\log u-u+1\ge0$ at $u=\sqrt{p/q}$ and taking limits. Apply it to $a_{xi}$ against $v_x/3$ and again against $v_{x+i}/3$ using the reverse counts. Include even the allowed lattice edges with zero usage. Summing and taking the squared triangle inequality through $\sqrt{a_{xi}}$ gives

$$
 \sum_{x,i}(f(x)-f(x+i))^2 \le 12 H.
$$

Here is the needed planar estimate. For any finitely supported nonnegative $g$, call $A_y$ the total variation on row $y$ and $B_x$ the total variation on column $x$. Then $4g(x,y)^2\le A_y B_x$. Summing and using Cauchy on the at most $2s$ active edges of each orientation gives
$$
 \sum g^2\le s \sum_{x,i=E,N}(g(x)-g(x+i))^2
$$
when $g$ is supported on $s$ sites. The displayed constant allows slack.

Take $h=L^{1/4}$. If at least half the visits are on sites with $v_x<4h$, the first bound already pays $\Omega(L^{3/4})$ by counting sites. Otherwise use $g=(f-\sqrt h)_+$, supported where $v_x>h$. This truncation never increases the edge energy and retains at least $L/8$ squared mass. On its support the two bounds now give
$$
 \Delta\ge \max\{c s\log h,\ L/(96s)\}=\Omega(\sqrt{L\log L}).
$$
This holds for every based class and thus for every free class obtained by forgetting the starting visit.

## A matching family

Place an $m$ by $m$ square of $END$ circuits, one based at every $(i,j)$ with $0\le i,j<m$. Each consumes one move of each type. Choose $m=\lfloor(n/\log n)^{1/4}\rfloor$ for sufficiently large $n$. Define
$$
 d(i,j)=\min(i+1,j+1,m-i,m-j)
$$
inside, zero outside. Assign multiplicities $w$ by rounding $\lambda d^2$ down and distributing the remainder one at a time to the largest fractional parts, with $\lambda=n/\sum d^2$. The sum of squares is $\Theta(m^4)$ by the central half of the square and the maximum. Hence $\lambda=\Theta(\log n)$, all circuits are present, and there are exactly $n$ copies in total. The support is connected and balanced.

At a vertex $x$, the three exit multiplicities are the weights based at $x,x-E,x-E-N$. Their square roots differ pairwise by at most $\sqrt\lambda+2$, since $d$ changes by at most one between any two of these sites, and the rounding error in a square root is at most one. For three counts $a_i$ of sum $v>0$ the log inequality $\log u\le u-1$ gives
$$
 \sum_i a_i\log(3a_i/v)
 \le v^{-1}\sum_{i<j}(a_i-a_j)^2
 \le 2\sum_{i<j}(\sqrt{a_i}-\sqrt{a_j})^2 .
$$
Thus $H=O(m^2\log n)$.

To realize many lists as walks, choose one exit toward the origin at every other vertex along a shortest directed path. Every vertex can reach it because the directed circuits intersect in a connected pattern. Reserve that exit as the last in the local list. This retains at least $1/v_x$ of the lists at each vertex. The [last-exit argument](campaign54_walkfaces.md#attainment-and-the-number-of-extremal-words-at-triangular-sizes) applies even with repeated edges. Every choice produces a distinct word because the full path recovers the ordered lists of directions.

Stirling's bounds give $\log M_x=v_x\log3-\sum_i a_{xi}\log(3a_{xi}/v_x)-O(\log(v_x+1))$. All the last-exit reservations together cost $O(m^2\log n)$ more in the log count. Passing to free cycles loses a factor of at most $3n$. This proves the matching bound for both problems. The optimal fixed-length supplement is the ceiling of the base-two logarithm of the largest class, by direct indexing. Before disclosure there are $(3n)!/(n!)^3$ based words and within a factor $3n$ as many free cycles. Hence the saving is indeed of the claimed order.

Two simpler constructions cannot reach this order. A fixed finite patch pays a positive linear fraction by the planar estimate with $g=f$. A [maximum-face triangular support](campaign54_walkfaces.md#equality-on-every-triangular-size) has linearly many occupied sites, so it pays a linear gap by the first bound. Even maximizing the number of bounded faces need not maximize hidden order. Using $m=\lfloor(n/\log_2 n)^{1/4}\rfloor$ for the finite data changes only the constant. The [numerical estimates](../artifacts/campaign54/walkbits.json) compare the smooth square with flat weights at the same width and a double-width smooth square. Entries after width and vertex count are the log gap of the local multinomial product and an upper charge $\sum\log_2 v_x$ for the reserved exits. They are illustrative floating measurements. At $n=2^{20}$ and width 15 the gaps before reservations are about 171,325 and 384,600 bits for smooth and flat. Width 30 reduces the smooth gap to about 56,943 bits with at most 9,789 more for reservations.

**The multiset by itself costs $\Theta(n)$ bits in the worst case.** Follow any monotone word of $n$ east and $n$ north moves by $D^n$. The multiset determines the monotone prefix, giving at least $\binom{2n}n$ possibilities. Sending the full word supplies the upper bound. With separate fixed widths for side and supplement, the linear side cost eventually outweighs the sublinear order saving. Joint enumeration is a different contract.

## Nine steps on the wire

The [calibrated points and selection algorithm](campaign54_walkmenus.md) are fixed. Each tariff below prices a **different transmission**. The first installation always uses the 24 inner locations, the second the least-mask minimum for the disclosed edge class. The receiver has the multiset. The input is uniform over the 1,680 marked histories, also when the desired answer is a free loop.

* With $k$ sites the raw crossings have at most $9k$ letters. For either word transmit a $\lceil\log_2(9k+1)\rceil$-bit length and $\lceil\log_2(2k)\rceil$ bits per signed local letter. Zero sites cost nothing. Free reduction includes cyclic cancellation and canonical rotation. The raw sequence still uses the original start.
* A dense array sends 5 bits per winding, 8 per unordered pair for $K$ or 13 per unordered triple for $Q$. An edge crosses a given cut at most once. Magnitudes are at most 9, 81 and $3\cdot9^3$ respectively, so even these conservative widths always work. Every zero slot is sent too.
* In the remote variant send one six-bit site address per request in an agreed burst of $k$ calls, with $k$ public from the multiset. The fixed panel already has a public wiring order. If the reader holds the table it can also compute the chosen locations for free. The cheapest unrestricted rank uses a separate public enumeration within each count class.

| Form | Based total bits | Based maximum | Free total bits | Free maximum |
| --- | ---: | ---: | ---: | ---: |
| Fixed raw | 203,952 | 224 | 203,952 | 224 |
| Chosen raw | 14,760 | 32 | 9,090 | 32 |
| Chosen raw with addresses | 28,836 | 51 | 16,866 | 51 |
| Fixed reduced | 117,312 | 158 | 102,504 | 158 |
| Chosen reduced | 12,006 | 27 | 6,660 | 27 |
| Chosen reduced with addresses | 26,082 | 51 | 14,436 | 51 |
| Fixed array | 3,911,040 | 2,328 | 44,405,760 | 26,432 |
| Chosen array | 25,074 | 68 | 13,968 | 72 |
| Chosen array with addresses | 39,150 | 92 | 21,744 | 96 |
| Rank given counts | 1,536 | 3 | 468 | 2 |

The maximum falls sharply yet the charged reduced word grows on five based and 27 free inputs. At based index 1,348 in the generator's zero-based order, the fixed word uses five letters for 38 bits. Selecting points 28, 37, 46 and 48 cuts the word to three letters and 15 bits, plus 24 address bits for a total of 39. In the free case index 1,058 does the same with points 37–40.

**One reported loss.** Install a twin for each selected point in the same cell. The reader chooses the surviving twin once the failure is reported. The prices above are unchanged with local selection. At nine steps the worst 48 fixed or eight conditionally installed copies are sharp for these two information orders. If a separate party must identify one bad physical copy or the intact case, the reports cost six bits on the 48-copy installation or up to four on the eight-copy installation, in a public slot numbering. A remote command referring to a physical copy of a global 54-cell doubled inventory uses seven bits in place of six. With receivers already holding the counts, the winding part of the array could be omitted entirely. It is included to price a literal transfer of the observations.

**Side information.** One of 1,076 directed multisets costs eleven fixed bits. Sending that first raises the worst rank bill to 14 or 13 and the totals to 20,016 or 18,948. A direct eleven-bit rank of one of 1,680 based or 1,216 free targets already beats those totals. These are explicit codes, with offline tables and no processing fee. On the literal line the sorted spatial edges reconstruct the 1,680 possible histories directly. The side rank alone costs eleven bits, all additional readings cost zero, and there is no nontrivial loop-order target in the line itself. Neither the finite nor asymptotic comparison claims an advantage over simply indexing the original object when *all* data have to be sent.
