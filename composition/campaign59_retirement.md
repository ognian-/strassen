# LIX · Losses before a disclosure

[Forecast](fiftynine/retirement.md) · [Code](fiftynine/retirement.py) · [Archive](../artifacts/campaign59/retirement.json)

## 1. Three group tests, one stored split

Keep all $2m$ labelled possibilities in the [urgent assay problem](campaign58_observations.md#two-noisy-transverse-tests), $m\ge3$. The first question is free, the rest cost one, the budget is $100m$ and the questions share a single lie. Worst depth as a function of authorized arbitrary group calls on a path, with singletons unrestricted, is now complete.

| Group calls available | 0 | 1 | 2 | 3 or more |
|---|---:|---:|---:|---:|
| Worst depth | $2m+1$ | $m+3$ | $\lfloor m/2\rfloor+4$ | **3** |

Ask low versus high twice. On agreement pay the ordinary act for the indicated class. On disagreement the lie is spent. Ask again, paying the spent third act for a low and the ordinary high act otherwise. An honest urgent low stops at date two. A lie on either of the first two answers gives a legal spent path. The check covers every marker, honest and dishonest dates, for $m=3,\dots,39$, including a high disclosed only at the last answer.

**Rigidity of the shortest tree.** Fix any low and high. A length-two binary continuation cannot serve both when both remain clean. Each requires three distinct transcripts under the possible errors, even with adaptive questions, while there are only four leaves after padding shorter paths. Consequently the first question of a depth-three tree must separate every such pair. After its reply the entire indicated class is clean and the other is spent. A single further binary question can never separate a clean candidate from an opposite spent candidate with a shared reply so far. The second question must again split the classes. If the replies disagree after orienting them, all remain possible and spent, so the third split is forced too. This proves sharpness and uniqueness of the partitions on every necessary path. The [code charge](fiftynine/retirement.py) is $6m$ bits for literal masks at the three reads, $2m$ bits if an installed mask can be read repeatedly with a public stopping rule. Complementing the mask does not change it as a partition. These charges count mask payloads alone. A compiler already supplied the class order could specify the cut without those literal bits.

## 2. A dominance reduction with positive fees

Allow arbitrary independent triples of last affordable dates $D_i=(d_{i0},d_{i1},d_{i2})$. Ordinary answers 0 and 1 are available throughout. Answer 2 requires that the lie is known spent. This includes the [last-date conversion](campaign56_markerdates.md) for a positive question fee. Write $x\le y$ for componentwise earlier or equal deadlines. With $n$ labelled markers, partition their triples into $w$ chains for this partial order, sorted earlier first.

**Theorem.** For noisy singleton questions, there is an optimal feasible policy, whenever one exists, in which on the all-negative path first tests and second tests each follow the chain orders. In particular decision is polynomial for bounded dominance width, even with arbitrarily many distinct date triples and binary-encoded dates. A minimum chain decomposition can be computed by matching. Equivalently a link $x\to y$ saves one chain, and the links must be a matching of predecessor and successor copies with ties ordered by index.

Here are details of the reduction. On a negative prefix let $C$ be the untested clean markers and $L$ those tested once and spent. Remove a twice-tested marker. Let $P(S,t)$ mean that some ordinary act serves all of $S$ at date $t$. Write $H(S,t)$ for truthful feasibility with all candidates spent at date $t$. For the latter, try a final act and a finishing date $e$ from $t$ through $t+|S|-1$ within the horizon. Those missing that act by $e$ must be singled out by earlier tests. Sort their latest dates $\max_j d_{ij}$ and fit them in order at $t+1,\ldots,e$. This schedule test is sufficient, and necessary by moving the required tests forward and exchanging inverted deadlines.

One may terminate on $P(C\cup L,t)$ or, when $C$ is empty, on $H(L,t)$. On asking at date $s=t+1$, the positive branch conditions from the [original recursion](fiftysix/markerdates.py) are

* for a clean $x$, either $P(C,s)$ or both $P(\{x\},s+1)$ and $H(C,s+1)$ within the horizon,
* for a spent $x$, $H(C\cup\{x\},s)$.

Indeed a first yes leaves $x$ clean and all other members of $C$ spent. If one cannot already pay the common act, the repeat distinguishes honest $x$ from the full spent set, which includes $x$ lying on the repeat. Necessity uses both branches as in [LV](campaign55_inspectionword.md#formula). Honest $x$ on the first yes must continue to an ordinary payment at or after $s+1$. On the first no, all of $C$ remain possible and another query is necessary. A repeat of $x$ leaves all of $C$ possible on yes, any other query leaves them all possible on no. Restrict to $C$ and declare the lie spent. This only helps, giving $H(C,s+1)$. The proof makes no optimality claim about the first positive subtree taken alone.

**Exchange proof.** Extend the negative word through any final truthful search, stopping before a test with no possible negative reply. For two chain neighbors $x\le y$ replace their test counts on every prefix by the maximum on $x$ and minimum on $y$. This again advances one count by one at every date. For tests of other names the clean set is unchanged or made easier by a substitution of $y$ for $x$. Whenever a candidate disappears this change also leaves an easier terminal roster. Positive branch tests are monotone under the same ordered substitution. The asymmetric cases for these two names are as follows.

1. With both clean, a first test of $y$ has become a first test of $x$. The pre-test set $C$ is unchanged. If the old common payment fails, then after the old no, $x$ is still clean and has a truthful continuation with an ordinary payment at or after $s+1$. An immediate common payment would already have served $C$. Thus the other condition, $P(\{x\},s+1)$, holds.
2. With both spent, a second test of $y$ has become a second test of $x$. We need $H(C\cup\{x\},s)$. Restrict the old negative branch to $C\cup\{x\}$ and give it the extra information and privileges that the lie is spent. The same truthful decisions work.
3. While the counts are inverted, testing the less tested old $x$ becomes a test of the easier $y$, with the corresponding substitution in $C$. A second test of $y$ while $x$ is still clean becomes a second test of $x$ with $y$ clean. The required union for the truthful test is identical.

These arguments also apply when the truthful suffix is reached. The multiset of counts in each chain on every prefix is preserved. Repeated adjacent exchanges sort all prefixes. The two counts per chain, number tested twice and number tested at least once, now specify both rosters and the date. There are at most $(n+1)^{2w}$ states with polynomial transition work and no pseudo-polynomial sweep over the deadline values.

The [verification](fiftynine/retirement.py) compares 250 independent profiles of two through six markers against the full earlier recursion. It also retains an 80-distinct-profile two-chain instance. The implementation uses a greedy valid chain decomposition for these checks. The matching construction is available if a guaranteed width is required. The four-marker equal-marginal obstructions from LVI still apply. The test needs the **joint** triples. Unbounded width remains open.


## 3. A saturation obstruction on the triangle

Use the [normalized deficit and its ordered offsets](campaign58_choices.md#arbitrarily-many-versions-need-only-a-fixed-number-of-offsets) for $q$ optional versions at each of three vertices with edge losses. There are $2q$ offsets, initially zero. At fee $a\in[0,1]$ add alternating displacements $H,L$ to odd and even indices respectively. Sort, then in each unit cell preserve the sum while packing to endpoints with at most one interior coordinate. The capacity $K(j)=\lfloor3j/2\rfloor$ gives the following three possibilities directly from the clipped increments.

\[
 (H,L)=
 \begin{cases}
 (2a,a)&a\le1/2,\\
 (1,3a-1)&1/2\le a\le2/3,\\
 (1,1)&a\ge2/3.
 \end{cases}
\]

**Theorem.** In any four consecutive pairs of offsets $(x_1,x_2),(x_3,x_4),\ldots$ with the first index odd, at least one of the eight offsets is integral. As in LVIII the total is the **sum of offsets** $S=q\sum_a\min(3a,2)$ over the successive fees. At fixed step count and $S$ both the reachable polyhedral dimension and the required number of continuous coordinates on the triangle are at most
\[
                     2q-1-\lfloor q/4\rfloor .
\]
In particular for **every** $q\ge4$ even an arbitrarily long fee record cannot give the full affine rank found on sufficiently large odd cycles at each fixed $q$.

**Pair inequality.** Each ordered pair $u,v$ lies in the same or neighboring unit cells. If $u=j+f,\ v=j+1+g$ with $0\le f,g<1$, then $g\le f/2$. In particular $v-u\le1$. This holds initially. Before interactions with other pairs, sort the two shifted values. From an original common cell, $u$ starts at its lower endpoint by packing. When $H<1$, a crossing by the upper coordinate gives residue at most $L=H/2$. At $H=1$ the first shifted value is the next integer and the two values lie in one closed unit interval. From neighboring cells with $H<1$, the upper coordinate cannot cross a further boundary as $g<1/2$. If the lower stays in its cell use $g+L\le(f+H)/2$. At $H=1$ the lower residue is unchanged and the upper either enters its cell or has new residue no larger than $g$.

Sorting the whole list places the two global ranks in the closed interval between these two shifted values. All earlier entries are bounded above by $u+H$ and all later ones bounded below by $v+L$, which gives the claim by counting ranks. If the two global ranks are in a common unit cell, packing leaves them within its closure. If in neighboring cells the lower one is last in its cell and can only increase, while the upper is first in its cell and can only decrease. These operations preserve the inequality.

**Spacing of consecutive pair sums.** For two consecutive pairs $u,v$ and $r,s$, put $J=r+s-u-v$. We claim $J\le7/2$. After the shift and before sorting the difference is unchanged. For each cut between pairs let $e$ be the amount by which sorting and packing *decreases* the prefix sum there. It is nonnegative, since packing takes each cell's smallest entries toward its lower endpoint at fixed sum. Thus the new $J$ is the old one plus twice the transfer at the central cut minus the two exterior transfers. A proof by induction only needs the case of strictly positive central transfer.

Choose an integer $k$ with $v\le k\le r$, available by packing. All entries on the left shift to at most $k+1$ and all on the right to at least $k$. A positive transfer requires both
\[
    \max(u+H,v+L)>k,\qquad \min(r+H,s+L)<k+1.
\]
Otherwise an integer still separates the two sides. After sorting and packing, the two middle ranks $v',r'$ are both in $[k,k+1]$ by these inequalities. In fact there are too few entries strictly below $k$ or strictly above $k+1$ even to exclude one of them.

* The left pair shifts to values at least $k-1$. Indeed if $u<k-1$, then $u+H\le k$ so $v>k-L$. For $H<1$ this gives $v>k-1/2$, impossible under the pair inequality. For $H=1$ use $u\ge v-1> k-2$. Therefore $u'\ge k-1$ after packing as well.
* On the right, if $s+L<k+1$ then $r+H<k+1+(H-L)\le k+3/2$. Otherwise $r+H<k+1$, so $H<1$ and $s\le k+1+(r-k)/2$. It follows that $s+L\le k+3/2$. On this side at most one of the two shifted values can be above $k+1$. If $s'$ is there, it is the first in its cell, so packing cannot raise it beyond $k+3/2$. Earlier ranks are at most $k+1$.

Hence $J'=(s'-u')+(r'-v')\le5/2+1$ as claimed.

If eight consecutive offsets were all nonintegral they would occupy eight strictly increasing cells. Start in cell $j$. The second is in cell $j+1$ with residue strictly below $1/2$ by the pair inequality. The first pair sum is less than $2j+5/2$. The fourth pair sum exceeds $2j+13$. Their difference is strictly greater than $21/2$, contradicting three consecutive spacing bounds. Split the whole list into disjoint four-pair blocks. For each fixed length only finitely many indices and integer values can be pinned in those blocks. Fixing the sum imposes one more independent condition on the free coordinates, proving the dimension assertion.

**A continuous encoder even where the pieces meet.** Write $y=u+v=2j+t$ with $0\le t<2$. The largest possible lower coordinate at that sum is
\[
                         u_0(y)=j+(t-1)_+ .
\]
Indeed the lower and upper entries must bracket an integer, and with gap at most one the closest integer to $y/2$ gives the maximum. At a tie either nearest integer gives the same pair. This maximizing pair is precisely the unique one with at least one integral entry. The formula for $u_0$ is continuous through even and odd integers. Store the $q-1$ independent pair sums and form the continuous nonnegative slacks $u_0(y)-u$. In each four-pair block store three successive differences of slacks. Reconstruct the four by partial sums and translate so the minimum is zero, guaranteed by the theorem. Keep any unblocked final slacks directly. This proves the observer bound, with decoding and re-encoding continuous also at ties. The update between the two is continuous by the [deficit recurrence and its inverse](campaign58_choices.md#arbitrarily-many-versions-need-only-a-fixed-number-of-offsets).


### Matching lower bound at every triangle multiplicity

The exact worst-case number of continuous coordinates over fibres of fixed length and $S$ is
\[
               \boxed{2q-1-\lfloor q/4\rfloor}.
\]
It is **five at three versions, six at four**. Here is a construction of an open set of that dimension using only fees $0<a<1/2$. It also survives one common additional fee. The long histories are deliberate. Looking only at immediate perturbations of the two-version witness misses the separation.

Write $y_i$ for the sum in pair $i$, $J_i=y_{i+1}-y_i$, and $\delta_i=7/2-J_i$. The spacing bound gives $\delta_i\ge0$. At an even cut $i$ let $e_i$ be the prefix decrease used above, zero at cuts 0 and $q$. The exact evolution is
\[
                 y_i'=y_i+3a+e_{i-1}-e_i .
\]
An important sharpening of the proof above is
\[
 e_i>0\quad\Longrightarrow\quad
      y_i+3a\ \in\ (2k-1,2k-1+\delta_i)
\]
for some integer $k$. Indeed with the same $u,v,r,s$ and separator $k$, one has $u\ge k-1$. Either $v>k-a$ or $u>k-2a$, so $u+v+3a$ exceeds $2k-1$ by more than $2a$ or more than $1-a$ respectively. On the right, either $s<k+1-a$, giving $r+s+3a<2k+5/2$, or $r<k+1-2a$ with $s\le k+1+(r-k)/2$. This gives the same strict bound. Subtract $J_i$. This slack on the left also precludes any transfer for $a\in(1/6,1/2)$ and $\delta_i<1/4$. With no prefix transfer anywhere each pair can be updated independently. A strict sorting inversion across an even cut, or positive fractional mass packed across it, would have strictly decreased that prefix.

**1. Preparation by small equal fees.** Choose an odd $Q>1000q$ prime to three. Apply the fee $1/Q$ repeatedly. Every prefix sum through pair $i$ minus $i/q$ of the total is nonincreasing by the evolution above, belongs to a discrete grid, and is bounded below by the spacing bounds. Therefore after finitely many steps all transfers vanish forever under this fee. Continue another $4Q$ steps. In that regime
\[
                        1/(2Q)\le\delta_i\le5/Q .
\]
The lower bound follows from odd $Q$. For the other bound, on this grid $y_i$ visits an odd integer $2k-1$ since 3 is prime to $2Q$. Choose a visit with at least $2Q$ preceding transfer-free steps. Its pair is $(k-1,k)$ by separation and gap at most one. Necessarily $r\ge k+1-2/Q$. Otherwise $k+1/Q$ from the left and $r+2/Q<k+1$ from the right would give a positive transfer.

Write $y_{i+1}=2k+1+\beta$. Now $1-4/Q\le\beta\le3/2$. Going back $n=\lceil Q\beta/3\rceil$ steps puts this sum at $2k+1-B$ with $0\le B\le 2/Q$. The only possible pair there is $(k,k+1-B)$. A lower coordinate below $k$ would require residues summing to $2-B>3/2$ in neighboring cells. Until the lower coordinate reaches $k+1$ it can advance by at most $2/Q$ per step. On the first step this follows by direct packing, leaving the upper at least $k+1$, and thereafter by separation. Hence $2n/Q\ge1-2/Q$, giving $\beta\ge3/2-5/Q$ as required.

**2. Independent transfers.** Starting here introduce one small transfer at each cut in turn. Put $B=1/(100Q)$ for the rest of the proof. At cut $i$ first advance all sums by a common amount until $y_{i+1}=2k+1$ for some integer $k$. Five equal fees in $(1/6,1/3)$ suffice, since the total increment of each sum ranges over an open interval of length $5/2>2$. There are no transfers. The right pair is now $(k,k+1)$. Next use
\[
               a=(3/2-\delta_i-B)/3.
\]
There are again no transfers. The left sum is $2k-1-B$, so its pair is $(k-1,k-B)$. The right pair is $(k+2a,k+1+a)$.

Now choose $\eta\in(2B,3B)$ as the next fee. It makes a transfer exactly $d_i=\eta-B$ at this cut. The two middle entries are in cell $k$ with residues $\eta-B$ and $2a+2\eta$. The sum of residues is less than one, giving that transfer. The two outer entries are outside this cell. No other cut transfers. To see it, the proposed left sum $y_i+3\eta$ has residue $3\eta-B$ above an odd integer. The other sums differ from it, modulo two, by multiples of $7/2$ corrected by the intervening deficits. Throughout the construction
\[
                     0.4/Q<\delta_j<6/Q .
\]
Indeed each pulse changes any spacing by at most twice its size at its own cut and by its size at either neighbor, with each cut used once. Thus all accumulated deficits total less than $0.006$. A cut with index differing by a nonmultiple of four is far outside its transfer window. A later cut four or more indices away in the same residue is below its odd integer. An earlier one in that residue is above its entire window. This justifies the bounds and the single-cut claim inductively.

The resulting spacings vary independently. Their change is $2d_i-d_{i-1}-d_{i+1}$ with zero end values at 0 and $q$. The matrix is invertible since its quadratic form is the sum of squared successive differences with zero boundaries. In particular these transfers control $q-1$ independent directions. The choices of odd integers for common advances can be made locally constant by keeping the fees strictly inside their allowed intervals.

**3. Set the last crossings separately.** Prescribe final sums $Y_j$ with these spacings, choosing the overall total once and holding it fixed. At an interior choice of the preceding transfers set $Y_1$ to $1+5/4$ modulo two. For a small neighborhood keep its phase within $0.01$ of that value by continuity. Write $Y_j=2k_j+1+\alpha_j$ with $0<\alpha_j<2$. The phases are within $0.02$ of
\[
                   5/4,\quad3/4,\quad1/4,\quad7/4
\]
repeating by index. Among indices congruent modulo four the phases strictly decrease by sums of the intervening deficits.

For each $j$ not divisible by four choose an independent $b_j\in(B,2B)$. Form the list of numbers $z_j=\alpha_j+b_j$ in decreasing order, ending with an extra zero. These positive numbers have fixed order and consecutive gaps greater than $6B$, by the spacing estimates. Let $z_*$ be the largest. By a common advance with the same five-fee rule put all sums at $Y_j-z_*$. This is possible by choosing the common even translation of the prescribed final sums at the initial interior choice, and then retaining that translation locally. For successive entries $z,z'$ of the list take the fee $(z-z')/3$. All these fees are positive and smaller than $1/2$.

There is no transfer. At the endpoint indexed by $j$ its own sum is $2k_j+1-b_j$. Cuts in other residues stay away from odd integers. Later cuts of this residue are below their odd integers. Earlier cuts in that residue are above their windows since the intervening deficits include at least three others besides their own, more than $b_j$ in total. The final endpoint is away from all windows as well. This proves the assertion by induction using the proposed endpoint criterion.

Thus pair $j$ at its designated endpoint is $(k_j,k_j+1-b_j)$. The next fee is greater than $b_j$. It separates the two into consecutive cells, where they stay through the end since $2(\alpha_j+b_j)/3<1$. The last pair coordinates are
\[
       k_j+2(\alpha_j+b_j)/3,\qquad
       k_j+1+(\alpha_j-2b_j)/3 .
\]
Consequently each $b_j$ is recovered independently from the final offsets. A further fixed fee $B$ leaves the pairs in these cells and adds $2B,B$ to the two displayed coordinates. No transfer occurs because the phases remain away from odd integers. All the spacing increments are still recoverable.

This produces a continuous injection from an open parameter box of dimension $(q-1)+(q-\lfloor q/4\rfloor)$ into the histories at fixed total and length, distinguished by their price curves even after the common further fee. The [offset inverse](campaign58_choices.md#arbitrarily-many-versions-need-only-a-fixed-number-of-offsets) reads those offsets from integer budgets. By invariance of domain no smaller number of continuous coordinates can distinguish the curves. The proof includes $q=1$, for which there are no cuts to adjust.


**Only the raw fee sum supplied.** The exact cost then rises by one, to $2q-\lfloor q/4\rfloor$. For sufficiency keep $S$ as well. For necessity allow the target total to vary slightly as an extra independent parameter in step 3. Prepend one saturated fee near $4/5$, varying it to cancel the variation of the raw fee sum of the remaining history. It stays saturated in a small neighborhood and merely translates all offsets by one. The final curve still recovers all parameters, including the offset sum. This control distinguishes a statistic of the actual transport from a bill for the reported input.

### Every odd cycle, with an explicit transition in multiplicity

The spacing argument identifies exactly where the [large-odd-cycle existence result](campaign58_choices.md#arbitrarily-many-versions-need-only-a-fixed-number-of-offsets) ceases to apply. With **$r=2m+1\ge3$ vertices** and $q$ optional versions at each, the exact worst-case number of continuous coordinates, given length and $S=q\sum_a\min(ra,2)$, is
\[
             \boxed{2q-1-\left\lfloor q/(r+1)\right\rfloor}.
\]
Thus full affine dimension holds exactly for $q\le r$. Length and the raw sum alone require one more coordinate. Here are the uniform bounds and parameters to justify the generalization, including the behavior of ties.

Put $h=1/(m+1)$, $\lambda=1-h$, $P=2/h=r+1$. Then $K(j)=\lfloor rj/2\rfloor$ gives the same alternating shifts, with $H=(m+1)a,\ L=ma=\lambda H$ for $0\le a\le h$, and $H=1,\ L=\min(1,ra-1)$ thereafter. In particular $0\le H-L\le h$.

**Upper bound.** The neighboring-cell condition becomes $g\le\lambda f$. When shifting a common cell, a new upper residue after a crossing is at most $L=\lambda H$ below saturation. At $H=1$ the first entry reaches the next integer. When shifting neighboring cells below saturation the upper can cross its next boundary only when the lower crosses too. Indeed if $f+H<1$ then $g+L\le\lambda(f+H)<1$. If both cross, $g+L-1\le\lambda(f+H-1)$. At saturation use the same argument as on the triangle. Sorting and packing obey the same interval and end-of-cell conditions. This proves the generalized pair inequality.

The spacing bound becomes $J\le3+\lambda=4-h$. Again consider a positive central transfer at separator $k$. The shifted left values are both at least $k-1$. If $v+L>k$, use $u\ge v-1$ and $H\ge L$. If $u+H>k$, use $v\ge u$ and $H-L\le h$. On the right at most one shifted coordinate exceeds $k+1$. If $s+L<k+1$ then $r_0+H<k+1+h\le k+1+\lambda$, writing $r_0$ for the lower entry of that pair. Otherwise $r_0+H<k+1$ and $s+L\le k+1+\lambda(r_0-k+H)<k+1+\lambda$. The two central ranks bracket at most one cell as before, and the outer ranks remain within $[k-1,k+1+\lambda]$. This proves the spacing bound. In addition for positive transfer
\[
  y_i+H+L\in(2k-1,2k-1+\delta_i),\qquad
  \delta_i=4-h-J_i,
\]
because the shifted left sum exceeds $2k-1$ while the right sum is below $2k+2+\lambda$. The slack above $2k-1$ is greater than $H-L$ when $v+L>k$ and greater than $1-H+L$ otherwise.

If $P$ consecutive pairs were all interior the difference of the extreme pair sums would be strictly greater than $4(P-1)-(1+\lambda)=(4-h)(P-1)$. This uses the first upper residue bound $g<\lambda$ and the distinct cells of all entries. The contradiction gives a zero slack in every $P$ consecutive pairs. The same encoder saves one coordinate per disjoint block of $P$ pairs.

**Lower bound, preparation.** Choose $Q>1000qr(m+1)$ prime to $r(m+1)$. With fees $1/Q$ the same bounded monotone prefix sums eventually prevent all transfers, and each pair sum visits every grid residue modulo two. In that regime
\[
                  h/Q\le\delta_i\le 2r/Q .
\]
The lower bound follows from coprimality since $J_i$ is a multiple of $1/Q$. At an odd left sum $2k-1$, the right lower entry must be at least $k+1-(m+1)/Q$, as otherwise the shifted pair boundary transfers mass. Write the right sum as $2k+1+\beta$. Go back $n=\lceil Q\beta/r\rceil$ steps to sum $2k+1-B$ with $0\le B<r/Q<h$. The only pair is $(k,k+1-B)$ because the two residues in neighboring cells sum to at most $1+\lambda$. After the first subsequent step the upper entry is at least $k+1$ and the lower has risen at most $(m+1)/Q$, also when packing occurs. Until reaching $k+1$ the lower has the same speed bound. Thus $n(m+1)/Q\ge1-(m+1)/Q$ and $\beta\ge1+\lambda-2r/Q$, proving the estimate.

**Independent transfers.** In the rest of the proof let $B=h/(100rQ)$. Keep every $\delta_i$ between $0.4h/Q$ and $3r/Q$. Common shifts of the pair sums in $(1/2,1)$ cost a fee in $(1/(2r),1/r)$ and cannot transfer since $H-L=hH>h/4$ exceeds every deficit. As before five suffice to reach any desired common phase, locally continuously.

At cut $i$ set $y_{i+1}=2k+1$ this way. Next use a common shift $1+\lambda-\delta_i-B$ at fee $(1+\lambda-\delta_i-B)/r$. This step also has $H-L>h/4$. The left pair becomes $(k-1,k-B)$ and the right entries are $k+1-(\delta_i+B)/(1+\lambda)$ and $k+1+\lambda-\lambda(\delta_i+B)/(1+\lambda)$. Take the next fee $\eta$ in $(2B,3B)$. The middle residues have sum
\[
                    1+r\eta-B-(\delta_i+B)/(1+\lambda)<1 .
\]
Therefore the transfer is exactly $d_i=m\eta-B>0$. No other cut transfers. In detail the proposed endpoint is $r\eta-B$ past an odd integer, less than $3rB$. A cut in a different residue modulo $P$ is separated modulo two by at least $h$ before the corrections, whose total is below $0.003h$. A later cut in the same residue is below its odd integer since even one intervening deficit exceeds $3rB$. An earlier one is above its whole window. Thus the triangle's tridiagonal change of spacings holds, with $0<d_i<3mB$. These changes preserve the stated deficit bounds inductively. There are again $q-1$ independent directions.

**Independent final crossings.** Choose the fixed total to place $\alpha_1$ at $1+\lambda-h/2$ at the interior parameter choice. Shrink the neighborhood to keep the phase within $0.01h$. Phases decrease by $h$ modulo two with total extra shift under $0.003h$. The phases with index divisible by $P$ are near $2-h/2$. Every other phase lies strictly between $0.48h$ and $1+\lambda-0.48h$. For each of these other indices independently form $z_j=\alpha_j+b_j$ with $B<b_j<2B$. Sort as before and append zero. Consecutive gaps exceed $3rB$, including in a single residue because the intervening deficits exceed that amount. Commonly align to the first point, then take fees equal to consecutive differences divided by $r$. Each is below $h$, so $L=\lambda H$. At a named endpoint its pair sum lies $b_j$ below the odd integer. Every earlier cut of that same residue exceeds its entire window, every later one lies below, and all other residues stay away. Thus no transfer occurs. From the pinned pair $(k_j,k_j+1-b_j)$ the next fee moves the upper entry past its boundary, while the lower stays within its cell to the end. The final coordinates are
\[
 k_j+\frac{\alpha_j+b_j}{1+\lambda},\qquad
 k_j+1+\frac{\lambda(\alpha_j+b_j)}{1+\lambda}-b_j .
\]
They recover each $b_j$ independently, also after a common fee $B$. The same dimension proof now gives the claimed equality, and the saturated initial step again adds one when only the raw total is fixed.



**Finite checks.** The [pulse verifier](fiftynine/_retirement_turn.py) uses the original offset update at rational fees. At $(r,q)=(3,3)$ it starts with actual zero offsets and uses the smaller grid $Q=43$, stopping after a whole period with no transfer. For testing the subsequent controls independently of the duration of preparation it also starts at explicit near-limit pair sums on $(3,1),(3,3),(3,4),(3,8),(5,5),(5,6),(5,12),(7,8)$. These latter starts test the algebra of the controls only. Vary each pulse and each unpinned crossing separately. The [tests](../test_composition59_retirement.py) check every transfer, the fixed total and the rank of the resulting directions modulo 1009 after the further common read. The exploratory seventh-grid searches on the triangle gave at most five interior offsets at $q=3$, and paths aimed at those isolated cells can miss an entire affine direction. The all-size construction instead separates adjustment of the pair sums from adjustment within each pair.

### The same incidence matrix makes two different inversions optimal

Take $q\ge2r$ and set $d=\lfloor q/(r+1)\rfloor$. Use the $q-d$ integer rows
\[
                        e_{i+d}-e_i,\qquad 0\le i<q-d .
\]
They can be installed **unchanged** in two experiments.

1. For the [calibrated interval problem](campaign59_local.md#5-interval-readings-signed-transport-and-changed-weights), feed them the circular prefix counts of $r$ unknown holes among $q$ sites. Each row asks an interval of length $d$. In the kernel the prefix differences are constant on the chains of indices congruent modulo $d$. On the quotient, the original circle makes at least $r+1$ laps. No cut can be supported by only $2r$ jumps, so every hole set is recovered. The cut count there proves optimality among *interval* questions.
2. Take the $q$ lower-entry slacks from the cycle observer, keeping the pair sums separately. Split the slack string into consecutive blocks of the same respective lengths as those $d$ chains. Each block contains at least $r+1$ pairs and hence a zero. Interleave the blocks as the chains in the input to precisely the displayed rows. Now translate each reconstructed block so that its minimum is zero. This removes every unknown constant, and deinterleaving recovers the ordered state. The independent final crossings above prove the rows minimal even among continuous encodings of the slacks when all pair sums are held fixed.

For example with 36 sites and three holes this takes 27 intervals. For the triangle with 36 versions the same 27 contrasts after interleaving, plus 35 independent pair sums, give exactly **62** continuous coordinates at fixed $S$. The two uniqueness mechanisms genuinely differ. Without the zero in each block the continuous reconstruction has a free constant per block. In the discrete problem one may keep every local contrast yet fail upon changing the circular order so the quotient develops a small cut. That gives reciprocal tests for new incidence models before adding any continuous approximation.


### Transfer beyond cycles

Take any isolate-free graph on $n$ vertices with edge relaxation $\alpha_f=n/2$ and integer independence number $\alpha$. Set $k=n-2\alpha>0$. If $k$ divides $\alpha$, write $\alpha=km$ so $n=k(2m+1)$. The [general capacity formula](campaign58_choices.md#two-classical-graph-invariants-determine-every-capacity) reduces on **both** halves of the budget interval to
\[
                        K(j)=k\lfloor(2m+1)j/2\rfloor .
\]
Thus the entire price dynamics is the odd-cycle dynamics at fee $ka$. Truncate the effective fee at one since everything already saturates by $2/(2m+1)$. Conversely any cycle fees used above are realized by dividing them by $k$. The exact dimension formula carries over with $r=n/k$, including the raw-fee correction.

For example, on the ten two-element subsets of five points, join disjoint pairs, giving the Petersen graph. Summing constraints over the regular edges gives $\alpha_f=5$, attained by halves. A pairwise-intersecting family is contained in a star or triangle, so $\alpha=4$. Thus $k=2$. Despite ten vertices it first loses one coordinate at **six** versions, exactly like a pentagon with doubled margin. The capacity experiment identifies these two incidence geometries. Returning to the original physical keys next shows where a graph alone can lose information.

### A rational effective length

There is a sharp extension to **every** $\alpha_f=n/2$ and $k=n-2\alpha>0$. Write $m=\alpha/k,\ r=n/k=2m+1,\ h=1/(m+1),\ P=2/h=r+1$. The effective length $r$ need not be an integer. Divide the capacities by $k$ and multiply each fee by $k$. The normalized capacities are
\[
                 K(j)/k=r\lfloor j/2\rfloor +m(j\bmod2).
\]
The two displacements $H,L$ therefore remain exactly those of the odd-cycle proof, allowing normalized fees up to $k$. Given length and total offset sum, the exact continuous dimension is
\[
          \boxed{2q-1-\lfloor q/P\rfloor
                     =2q-1-\lfloor qk/(n+k)\rfloor}.
\]
The first loss is at $\lceil P\rceil$ versions. For instance the disjoint union of a triangle and a pentagon has $n=8,\alpha=3,k=2$. Its first loss is at five versions. The complete graph on five vertices has $P=8/3$. At eight versions the cost is twelve, improving the thirteen one would get by grouping in blocks of three. The [pulse check](../test_composition59_retirement.py) verifies the independent rank again after projection to exactly the prescribed moments, including synthetic starts at $(r,q)=(2,3),(5/3,8),(13/3,11),(4,5),(6,7)$. It compares the physical sum of the two cycles' capacities with twice the normalized one.

For $0<m<1$ the pair inequality remains unchanged. One step of the spacing proof used $h\le\lambda$. In that case $s+L<j+1$ at separator $j$. Since $j\le r_0\le s<j+1$, packing forces $r_0=j$, so $r_0+H\le j+1$ even here. This proves the same spacing and transfer window estimates. The common shifts cannot transfer for sufficiently large $Q$ since their slack is bounded below by $\min(h/4,\lambda)>0$.

**A moment observer that handles nonintegral periods.** Let $N=2q$ and $d=\lfloor q/P\rfloor$. Retain the moments
\[
              \sum_{i=1}^{N} i^j x_i,\qquad j=1,\ldots,N-1-d
\]
of the ordered offsets $x$, with moment zero already supplied. If two states $x,x'$ agree, their difference has the form
\[
            x_i-x'_i=(-1)^i\binom{N-1}{i-1}p(i),\quad\deg p<d.
\]
Indeed the $(N-1)$st difference annihilates each polynomial of degree at most $N-2$, and the displayed family has the required nullity by Vandermonde rank. This is the same finite-difference identity used in arithmetic signed recovery. Here one needs a **real root count in the order of the offsets**.

Suppose the states differ. Use induction on all ordered packed arrays satisfying the pair and spacing inequalities. Removing an end pair preserves these conditions whether or not the shortened array is reachable. We prove impossibility using just the alternating sign pattern of a nonzero polynomial of degree below $d$, so positive factors at each index do not matter. If either of the first pair of differences vanishes, or if both have the same strict sign, $p$ has a root in $[1,2]$. Remove that pair and divide by the corresponding linear factor. The remaining signs retain the required form after shifting indices. The same applies at the last pair, absorbing a common minus sign. The residual states still differ, since a polynomial of such small degree cannot vanish at all $N-2$ remaining points. As $\lfloor(q-1)/P\rfloor\ge d-1$, induction on $q$ excludes both cases, with $d=0$ immediate.

Both endpoint pairs therefore have opposite nonzero differences. At either endpoint one state's pair interval strictly contains the other's. The contracted interval brackets an integer by packing, so the expanded interval straddles that integer strictly. Let these integers be $a,b$ at the first and last pairs. The expanded intervals have widths at most one. By the pair residue bound both first sums are strictly below $2a+\lambda$, and both last sums are strictly above $2b-1$.

Count the cells visited by the ordered midpoints $z_i=(x_i+x'_i)/2$ on the indices of nonzero difference. Each zero index costs a root. Consecutive indices in the retained list advance at least one cell whenever the differences have opposite signs, since the contracted interval brackets an integer and the expanded interval strictly straddles it. This argument also applies to nonadjacent indices. If an omitted index lies between them, its common coordinate separates the intervals regardless of signs. An integral common coordinate separates the two midpoints strictly, and a nonintegral one occupies a cell no other entry of either state can use in its interior. Thus a failure to advance requires adjacent original indices with the same strict sign, spending a further root in the open interval between them. The roots just charged are all distinct. Consequently
\[
            b-a+1=\lfloor z_N\rfloor-\lfloor z_1\rfloor
                      \ \ge N-1-\deg p\ \ge 2q-d .
\]
But the spacing bound now gives
\[
     (4-h)(q-1)>2(b-a)-1-\lambda
                      \ \ge 4(q-1)+h-2d,
\]
contradicting $2d\le qh$. The moments determine the ordered state. The inverse is continuous by compactness at each fixed length. One can therefore update by decoding, applying the price recurrence and re-encoding.

For the lower bound write $m=A/D_0$ in lowest terms and use a sufficiently large $Q$ coprime to $A+D_0$. Fees $1/Q$ in normalized units have all entries on the $1/(D_0Q)$ grid. Thus every deficit is at least $\rho=1/(D_0Q(A+D_0))$, since $h=D_0/(A+D_0)$ is off that grid. After transfers cease, take a left sum in $[2s-1,2s-1+r/Q)$, which exists on each passage through the odd phase. It need not hit the odd integer exactly. The left upper entry is at least $s$ by packing, and at most $s+r/(2Q)$ by the unit gap bound. To avoid a transfer through two interior entries in cell $s$, the right lower entry must be at least $s+1-(m+1)/Q$ as before. Going back to the right sum at or immediately below $2s+1$ gives the same bound on $\beta$. The extra left error therefore gives $\delta_i\le3r/Q$.

Use the preceding transfer pulses with $B=\rho\min(1,m)/(1000r)$ and $2B/m<\eta<3B/m$. The middle residue sum remains below one since $r\eta<3\rho/1000$. The transfer $m\eta-B$ lies in $(B,2B)$. The tridiagonal changes move each spacing by less than $8B<\rho/2$, so all deficits stay in $[\rho/2,4r/Q]$. Distinct residues of the unperturbed phases modulo two have a fixed positive separation, and coincident ones have index difference at least three. By taking $Q$ large compared with $q$ and the reciprocal separation, all different-residue cuts stay outside the active transfer window. For equal residues the intervening deficits again separate the windows since even one exceeds $3rB/m$. Thus the $q-1$ adjustments remain independent.

Choose the common final phase before the small corrections by averaging over a period of length two. For the $q$ phases spaced by $-h$ the mean count outside $(0,2-h)$ is $qh/2=q/P$. Some open interval avoiding every endpoint gives at most $\lfloor q/P\rfloor$ such indices. Fix an interior point and then take $Q$ large enough to retain positive separation from both endpoints after the corrections. The final crossing construction works independently at each remaining index since consecutive gaps exceed $3rB/m$. It gives the matching lower bound. If only the raw sum is supplied, prepend a saturated fee in original units to add one to the dimension. Graphs with $\alpha_f<n/2$ need different estimates.


### What the original ancestors actually permit

On the four [three-key representatives](campaign58_choices.md#returning-to-actual-ancestors), call the sorted keys A, B, C. They have values 6400, 6408 and either 9468 or 17660. Enumerate every held subset, asking the physical transition at zero charge to verify that its valid versions survive an empty loss. Retain only fixed points. Apply each of seven nonempty losses to each such state, then count **all** newly invalid optional versions, including collateral ones. The full state loses two, three, two under AB, AC, BC. No mandatory version is lost in these seven experiments.

For a prescribed menu of loss sets, $K(j)$ is now the largest valid holding with at most $j$ optional losses in every member of that menu. On each board the results are

| Menu | $K(0),K(1),K(2),K(3)$ |
|---|---|
| All singletons, or AB and BC | $0,2,3,3$ |
| All pairs, any two pairs including AC, or the triple | $0,1,2,3$ |

In the first row drop the redundant final entry. This recovers the star. The second row is a three-loss game. No such tested menu recovers the independent triangle $0,1,3$. In particular the first failure is visible on the exposure axis itself, before taking any price or minimizing a history.

Here is the effect in the [renewal recurrence](fiftyeight/choicesdelay.py) at constant margin $1/12$. Keep eleven mandatory versions. With budget $b$ measure the number of nonterminal steps before first attaining the full surcharge $(11+p)b$, where $p$ is the maximum optional loss. The star still takes $12b+4$ and the independent triangle $8b+2$. With three possible losses and $K(j)=j$ it takes **22 for $b=1$ and $12b+11$ for $b\ge2$**. In twelfths each offset gains one before packing. At steps $0,4,10,11,13,22,23,24,35,36$ the three offsets are respectively
\[
 (0,0,0),(0,0,12),(0,12,18),(1,12,20),(3,12,24),
 (12,21,33),(12,23,34),(13,24,35),(24,35,46),(25,36,47).
\]
After step 23 translation by twelve every twelve steps follows from the integer-translation symmetry. Contact is when the smallest offset first reaches $12b$ and the mandatory horizon covers $b$. The [literal recurrence tests](../test_composition59_retirement.py) start from the original mandatory-only vector. These are renewal prices conditional on being offered the capacities at every step. The physical experiment concerns valid versions at one board state. It does not impose a new repeated-loss tariff on the earlier rotations problem.

## 4. A price of waiting that survives the whole game

Keep the [grouped release game](fiftysix/_partial.cpp) and its 37 archived stocks. Test moves and distinct moved names separately. Independently of the timing of the *surcharge*, compare a hidden second loss with telling it at the first one. Terminal classes are 0 for no loss, $1+c$ for only type $c$, and $3+4c+j$ for first type $c$ followed by target class $j$. For any subset $S$ of the eleven classes add one on paths terminating in $S$. Use the integer encoding $\sum_{i\in S}2^i$, so the planned 144 and 640 are $\{4,7\}$ and $\{7,9\}$.

Let $v$ be the base price and $\delta(S)$ the bit indicating that the optimum increases. Compute the [full coalition table](campaign58_observations.md#price-changes-at-the-first-retirement) by intersecting the bits of tied minimizing successors and taking the union at tied maxima. The [implementation](fiftynine/_retirement_union.py) substitutes [interned 2,048-bit values](fiftynine/_retirement.cpp) into the earlier grouping, preserving partial calendars, optional attacks and displaced-name memory. Distinct seats are the legal initial placements before disclosure. A seat identifier packs the specialized, protected and future masks as base-$2^h$ digits, where $h$ is the retention height. At the first event the last is zero. Every base value and all eleven singleton prices are checked against the earlier archive.

**Theorem for any family of unit surcharges.** For a family $\mathcal F$ define
\[
                      Z=\bigcup_{S\in\mathcal F:\delta(S)=0}S .
\]
Then the least worst regret relative to advance disclosure, if no surcharge is announced until the game ends, is exactly $\delta(Z)$. In the intermediate game with only the first seat committed, it is zero iff some base-minimizing seat $e$ has $\delta_e(S)=0$ for every $S\in\mathcal F$ with $\delta(S)=0$. Otherwise it is one.

Indeed each unraised price forces a base-optimal policy with no path of base cost $v$ ending in that particular set. Doing so for every such set is identical to doing so for their union. Paths of lower base cost absorb one surcharge by integrality. Against an already raised price every base-optimal policy suffices. If all prices rise this argument directly gives zero regret with any minimizing seat. For earlier disclosure take the union test only on the common part of the strategy, which for one seat means that each unraised request can be answered separately after it. Regret one is always attainable.

For all $2^{11}$ possible requests, $Z$ is exactly the complement of the charged singleton classes by monotonicity. Hence simultaneous immunity throughout service is equivalent to **every minimal costly set being a singleton**. A seat works for all separate answers iff its bit table equals the root table. In particular equal popcounts suffice there by inclusion. For the pair 144 and 640 only a new cost at 656 with both individual costs zero can obstruct complete immunity.


### Which charges actually require disclosure?

The two nominated surcharges alone admit a common policy before opening in **every one** of the 148 games. This was the crucial negative control. The whole family reverses that conclusion repeatedly, including examples in which the initial seat can still be fixed ahead of time.

| Timing of second loss | Charge | Increased optima among $37\cdot2048$ | One seat then disclose | Must disclose before seating | Cannot stay blind through service |
|---|---|---:|---:|---:|---:|
| Hidden | Moves | 47,472 | 31 | 6 | 15 |
| Hidden | Names | 50,336 | 31 | 6 | 14 |
| Told | Moves | 51,504 | 31 | 6 | 8 |
| Told | Names | 51,632 | 31 | 6 | 8 |

The last column includes the six from the preceding column. Those six are exactly the first six archived stocks in every row. On ABABA at height three with stock $(1,1,2)$, hidden moves have 1,016 charged sets. Fixing initial seats $8,0,64$ instead charges 1,080, 1,768 and 1,656 respectively. Thus every seat imposes an avoidable extra move for some request. In contrast on ABBA with $(0,1,2)$ at height two, hidden moves have the single minimal costly coalition 1888, comprising classes $5,6,8,9,10$. Seat 4 preserves all 64 charged requests and every uncharged request when told after seating. Every one of those five classes can be avoided individually at the base optimum. No single policy can avoid them simultaneously on all price-attaining paths. Any four of the five can. On ABBA with $(0,2,1)$ the two costly singletons 4 and 8 already explain every charge under both timings and both objectives.

**Exact communication price.** Suppose a single label about the surcharge is sent before opening and nothing else is disclosed during service. A correct policy must attain the price that full advance knowledge would give. Then the minimum number of labels for all requests equals the number of inclusion-maximal uncharged sets. Distinct maximal sets cannot share a label since their union is charged. Assign each uncharged set to any maximal extension and each charged request to any label. A policy optimal on a maximal uncharged set has the required price throughout its assigned family, proving sufficiency. More generally, for a restricted request family the answer is the smallest collection of maximal uncharged sets whose downsets cover its uncharged requests, with at least one label. This isolates what survives before the union test and gives a direct link between the incidence, fold and search formulations.

For the same 37 stocks the exact numbers of labels have the following distributions. A table entry counts stocks.

| Second loss | Objective | 1 | 2 | 3 | 4 | 5 | 7 | 11 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Hidden | Moves | 22 | 4 | 0 | 4 | 1 | 5 | 1 |
| Hidden | Names | 23 | 2 | 6 | 1 | 0 | 5 | 0 |
| Told | Moves | 29 | 1 | 7 | 0 | 0 | 0 | 0 |
| Told | Names | 29 | 7 | 1 | 0 | 0 | 0 | 0 |

For example hidden moves on ABABA need eleven labels, or four fixed-length bits. The maximal uncharged masks are $167,399,455,895,1167,1223,1407,1663,1807,1847,1879$. Telling the second loss cuts the required alphabet to three. Hidden moves on ABBA with $(0,1,2)$ need five labels, one for each possible omitted class from 1888, despite admitting a common initial placement for all questions.

### One message before learning the objective

Suppose the stock is fixed, but which of these four games will be played is disclosed **after** the only message concerning the surcharge. One might expect a further price for simultaneous compatibility. On **every one of the 37 stocks** the minimum alphabet is just the largest of the four individual counts.

To check this, for one game and maximal uncharged set $M$, define the message coverage $E(M)$ as all charged requests together with the subsets of $M$. A legal simultaneous message is exactly a subset of some
\[
                            \bigcap_{i=1}^{4} E_i(M_i).
\]
Indeed the uncharged requests assigned to the message in game $i$ must have uncharged union and hence fit inside some maximal uncharged set. Once the game is disclosed the corresponding individual policy suffices. These four decisions need not be the same physical move.

For each request form the set of covering four-tuples, discarding duplicates and strict supersets. Hitting every remaining set is sufficient and necessary. The [exact recursion](../test_composition59_retirement.py) selects a smallest surviving set, tries each tuple in it, and removes all requests covered by that tuple. On ABABA there are 264 tuples and 14 minimal obligations. Eleven tuples suffice. On ABBA at $(0,1,2)$ the corresponding numbers are 135, ten and five. The largest individual requirement is an independent lower bound. Thus potentially incompatible sets of policies admit a simultaneous encoding here without the same elements of their individual alphabets having to agree.

### When the messenger does not know the stock

Now disclose even the stock only after the one message. The receiver can pick a separate policy for every disclosed game. The sender must use the same encoding of the 2,048 requests for **all 148 games**. The minimum rises from eleven to **sixteen labels**, still exactly four bits.

For a lower bound take the following sixteen requests.
\[
112,\ 140,\ 200,\ 392,\ 600,\ 808,\ 840,\ 992,\ 1360,\ 1504,\ 1616,\ 1760,\ 1800,\ 1840,\ 1856,\ 1952 .
\]
For each pair there is some one game in which both are uncharged and their union is charged. Thus no label can contain two of them. The obstructing games may differ between pairs.

For attainment sort distinct lists of minimal costly masks lexicographically as in the [label test](../test_composition59_retirement.py). Omit all games with a single maximal uncharged set, since their coverage is universal. The remaining sixteen columns have
\[
 3,3,2,2,2,2,3,7,11,4,2,3,2,3,4,5
\]
choices, each numbered from zero in increasing order of maximal uncharged mask. The following sixteen rows of hexadecimal digits specify the choices in each column. Only the **row index** is transmitted.

    1201012102000001
    2201112252010112
    2210100373111112
    1200100363120001
    2200111041011234
    0011000673011112
    1200000593120223
    1200012100010223
    0110100433101230
    0100111410100001
    2200112222000200
    0000111011000001
    12010006a3121004
    22101116a3121234
    1200100333100220
    1210110483121223

For each row intersect the sixteen selected coverages. Their union is all 2,048 masks, checked directly as bit sets. Send the first covering row and use an optimal policy for its chosen maximal uncharged set when the game is disclosed. This needs neither the actual surcharge during service nor a fixed common first seat across different games. The certificate checks every obstruction pair and every message without relying on the procedure used to find the code.

## 5. Transfers and limits

A prediction failed in both directions. The original 144 and 640 requests share even a full policy everywhere. Requiring simultaneous protection against all surcharges exposes genuine conflicts and can cost eleven labels on one game. Postponing the timing and objective announcements still adds **zero** on every fixed stock. Postponing the stock itself adds five to the worst alphabet. A new menu should price **when** a question becomes public separately from how many answers it has.

* In the [rooted triple experiment](campaign59_coded.md#closing-the-unrestricted-stock-problem), deletion of a set of questions certifies a new obligation common to every feedback tree. Here deletion of an admissible set of terminal classes certifies an unavoidable surcharge. Transfer the first test back by deleting whole sets of possible first seats, then asking for a second message after the physical loss. A one-label answer still has to work on the 144/640 control.
* The same differences invert [hole counts](campaign59_local.md) and ordered slacks under different constraints. This predicts a concrete failure test. Delete one comparison and ask which missed component can still be anchored by an integral offset, keeping the fixed length and **clipped** total. In the reverse direction, let the hole incidences move and preserve only their moments until the first pair loses the ordering required for inversion.
* No unrestricted-width polynomial deadline algorithm or hardness conclusion follows from §2. The moment theorem uses graph edges, equal multiplicity and fractional independence number exactly half the vertex count. The original physical losses are checked on their actual menus. Iterating one such menu independently is a separate mathematical model. The universal code concerns the given surcharge classes, archived stocks, two timings and two objectives. It does not pay for changing a seat already installed.
