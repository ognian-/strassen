# Campaign LII · Moving a mark, extending a history

[Report](campaign52.md) · [Prior definitions and sources](campaign51_readings.md) · [Certificates](fiftytwo/protocol.md)

## Two stems and the first visible degree

Work over the integers. Let $T_i$ be the degree-two bracket of two private letters. At position $i$ conjugate the commutator with leading term $T_i$ along a stem with linear term $S_i$, using an alphabet disjoint from all private letters. Call the resulting word $A_i$. Do the same at position $i$ with the commutator of index $p(i)$ to get $B_i$. The two observers take the cyclic class of $(M(g)-1)^2$, for the noncommutative Magnus series $M$, on

$$
 X=(\prod_i A_i)^{-1}\prod_i B_i,\qquad
 Y=\prod_i(A_i^{-1}B_i).
$$

Cyclic projection sums coefficients over **distinct** rotations. It kills additive commutators. The identity permutation gives equal words. For every other permutation the first separating degree is **eight if each cycle has constant linear stem, seven otherwise**. This applies to any number of exceptional stems.

Indeed both terms of degree two vanish. The common cubic part and difference of fourth parts are
$$
 D=\sum_i[S_{p^{-1}(i)}-S_i,T_i],\qquad
 Z=\sum_{i<j}[T_{p(i)}-T_i,T_j].
$$
The cubic identity follows by permuting the untransported cubic terms. The other follows by moving the inverse factors left, keeping the order required by the inverse of the full product. Independence of the private alphabets makes $D=0$ equivalent to the cycle condition.

If $D\ne0$, rotate the degree-seven difference $2DZ$ to any stem letter with a nonzero coefficient vector. This gives twice $[L,Z]$ for a nonzero linear combination $L$ of the $T_i$. In the free algebra on the brackets only multiples of $L^2$ in degree two commute with $L$. To see this, make $L$ the first generator over the rationals and compare initial and final letters. The nonzero skew combination $Z$ cannot be such a multiple. Substituting private brackets is injective by selecting their forward spellings. Uniqueness of the stem letter fixes the rotation.

If $D=0$, set all stem letters to zero in the fourth parts. Let $i$ be the first moved position and $j=i+1$. The coefficient of $[T_i,T_j]$ in $Z$ is $-1$ since $p^{-1}(i)\ge j$ and $p^{-1}(j)\ge i$. In $X$ the coefficient is zero or minus one according to the order of the preimages, by sorting the full product. Thus precisely one fourth part retains that bracket after discarding all other private letters. Its square has nonzero cyclic coefficient on the alternating forward spelling $T_iT_jT_iT_j$, with value two before taking the difference. All possible earlier degrees agree. This proof includes cancellation by equal marks on a transposed pair. Opposite marks on that pair double the cubic contribution.

[Marked computations](fiftytwo/marked.py) check all permutations up to eight positions. On eight positions, for two specified equal exceptional letters there are 1,439 nonidentity permutations with degree eight. For opposite letters there are 719. These are $2(6!)-1$ and $6!-1$. Direct series expansions check four examples, changing base by an outside conjugation and rotating the start of the return.

### A genuine closure test

Realize the free words by moving one strand around stationary punctures in a disk. Reading the moving point's based loop retains labelled puncture meridians. A change of base conjugates the **whole** word and preserves the cyclic reading. Conjugating the braid by a positive half twist on punctures 2 and 3 is a legal change of closed braid presentation. It sends $x_2$ to $x_2 x_3 x_2^{-1}$ and $x_3$ to $x_2$. The computation checks the neighboring braid relation on these very words. The closure is isotopic by sliding the conjugating braid around the closure. On the first separating homogeneous part the induced map just exchanges letters 2 and 3. Every coefficient agrees after transporting the labels. A fixed named coefficient can change. In the first example the coefficient of the seven-letter necklace indexed by $(0,0,1,2,3,6,1)$ changes from $-4$ to zero in zero-based letter indices. The [four comparisons](../artifacts/campaign52/marked.json) each give such a witness. This rules out that scalar as an unmarked link invariant. No assertion of invariance under general stabilization follows.

### Varying both vertex actions from note 194

