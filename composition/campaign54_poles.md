# Campaign LIV · How many pole coefficients recover a spectrum?

[Clock and strip](campaign11_rdic_fox.md#one-choice-of-variable-changes-the-answer) · [Two triples that collide](campaign54_conductor.md#two-precise-returns-to-earlier-campaigns) · [Bounded data](../artifacts/campaign54/principal.json) · [Purchase prices](../artifacts/campaign54/poleprices.json) · [What the readings cost in bits](campaign54_polebits.md)

For a known number $n$ of positive exponents of equal weight, **any $n$ coefficients taken in prefixes of the principal parts suffice**, counting multiplicities. With arbitrary positive real exponents this price is sharp. If the masses are unspecified as well, the sharp price doubles. An arithmetic restriction can bring the price down. On the finite six-entry test one scalar already suffices in one model, yet costs 26 bits in a direct implementation.

## Which coefficients?

Take the positive clock of XI at a known $u>0$ and transform in scale, after removing zero exponents. The integral is initially on $0<\Re s<u/2$. For the meromorphic continuation to $s=-j+z$, $j$ a positive integer, XI gives
$$
 z^{j+1}\mathcal M G(-j+z)
   = A_j(z)\sum_i x_i^{j-z},\qquad A_j(0)=(3u/16)^j.
$$
Here $A_j$ is the continued one-exponent response with $x=1$, multiplied by $z^{j+1}$. This is a unit at zero. Division in the local power series followed by multiplication by $(-1)^k k!$ therefore converts the first $b$ coefficients, highest pole first, bijectively to
$$
 S_{j,k}=\sum_i x_i^j(\log x_i)^k,\qquad 0\le k<b\le j+1.
$$
No moment of the clock is evaluated outside its literal strip. The normalization is triangular on a whole prefix. A single isolated normalized coefficient need not be one isolated Laurent coefficient. The following model charges the observations of the profile at a known clock. Computing its normalization from noisy measurements is a separate problem.

### Equal weights

Suppose the total number of coefficients across distinct poles is $m$. The functions $g(x)=x^j(\log x)^k$ in those prefixes have derivatives spanning the $m$ functions $x^{j-1}(\log x)^k$ in the same index set. Indeed differentiation has triangular blocks with diagonal $j$. Under $y=\log x$ these are exponentials times polynomials with consecutive degrees.

Any nonzero combination of the latter has at most $m-1$ zeros counted with multiplicities on an interval. Divide by the smallest exponential and differentiate. This removes one polynomial coefficient and leaves each of the other blocks full since the exponent differences are nonzero. Rolle's theorem gives the result by induction, including multiple zeros. The same induction works for the original functions. In particular the evaluation matrices on distinct points are invertible. This proof uses only real exponents and a real interval.

Compare two lists of the same size $n$. Cancel equal entries and let $F$ be the difference of the cumulative counts. Discard its zero intervals. It has at most $n-1$ changes of sign. The total variation from zero back to zero is at most $2n$, and $r$ changes between nonzero integer signs require variation at least $2+2r$. Equality of the readings implies $\int Fg'=0$ for every purchased function by summation by parts.

If the lists differ, prescribe one zero at each transition of sign, choosing a point in a zero interval if there is one. When $m\ge n$, take any derivative system of dimension $r+1$ obtained by truncating the prefixes. A nonzero combination vanishing at these $r$ points exists. It has no additional zeros and all the prescribed zeros are simple. Choose its sign to agree with $F$. The integral must be strictly positive, a contradiction. Conversely the Jacobian on the chamber $0<x_1<\cdots<x_n$ has rank $m$ for $m<n$, by the same evaluation determinant on $m$ columns. A level set has local dimension $n-m$. Thus fewer coefficients fail even on an arbitrarily small open region of distinct lists.

For the two triples $(1,8,9),(3,3,12)$ the entire first pole collides. Their sums of squares differ. The theorem explains why **no** different triples can survive the first pole and just the leading coefficient of the second, even with no upper bound. The entire second pole alone also suffices. For any $n\ge2$ the first $n$ coefficients of the single pole at $1-n$ suffice. On the other hand multiplying both of the displayed lists by the same large integer preserves equality at the first pole and conceals the difference at every fixed bounded range of truncation depths. In the integral case the consecutive lengths $H_b=\sum_i\min(b,x_i)$ through depth $a$ recover the multiset strictly below $a$ and the number at least $a$ by first differences. Subtract the known small terms and apply the result to the remaining number of entries.

### Variable masses and errors

For unspecified positive masses on at most $n$ distinct points, $2n$ coefficients suffice. The difference has at most $2n$ support points, so direct evaluation on those points proves uniqueness. At $2n-1$ choose any $2n$ increasing positive points. The signed maximal minors give a null vector with alternating signs, since the nonzero ordered determinants all have the same sign by connectedness. Its positive and negative parts yield two different positive $n$-term mixtures. A shorter system extends to this one. If total mass is supplied, append the constant function to the system and the required number falls to $2n-1$. The argument extends to this extra exponent zero for evaluation, without differentiating that block.

Suppose a faulty acquisition can spoil its whole prefix. To correct $e$ such faults all deletions of $2e$ acquisitions must leave enough readings for uniqueness. Indeed two codewords at distance at most $2e$ admit an intermediate transcript within $e$ of each, and otherwise their error balls are disjoint. Combine repeated visits to a given pole by taking the longest surviving prefix there.

For equal weights let $b$ distinct poles be freely specified with sufficient order and $2e<b\le n+2e$. The least total number of coefficients is
$$
 n+2e\left\lceil n/(b-2e)\right\rceil .
$$
Delete the $2e$ largest bundles. The others must total at least $n$, so every deleted bundle must be at least as large as their rounded-up average. Balance $n$ among $b-2e$ bundles and add $2e$ more of the maximum size. This attains the bound. A setup cost per pole can now be optimized over $b$. With variable masses replace $n$ by the applicable price. This construction selects distinct poles of large enough orders. It does not grant unlimited coefficients at the first pole.

## Exact small integer experiment

Keep every sorted list of length $n=1,\ldots,6$ in $\{1,\ldots,12\}$. These can all be elementary-divisor lists of diagonal maps. The 38 readings are $H_2,\ldots,H_{12}$ and all the $S_{j,k}$ through $j=6$, ordered by $j,k$. The $H_1$ reading is constant. $H_{12}$ and $S_{1,0}$ are separate identical instruments. The two tables below have the same seven ceilings. Zero denotes **only** the eleven lengths. Each larger ceiling adds the poles $-1,\ldots,-J$. The prices count scalar readings, except in the whole-pole row.

| Six entries, truthful | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Leading terms | 11 | 11 | 10 | 6 | 3 | 2 | 2 |
| Any normalized scalars | 11 | 3 | 1 | 1 | 1 | 1 | 1 |
| Prefixes by term | 11 | 4 | 2 | 2 | 2 | 2 | 2 |
| Whole poles at one per visit | 11 | 3 | 1 | 1 | 1 | 1 | 1 |

| Six entries, one erroneous acquisition | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Leading terms | 33 | 33 | 22 | 13 | 9 | 6 | 5 |
| Any normalized scalars | 33 | 9 | 3 | 3 | 3 | 3 | 3 |
| Prefixes, one scalar goes wrong | 33 | 12 | 5 | 4 | 4 | 4 | 4 |
| Prefixes, one visit goes wrong | 33 | 12 | 6 | 6 | 6 | 6 | 5 |
| Whole poles at one per visit | 33 | 9 | 3 | 3 | 3 | 3 | 3 |

The normalized $S_{2,2}$ separates all 12,376 lists on its own. $S_{2,1}$ alone fails already at five entries. The prefix $(S_{2,0},S_{2,1})$ suffices for six. With a possible bad scalar, reading all four terms at $-3$ suffices, since the last three individually distinguish the lists. With a possible bad *visit*, a price of five is achieved by $H_3$ and the leading terms at $-4,-5,-6,-6$, acquired independently. At ceiling two three visits reading the first two terms each are optimal under the latter contract.

At ceiling one, charge an additional setup fee of four for each visit and keep each length at one. With one faulty visit or length the best bill is **23**. Merely tripling the best truthful purchase costs 24. At ceiling two with the same fee the best price drops to 18. The [ledger](../artifacts/campaign54/poleprices.json) gives winning addresses, with one bit per instrument in the stated order, for each tested fee, length and fault model. These count prescribed observations. They are distinct from the nonlinear conversion between the raw and normalized readings.

### How the exclusions were checked

1. [Enclose the logs](fiftyfour/_principal.py) by summing $2\operatorname{atanh}((x-1)/(x+1))$ to 512 terms using integer bounds at $2^{-160}$ and a geometric tail. Multiply positive intervals for powers. Sort by lower endpoint. Whenever two intervals overlap, require an exact identity of the expanded polynomials in the five fixed log symbols from the twelve labels. If this fails the checker stops. No algebraic independence assumption is needed.
2. [Compare lists](fiftyfour/principal.cpp) after cancelling common labels. Disjoint profiles of every shorter common length also occur after padding both with ones. At length six the original pair count is 76,576,500 before cancellation. The [recorded comparisons](../artifacts/campaign54/principal.json) include 10,467,237 disjoint pairs at that length. After incorporating the shorter lists there are 3,187 different disagreement sets. Exactly 146 survive removal of supersets. The [generator](fiftyfour/principal.py) keeps a concrete pair for every minimal set.
3. [Minimize the bill](fiftyfour/_clockbook.py) with these sets. An independent measurement must hit each set once, or three times with a possible lie. For a prefix charged as a packet, count just one if it meets the set. For individual errors count the number of differing terms delivered. Pick one unsatisfied set and try every instrument that contributes, subtract its contribution on every set and memoize. A dearer instrument whose contributions are dominated cannot lower the optimum. The [same procedures](fiftyfour/poleprices.py) cover all six lengths.

Recovering the exponents leaves the joint evaluation image undetermined, as the [labelled insertion experiment](campaign54_insertions.md) shows. The next comparison changes the unit of payment to [digits of physical readings](campaign54_polebits.md).