Use the quotient with $a^2=1$ in the [LI assessment](campaign51_connections.md#1-the-missed-braid). The two braid relations give $b^2=1$, $u=ab^{-1}$, $u^3=v^3=1$ and $z=(uv)^3=tat^{-1}$. A nontrivial $a$ forces nontrivial $u$, since $u=1$ forces $v=1$ by the second braid relation. The exercise concerns point actions of this quotient. The underlying relation-module statement has different hypotheses.

For $n\le8$ take one representative $u$ per nontrivial possible cycle type. Enumerate all involutions $a$ inverting $u$ and all $v$ satisfying the second braid relation with $z$ a nonidentity involution. Keep pairs with $a,z$ of the same cycle type. Then $b=au$ and every remaining choice of $t$ is an intertwiner. Conjugate the pairs simultaneously by the centralizer of $u$.

There are **no** possibilities below eight points. On eight, $u$ has two three-cycles. Of the 24 inverters and 18 candidates for $v$, 54 pairs pass. They form three orbits of size 18. For **each** representative the 384 intertwiners yield 192 images of order 20,160 and 192 of order 40,320. The latter is the symmetric group, the former its alternating subgroup by index two. In particular the [LI point costs](campaign51_readings.md#1-paying-for-the-observer-in-note-194) hold throughout the minimum degree, including the two previously untested orbits. One mark detects the involution against identity, three adaptive or five fixed point images identify its conjugate, and full image recovery takes six or seven.

## A third lag fails before the meeting

Use the positive shortcut $T(x)=(3^b x+b)/2$, $b=x\bmod 2$. At time $i$ record the state $x$ and count $J$ of odd departures. A meeting requires equal states and equal counts at the same time. For a smaller competitor $y$ with count $K$ put $\ell=J-K$, $R=3^\ell y-x$ and $V=R+3^\ell$. For a reference path through deadline $N$ compute
$$
 q_N=1,\qquad q_i=(2q_{i+1}+b_i)/3^{b_i}.
$$
On any synchronized pair $V_i\le q_i$. In fact with $c=y\bmod2$,
$$
 2V_{i+1}=3^b\left(V_i+3^\ell [c=0]\right)-b.
$$
This gives both the backwards bound and a stronger necessary inequality $V_i+3^\ell[c=0]\le q_i$.

**Theorem.** If $\max q_i<54$, the last negative $R$ before synchronization has lag one or two. The [previous test](campaign51_connections.md) used the sufficient bound 14 on a family of concatenated blocks.

At that date, $c=1$, $\ell>0$ and $R=-e$ with $1\le e\le 3^{\ell-1}-b$, by substituting the next step. A lag of four or more needs $V\ge54$. For lag three we have $V=27-e$, $1\le e\le9$ and $x\equiv e\bmod27$. Three previous odd departures must exist on the reference path. Run backwards only to the third, starting from the lower bound $27-e$ on $q$.

* An even predecessor sends $(x,q)$ to $(2x,2q)$.
* An odd one requires $x\equiv2\bmod3$ and gives $((2x-1)/3,(2q+1)/3)$.
* Discard a branch at $q\ge54$. Until the third odd step only three trits of $x$ can affect these tests. The recursion is finite since the odd steps are bounded in number and even steps double a positive bound.

[The nine short enumerations](../artifacts/campaign52/histories.json) leave only $e=2$, with preceding bits $10101$ in reverse order. Then $x=27y+2$ is odd, $V_i=25$ and $V_{i+1}=37$ with lag still three. The second candidate bit must be one since $37+27>54$. This implies $y\equiv3\bmod4$, so the reference successor $(81y+7)/2$ is also odd. Thus $V_{i+2}=55$, a contradiction. Both successors are required because the lag is still positive. This is a finite meeting criterion under an explicit guard. It says nothing about whether an arbitrary trajectory descends.

A guard matters. Starts 72,513 and 72,448 at date eight have respective states 7,648 and 283 with counts three and zero. The error is seven. The pair crosses and stays nonnegative through its meeting at date 19. Its maximum $q$ is $398446/729$.

### A linear-space test independent of the height of the candidate

For prefix bits $b_0,\dots,b_{i-1}$ start at $C=0$ and update $C\leftarrow3C+2^k$ at each one in position $k$. Thus $2^i x=3^J u+C$ for initial state $u$. If a candidate with $j=J-\ell$ earlier ones has offset $D$ and initial state $v$, then
$$
 3^J(u-v)=2^i e-C+3^\ell D.
$$
For the local positive odd candidate $y=(x-e)/3^\ell$, divisibility on the right is sufficient for an actual prefix. Reverse the chosen bits from $y$. An even reversal always works. For an odd last bit the congruence $2^i y\equiv D\bmod3^j$ forces $2y\equiv1\bmod3$. Removing that bit divides the modulus by three. Every integral reversal preserves positivity and has the requested parity. This proves sufficiency by induction.

Scan $i$-bit words of weight $j$ and keep the largest offset in the required residue class modulo $3^j$. The numerator above determines the best difference without storing or recomputing $y$. A mask, offset, accumulator, powers and counters use $O(i+1)$ **bits** in total, beyond the known reference data. This version can take exponential time. For reuse, index each $(i,j)$ by occupied residue classes and keep one maximizing witness per class. [The implementation](fiftytwo/histories.py) takes this second option. At length 18 it stores 68,835 of the 262,144 possible words across all weights. The two versions have different space costs.

Counts and the outgoing parity word alone do not suffice. At $(i,J,\ell,e)=(4,2,1,1)$ the reference starts 17 and 6 have offsets 7 and 10. Both have a one-step outgoing reference bit zero. Their candidates are 3 and 1. Only the latter has an incoming witness, from 4. In all 57,344 tests through length 14 on starts 1 through 4,096 the guard covers 51,737. The exact filter finds 18,687 positives, rejects 6,537 local positives and agrees with direct enumeration throughout. The 5,607 excluded rows do not count as negative results.

The common lesson with the braid test concerns observation domains. A first coefficient with a fixed letter name is meaningful on a marked braid. A locally separating suffix is meaningful for the search only when a permitted incoming word reaches it. The two computations retain the explicit changes of representation and the test for an admissible history.

## The sharp guard is 70

**Theorem.** Consider any two positive shortcut trajectories with the reference start larger, meeting by equality of both state and odd count at a common deadline. Write $M=\max_i q_i$ for the reference. If $M\le70$ the last negative $R$ has lag one or two. The infimum of $M$ over meetings with a last negative of lag at least three is exactly 70, and this value is unattainable on that family. To get within $\epsilon$ above 70 the minimum meeting length is of order $\log(1/\epsilon)$ as $\epsilon$ tends to zero.

This is a statement about pairs which do meet. The sharpness concerns the lag of a **specified pair**. A third, smaller start might also meet the same reference with a different lag. [Construction and search](fiftytwo/guard.py) · [All base words and example trajectories](../artifacts/campaign52/guard.json).

### Necessity

With the notation of the earlier guard put $D_i=q_i-V_i$. The exact identity
$$
 D_i=3^{\ell_i}[c_i=0]+2\,3^{-b_i}D_{i+1},\qquad D_N=0
$$
will also control near equality. At the last negative let $R=-e$, lag $L$. In fact $2R'=3^bR+3^{L+b-1}c-b$. If $L\le0$, a negative $R$ has magnitude at least $3^L$, so $R'$ would still be negative. Thus $L>0$, $c=1$ and $1\le e\le3^{L-1}-b$. The bound $q\ge3^L-e$ excludes $L\ge5$ even at $M=71$.

Run the earlier backwards recursion for $L$ odd steps, starting at $x\equiv e\bmod3^L$ with lower bound $q=3^L-e$. In each branch update the bound exactly, stopping when its running maximum exceeds 70. One can use the following small check, using fractions. Start a call with $m=L,h=3^L-e,x=e$. A word is written in reverse chronological order.

~~~text
visit(x,m,h):
    if h > 70 return
    if m = 0 record this branch and return
    try even by visiting (2x,m,2h)
    if x mod 3 = 2 try odd by visiting ((2x−1)/3,m−1,(2h+1)/3)
~~~

The following three rows are all that remain. Allowing a peak **strictly below 71** gives the same list. The residue at each stage suffices for the next odd predecessor test. If the bound rises, every previous bound rises as well.

| $L$ | $e$ | $V$ | Preceding bits, backwards | Lowest peak on the segment |
| ---: | ---: | ---: | --- | ---: |
| 3 | 2 | 25 | 10101 | 46 |
| 3 | 8 | 19 | 100101 | 70 |
| 4 | 26 | 55 | 11101 | 55 |

In the last row the first reference bit is one since $x=3^L y+e$ with $y$ odd. Then $V'=82$. In the first row four reverse steps give $(16q+14)/9$, so $q<625/16$ for $M<71$. The first two bits $b,c$ are both one, giving $V'=37$ at the same lag with $q'<59$. The next candidate bit must be one since $37+27=64$. The reference bit is again one, giving $V''=55$. Another candidate zero costs at least 82, and paired ones give 82. The lag has remained three, so the pair cannot have met before these tests.

For the middle row the five reverse steps give a peak of at least
$$
 70+\frac{32}{9}(q-19).
$$
Attaining 70 would force every remaining candidate bit to be one. Under that condition $V$ is integral, $b=V\bmod2$ and $V'=(3^bV-b)/2$. The values are
$$
 19,28,14,7,10,5,7,10,5,\ldots
$$
and cannot reach the required terminal value one. This proves necessity. If the first zero follows $t$ candidate ones, its contribution to $D_i$ is exactly $27(2/3)^t$. Indeed the lag after those steps is $3+\sum b-t$ and the multiplying factor in the recurrence is $2^t3^{-\sum b}$. Thus $M-70\ge96(2/3)^t$ whenever $M<71$ and the last negative has lag at least three. In particular very close examples must be long.

### Arbitrarily close meetings

Start the reference at $64y+17$ and the competitor at $64y$, with the positive integer $y$ to be chosen. The first six bits are $101001$ and $000000$, leaving $27y+8$ and $y$. This is the middle row of the table. Give the candidate $5+3K$ consecutive ones for any $K\ge1$. The reference bits are $10010$ followed by $K$ copies of $110$. After the first five steps $V=5$ at lag zero. Each further triple keeps $V=5$ and decreases the lag by one. The error $R$ stays nonnegative after the first step.

We need a uniformly bounded way to finish from lag $-K$. At lag $-k\le0$ write the current candidate as $3^k x+r$, $r\ge0$. Then $V=(r+1)/3^k$. For either reference bit $b$ the candidate bit $c$ is its sum modulo two with $r$. The transition is
$$
 k'=k+c-b,\qquad
 r'=(3^c r+c-3^{k'}b)/2 .
$$
We will reach $(k,r)=(0,0)$ without leaving $k,r\ge0$. A proposed bit sequence is an actual positive trajectory. For any prescribed finite string of candidate bits of length $n$, invert $2u'=3^c u+c$ one bit at a time modulo $2^n$, increasing the modulus by a factor two at each backwards step. This determines one residue of the starting $y$ and a positive representative. Then $27y+8$ has the required companion bits by the displayed transition. The prefix also works for every such $y$.

Keep $2\le V\le24$ until $k=1$. At $k=1$ there are just 67 states with $5\le r\le71$. For each, the archive gives a word of at most twelve steps ending in equality, with all heights at most 70 and initial height at most $E(V)=(8V-2)/3$. To reproduce these base cases, permit $0\le k\le2$, $r\ge0$, $V\le35$. Begin with height one at $(0,0)$. For twelve rounds keep each old answer and try each transition to a state with an answer in the preceding round. Form $(2q'+b)/3^b$ and discard values above 70. Keep the least remaining value per state. Only existence of these finite words is used. Each can also be checked by forward substitution.

For $k\ge2$ choose $b$ as follows.

| Condition | Reference bit |
| --- | --- |
| $r$ odd | One if $V<16$, zero otherwise |
| $r$ even, $V<4$ | One |
| $r$ even, $V>11/2$ | Zero |
| $r$ even, $4\le V\le11/2$ | One if $\nu_2(r)>\nu_2(3^k-1)$, zero otherwise |

For odd $r$, choosing one gives $k'=k-1$ and $V'=(3V+3^{1-k}-1)/2$. Choosing zero gives $k'=k+1$ and $V'=V/2$. For even $r$ the level is unchanged. The two maps are $(3V-1)/2$ for bit one and $(V+3^{-k})/2$ for bit zero. Substitution verifies $2\le V'\le24$ and
$$
 \frac{2E(V')+b}{3^b}\ \le\ E(V).
$$
For example, for $b=1$ the adverse contribution $8\cdot3^{-k}$ is at most $8/9<1$. Thus a finite route into the base table gives the required height control, since $E(24)<70$.

To prove termination use $P=(5/3)^k\max(8,V)$. It never increases at even $r$ and falls by a factor at most $9/10$ at odd $r$. In fact, a step increasing $k$ halves a value at least 16, and a step decreasing $k$ increases $V$ by a factor of at most $3/2$. An even run cannot persist. Unless it ends earlier, it enters $[4,11/2]$ in at most six steps. From above, at most three halvings with the small additive correction reach $V\le11/2$. From below, each step multiplies $V-1$ by $3/2$, and the first crossing of four is at most $11/2$.

Put $d=\nu_2(3^k-1)$. At the central interval the prescribed choice forces $\nu_2(r')<d$. Indeed the alternatives are $r/2$ and $(3r-(3^k-1))/2$. Once below $d$ the valuation decreases by one on each further even step, regardless of the choice. Thus there are at most $6+d$ even steps on a visit to level $k$ before it changes. This proves termination.

It also bounds length. No level exceeds $K$, since the initial potential is $8(5/3)^K$. There are at most six visits per level, as a return takes at least two changes of level and $3(9/10)^{12}<1$. For odd $k$ we have $d=1$, and for even $k$ repeated difference of squares gives $d=2+\nu_2(k)$. Hence $\sum_{k\le K}d\le3K$ by counting multiples of powers of two. The descent takes at most $60K$ steps and the full meeting at most $63K+23$.

Finally let $q_{\rm tail}$ be the height just after the $K$ triples. Each triple contracts excess above $V$ backwards by $8/9$. The initial five steps and the five reverse steps up to the prefix peak each multiply this excess by $32/9$. The intervening heights stay below 70. For instance the height at $V=28$ is at most $28+(16/3)(38/3-5)<70$. Thus
$$
 0<M-70=\frac{1024}{81}(8/9)^K(q_{\rm tail}-5)
 \le\frac{23552}{243}(8/9)^K.
$$
This proves the infimum and the matching order of growth in length. The two explicit contractions explain why the same boundary can be approached without ever reaching it. At $K=512$ direct integer replay takes 2,634 steps and the exact positive excess is about $4.565\cdot10^{-53}$. The words for the base cases and the positive integer starts for the examples are sufficient to check the construction independently of the search.

On the same 57,344 [history tests](../artifacts/campaign52/histories.json) the sharp guard now covers 53,107. It finds 19,790 positives and rejects 6,640 spurious local positives. Of the original tests 4,237 are still outside the guard. The higher-lag example constrains the pairwise classification. It does not show that every minimum-start decision beyond this guard needs the higher lag.

## First visits with three service dates

Take the finite populations and the ordinary first-visit clocks of [LI](campaign51_readings.md#4-simultaneous-allocation-without-equal-cell-quotas). A start $x$ may supply endpoint role $A$ upon its first visit to 1 and role $B$ upon its first visit to 5. It can be spent **once** across dates, endpoints and layers. Use three deadlines, the integer parts of 60%, 80% and 100% of the former horizon. For the affine control release starts in index order at those proportions of the population. This is a separate control without visit semantics.

Layer $r$ joins indices whose difference is divisible by $3^r$ but not $3^{r+1}$. On each date $d$ require the same cumulative number $k_d$ of pairs at each of four layers. The first possible service date of a directed pair is the later of its assigned endpoints' release dates. At each date
$$
 4k_d\le\min\left(|A_d|,|B_d|,\lfloor |A_d\cup B_d|/2\rfloor\right).
$$
All nine rows attain all three resulting floors simultaneously.

| Precision | Visit deadlines | Minus | Plus | Affine by index |
| --- | --- | --- | --- | --- |
| 8 | 59, 79, 99 | 228, 369, 446 | 221, 347, 447 | 483, 646, 809 |
| 9 | 66, 88, 111 | 593, 1,032, 1,299 | 602, 1,002, 1,341 | 1,456, 1,942, 2,429 |
| 10 | 73, 97, 122 | 1,660, 2,928, 3,823 | 1,645, 2,889, 4,003 | 4,372, 5,831, 7,289 |

**Why the local tests are exact.** In a residue cell modulo 81, suppose $p_d$ outgoing and $q_d$ incoming endpoints have been promised cumulatively by $d$. Include date zero with no supply and no demands. The necessary and sufficient local tests are
$$
 p_d+q_e\le |A_d\cup B_e|\quad\text{for every }(d,e).
$$
Indeed any subset of obligations has the same neighborhood as both prefixes through its two last deadlines, so these inequalities imply Hall's condition. This works for arbitrary overlapping role sets growing by inclusion. To recover the physical choices, process $A$ needs in increasing date order. Among eligible starts take one with latest $B$ release, including never. If an optimal assignment used it for a later $A$, interchange the two. If it used it for $B$, the displaced start is available no later for $B$. Unused starts pose no problem. Then meet $B$ in increasing order.

[Construction](fiftytwo/allocation.py) · [Flows and cuts](../artifacts/campaign52/allocation.json). The integer program uses just cell arcs $i\to i\pm3^r\bmod81$ and the local prefix inequalities. Direct reconstruction checks every endpoint, date and distinctness. It does not rely on a claim of integrality for the flow relaxation. Reachable counts certify optimality against the elementary upper bounds. The single-layer bounds also sum across each parent the minimum of the two role counts, half the active union rounded down and the active count outside the largest child. None is tight on these joint schedules. At precision ten the affine control has zero minimum equal quota across cells though it supplies 58,312 distinct starts at the last deadline. No uniform first-visit estimate follows. The [upstream estimates](campaign51_readings.md#3-what-is-required-from-the-first-visit-estimates) stay conditional.

### Why independent dates can fail even without shared labels

Use two layers and two dates with cumulative quotas one and two per layer. The lists of $A$ and $B$ indices in release order are $(0,1,5,8)$ and $(3,2,4,7)$. Release the first two of each at date one. This has the smallest possible total population for these positive increasing quotas since the end needs eight distinct starts. The only first matching assigns $(3,2)$ to $(0,1)$. It gives one equal-residue pair modulo three and one unequal. The remaining two $A$ indices are both 2 modulo three, both remaining $B$ indices are 1. They cannot supply the second equal pair.

In fact the four full optima put $(4,7)$ in either order first and $(3,2)$ in either order last. None retains even one early edge. Complete the forced prefix by either remaining bijection. Every final optimum differs on all four positions, so one exchange of two destinations cannot repair even the **unfrozen** completion. The [24-bijection check](fiftytwo/allocation.py) precedes the larger flow problems. The obstruction in the reverse direction is the absence of an extendible optimal partial state in [nested storage](campaign52_interactions.md#adjacent-capacities).

## Which trit matters?

For the [two join graphs](fiftyone/rival.py), retain the base residues modulo 3 and 9. On each side add one indicator of a named trit value or the constant predicate. A successful clock partition requires in each graph an isolated edge whose endpoints exist and belong to different components in the other graph. The old code has two bits for the predicate, three for the cut count and at most fifteen for the subset of 31 possible cuts through size four.

[All address comparisons](../artifacts/campaign52/rival.json) enumerate that **entire** codebook with each position pair prescribed externally. At the old positions exactly ten successes isolate digit zero and two isolate digit two. Moving the address on either side destroys every success, even allowing a fresh choice of all four cuts. Keeping positions fixed and lifting the underlying moduli from $(27,81)$ to $(81,243)$ leaves every projected event set identical. Every winner also fails the test moving either or both positions one place on this further lift. Indexing the position pair as part of the code would cost up to two additional bits. [Enumeration](fiftytwo/trits.cpp) uses component unions and counts distinct neighbors. [Replay](fiftytwo/rival.py) verifies the successful partitions by direct graph traversal. This is a positional result for one finite codebook.
