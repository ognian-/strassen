# LVIII · What survives withdrawal, projection and a change of customer?

[Forecasts](fiftyeight/calibrations.md) · [Study protocol](context/README.md) · [LVII starting points](campaign57_calibrations.md) · [Experiments](../test_composition58_calibrations.py)

A test may be cheap in a list of independent measurements and prohibitively expensive once a reader must survive the removal of one of them. A shared sign across the large branches of a formal projection can rule out a whole proposed family without determining any of its coefficients. In the prefix problem the uncertainty left by a single wrong reply costs $\Theta(\sqrt h)$ extra rounds even though the same leading rate $2/5$ survives.

## A bounded polynomial rules out the vanishing fifth form

[Projection and notation](campaign56_vanishing.md) · [Two slow scales](campaign57_calibrations.md#when-the-quadratic-multiplier-vanishes) · [Chart intersections and volume calculations](fiftyeight/calibrations_algebra.py) · [Records](../artifacts/campaign58/calibrations_algebra.json)

**Under the LVI quartic usage rule the case $M=0$ is impossible.** This includes both slow mixed alternatives of LVII. We only need the fifth, seventh and eleventh identities. Any lift meeting all five has these three. These are formal polynomial identities, including at inputs where the values are nonzero.

Use the LVI finite projection with independent directions
$(e-a,r,n,d-y,u-y,F,G)$ scaled by $t$. Write $a_0,e_0,d_0,u_0,Y$ for the original unscaled arguments, and $a,e,d,u,y$ for their scaled limits. We recall the ingredients needed here. All arguments are $O(t)$. A polynomial of the inputs bounded on **every** branch in the generic direction is constant. Indeed its monic norm polynomial over the base has polynomial coefficients by integrality and normality. All coefficients are bounded in the generic direction, hence constant. A nonconstant input polynomial cannot satisfy such an equation. Subsequences suffice in these arguments. The known constant $c$ of the bounded-$Y$ type I branches is zero.

Assume $M=0$. Then the formal fifth polynomial $J$ has degree at most four. The possibilities are as follows.

* On type I we have $a_0/t\to a\ne0$, $e_0/t\to0$, $Y\to0$. The identity $e_0^3(e_0+2)(a_0+1)^2+1=J$ gives $e_0=O(t^{1/2})$. The eleventh equation has nonzero transverse derivative $8du^8 n$ in the notation of LVI. Its first-order estimate gives $Y=O(t^{-1/2})$ even if that first coefficient vanishes.
* On type II, $Y$ stays bounded, $e_0/t$ has nonzero limit, and the same fifth identity gives $a_0=O(1)$.
* The remaining branches have $Y$ of order $t$ and $a_0^2-1=O(t^{-2})$ by reading seven. At least one occurs, since otherwise $Y$ would be bounded globally. The eleventh equation forces $u=0$ or $d=0$ at the scaled limit, and $a=0$. On either chart all remaining arguments vary freely. In particular $e$ and $y$ are independent.

Write $\sigma\in\{-1,1\}$ for a limiting value of $a_0$ on a large branch. Then $J_4=(\sigma+1)^2 e^4$ **identically on its free chart**. The two possible restrictions, $0$ and $4e^4$, disagree already on $a=u=d=0$. Thus there is one sign for all the large branches, even if both types of chart had occurred. This uses all mixed coefficients. In nine variables the quartic restrictions have 210 coordinates each, 126 in common. Requiring both $e$ and $y$ leaves 28, 28 and 21 respectively. Agreement on just the pure axes would supply much less information about the quartic.

Now use
\[
                            (a_0-\sigma)Y^2 .
\]
It is bounded on type I by $O(t)\,O(t^{-1})$, on type II by boundedness of both factors, and on every remaining branch by $O(t^{-2})\,O(t^2)$. This contradicts nonconstancy. Keeping the full factor $a_0^2-1$ would have left a power of $t$ on type I. Identifying the common sign allows us to discard precisely that growth. The argument does not eliminate $M\ne0$.

## The price of a quotient direction

[Cubic leaders at two priorities](campaign55_coflags.md#the-cubic-gap) · [Common elimination order](campaign56_crossword.md) · [Volume proof](campaign53_atlas.md#integer-certificate-of-the-volume-tests) · [All omission costs](../artifacts/campaign58/calibrations_algebra.json)

A separate question concerns the 37 equal flags from the **cubic** problem. The zero-based indices refer to the 44 original pairs. Work in a fixed total-degree priority. Let $V$ denote the substituted degree-fifteen coordinate and $\mathcal A$ the span of cubic products in the three other coordinates and the inputs, allowing constants and shorter products. Let $d$ be the dimension of the span of the five readings modulo $\mathcal A$. Each reading has degree at most twelve after substitution. Each has a representation $A+VB$, where $A\in\mathcal A$ and $B$ has formal cost at most two, possibly using $V$. Also $V\in\mathcal A$ by its actual definition.

Take $d$ independent images and echelonize their multipliers $B$ modulo constants after substitution. A dependence would put a nontrivial combination of their readings in $\mathcal A$. Each resulting multiplier has a distinct nonconstant leader. Its product by the leader of $V$ must occur as a leader of some $A$, since its degree exceeds fifteen. Form the multiset of leaders of the raw products defining $\mathcal A$ above that degree. Each distinct word divisible by the leader of $V$ offers one quotient. Each *surplus copy* of a repeated word can supply at most one more, by row reduction. Indeed choose one representative row per distinct word. Those give independent pivots even after reduction, and products starting at degree fifteen or below cannot supply a higher pivot. This bounds $d$ by the number of quotient words plus the surplus.

For a maximum degree of the other three coordinates at most seven the multipliers can always be taken in their algebra alone. Even $V^2$ has degree thirty, higher than $V$ times any old quadratic or an old cubic. The higher powers and coefficients of $V^2$ must first vanish after substitution. Thus the quotient leaders are actually available at cost at most two in the smaller algebra. At zero surplus test each singleton and pair, pricing at two even when a lower price might be available. Traverse the five readings in increasing leader order. Keep the $d$ first independent images. Subtract their combinations from later dependent readings, retaining those $5-d$ leaders in $\mathcal A$ at price three.

**Test the actual graph.** In the common scale six place each input and remaining coordinate leader at six times its exponent vector, each surviving reading at twice its exponent, and each required quotient at three times its exponent. The normalized seven-dimensional integer volume must be at most $6^7\cdot3^3=2^7 3^{10}$ whenever the remaining three coordinates have a triangular cubic definition. This holds immediately when $V$ comes last. For rows 16–20 it comes third, but the prior degrees are only three and five. In the definition of the fourth coordinate its degree bound excludes every $V$ term with nonconstant partner, because products without $V$ have degree at most fifteen. A constant times $V$ can be replaced by its own definition. The ordinary bound therefore holds there as well.

For rows 1–5, $V$ comes third after degrees three and seven. The last coordinate may actually require a nonconstant multiplier of $V$. The previous degree comparison still excludes $V^2$. Expanding $V$ by its definition gives formal cost at most five in the other variables. The graph bound with no further assumption becomes $6^7\cdot3^2\cdot5$ in those five rows. Applying the cubic threshold there without a new definition would overstate the obstruction.

Across 586 different hull computations the zero-omission test excludes $d=0$ for 34 flags. Only indices 3, 4 and 5 survive it at the larger graph bound. Among 17 flags permitting the direct quotient pricing, 160 of the 310 one-omission combinations pass before adding the quotient and 154 after. For two omissions the corresponding counts are 728 and 705 out of 940. The change is real even on a single flag. At index 34 with readings 9 and 11 omitted, the volume goes from 7,506,432 to 7,786,368, crossing the 7,558,272 cap. The test by itself does not remove an entire flag.

### A necessary cancellation at index 34

Here is a further coefficient test where the highest terms in **two** orders matter. Using subscripts for homogeneous degrees, normalize the actual coordinates $P,Q,R,V$ to have respective leaders
\[
 u^2y,\quad u^3y,\quad u^5y,\quad u^{12}y^3 .
\]
Write $p=P_3,q=Q_4,r=R_6$. The two orders prioritize $u$ and $y$ respectively. In particular $p,q,r$ have degree exactly one in $y$. We prove that **$pq=Jr$ for some linear form $J$**. Matching just the two leading monomials of $pq$ and $yr$ would lose this condition on every coefficient.

Suppose it fails. In the definition of $V$ the only products above fifteen are $R^3,QR^2$ of distinct degrees 18 and 16. At fifteen only $PR^2$ occurs. Hence $V_{15}=pr^2$. The available nonconstant quotient leaders are $u$ and $u^3$, with no surplus. Therefore $d=1$ or 2. A linear multiplier forces $q=pL$ for a linear form $L$, from cancellation at 16. A cubic-degree multiplier forces $r=pC$ with $C$ the normalized degree-three part of that multiplier, from cancellation at 18. Both $L$ and $C$ when present are independent of $y$.

**Both directions cannot occur under the assumption.** If $d=2$, subtract a constant multiple of $V$ to normalize the degree-one multiplier to $L$. In $V-PR^2$ the only possible degree-fourteen contribution is a multiple of $q^2r$. In $VL-QR^2$ the degree-fifteen residual must be cancellable by $pr^2$. Thus
\[
          E=Q_3-LP_2=p\left(\alpha+\beta L^3/C\right)
\]
for constants $\alpha,\beta$. On the other hand a cost-two multiplier of substituted degree three can have cubic part only in the span of $p,E$. To see this, list old quadratic products in decreasing degree. Above degree seven the leaders are distinct. At seven only $PQ$ and $R$ times a linear form could cancel, which the assumption excludes. At six $R$ and $P^2$ have distinct leaders. At five the products $Q$ times an input have distinct leaders. At four one can subtract $PL$ from $Q$. This proves the span assertion. Every element of that span is $p$ times a rational function independent of $y$. It cannot equal the nonzero $C$, since $p$ has positive $y$-degree.

**A single direction must pay for reading eleven.** At $d=1$ only omissions 5 or 7 pass the volume test, for either quotient. Thus reading 11 has its degree-twelve part represented by an old cubic. Above twelve the only possible cancellation is $PQ R$ against $R^2$ times a linear form at thirteen, again excluded. At twelve $R^2$ has the largest $u$-leader and cannot enter. Only $P^2R$ and $Q^3$ remain, and their leaders must cancel. Therefore
\[
                      p^2r-q^3=\gamma d_0^2u^8 y^2,\qquad \gamma\ne0 ,
\]
where $d_0$ here names the input letter $d$, distinct from the quotient dimension. If $r=pC$, compare the cubic and constant coefficients in $y$. With $p=p_0+p_1 y$ and $q=q_0+q_1 y$ these give $C=(q_1/p_1)^3$ and $q_0=p_0 q_1/p_1$ over the real rational function field. The difference would vanish identically. Thus only $q=pL$ remains. Then $p^2$ divides the monomial, so $p=u^2y$, and
\[
                          r=pL^3+\gamma d_0^2u^4 .
\]

**The actual definition of $R$ cannot give this last term.** Put $A=P_2$ and $B=Q_3$. Among cubics in $P,Q$ and inputs the products above nine have distinct leaders. A degree-nine cancellation requires $P^3$ against $Q^2$ times a linear form. If absent, the only possible degree-eight cancellation uses $Q^2-PLQ$. When this term occurs, cancellation of its degree-seven part by $PQ,P^2$ times the available factors requires $L(B-LA)$ divisible by $p$. Hence $B-LA$ vanishes at $y=0$. All remaining products there have degree at most five after substitution, and so does $Q(Q-PL)$. That contradicts $r|_{y=0}\ne0$.

If the degree-nine cancellation occurs, $L^2$ divides $u^2y$, forcing $L=u$ with the normalization above. Rescale $R$ to make the coefficient of $P^3$ one. This can change $\gamma$ to another nonzero constant. The terms of degrees at least eight come from
\[
               P^3-yQ^2+I Q^2+J' P Q ,
\]
where $I$ is constant and $J'$ linear. Write $D=Iu+J'$. Vanishing at degree eight gives $2B=3uA+u^2D$. At degree seven divide by $p=u^2y$ before restricting to $y=0$. The degree-seven products from $P^2$ times an input and $PQ$ then vanish on restriction, as does the contribution from $Q_2$. With all letters now restricted the remaining equation is
\[
  0=3A^2-B^2/u^2+2 I uB+J'(B+u A)
    =\tfrac14(A+uD)(3A+uD+2Iu^2).
\]
On that same restriction the degree-six term is $A^3+I B^2+J' A B$. The first factor gives $B=uA$ and term zero. The second gives $B=-Iu^3$ and term $(A+Iu^2)^3$. Neither can equal a nonzero constant times $d_0^2u^4$. This proves the required degree-thirteen cancellation condition. Whether a lift exists **with** that cancellation is still open.

## Eight writes still fail on the first concealed alphabet

[LVII equality theorem](campaign57_readloop.md) · [Actual list intersections](campaign57_readprivate.md) · [Local enumeration](fiftyeight/calibrations_decoder.py) · [Receipts](../artifacts/campaign58/calibrations_decoder.json)

With twenty transmitted positions and one erasure, **four reads remain necessary through eight writes**. As before two writes attain four. At nine writes a saturated list can have overlapping checks. The change at nine is sharp for this local obstruction. Whether the overlapping construction can be extended over all actual lists is open.

Suppose three reads suffice. Work first on one saturated 16-list. The LVII equality classification in characteristic three gives four checks, with four symbols assigned to each. Short supports have five positions, long ones six. The check incidence graph consists of trees with one short check and unicyclic components of long checks. In a long block $j$ the restriction of any column assigned elsewhere is zero or a multiple of the six-entry vector $1/g_j$. In a short block it is zero. Indeed columns assigned elsewhere annihilate the whole corresponding summand of the dual space. At eight writes two different long blocks cannot both have this nonzero restriction on the same foreign column. They share at most two positions, so their union costs at least ten.

**Short supports.** On a short check multiply transmitted coordinates by the entries of its check vector. Up to nonzero row factors the four local readings are four distinct pairs out of ten, by complementing if necessary. Their matrix with the all-ones check has full rank. For each of the 210 choices solve the four dual systems over $\mathbb F_3$, one right side per requested symbol and zero total. Exactly 180 choices have full rank. At each position take the largest support of a solved column using it. The minimum over positions is four in 60 cases and five in 120 cases. Thus a shared position would require some column with at least four short positions and an additional five outside from the neighboring long block. This excludes every nontrivial tree.

**Which loops remain?** The projection of the sender onto any long support has dimension five. Its only supported check is the given one, by the intrinsic small-check theorem. Four local symbols cannot span five dimensions. Some foreign column must therefore activate all six positions. Every neighbor of this check has to own that column, since otherwise a second foreign block is activated. Thus each long check can have only one neighbor. The only possible loop is an isolated pair sharing two positions $y,z$.

**An integral obstruction at that pair.** Each long block has a primitive integral check $g$ on the six positions. For each symbol the two actual three-entry complementary readings differ by an integral multiple of $g$. Their supports are full on their respective sides already modulo three. Indeed local rank is at least five over the rationals by reduction, so the supported check space has dimension one. Each multiple is a unit since a partial reading gives one on its own integral column. Flip signs and take the side containing $y$. In the coordinates multiplied by $g$ the four local rows are triples containing $y$, followed by the all-ones check.

Number $y,z$ by 0,1. Let $b$ span the local right kernel with $b_0=1$, and take the four particular solutions $v$ for the local data, normalized by $v_0=0$. The kernel has six nonzero entries, all one modulo three. If $U$ is the vector of six weighted values for an owned column, then $U=v+t b$ with $t=U_0$. With $b'$ the corresponding kernel of the opposite check $g'$, every active column must have the same ratio
\[
 R=\frac{U_0}{U_1}=\frac{g_0 g'_1}{g_1 g'_0 b'_1}.
\]
It reduces to $-1$ modulo three by the nontrivial return on the two-check circuit. If $v_1=0$ the column must be inactive since $1/b_1$ reduces to $1$. Otherwise it activates all six opposite positions and can have at most two additional private entries. Consequently $t$ must be among $-v_j/b_j$ for $2\le j<6$.

The checker enumerates all $\binom{10}4$ sets of triples. Of the 180 bases, retain only the above candidates yielding integral $U$ and a common ratio for all active columns. With zero or one extra position none survive. With two extra positions twelve bases have $R b_1=1/2$ and twelve have $R b_1=2$. In all 24 cases $R=-1$, $|b_1|\in\{1/2,2\}$ and every active column has $|U_0|=|U_1|=1$. Both blocks therefore have unit absolute check weights at both common positions, by integrality of the original columns. The ratio formula gives $|R|=1/|b'_1|\ne1$, a contradiction. This final unit test matters. The products of two candidate values of $R b_1$ can equal one.

**From disjoint supports to disjoint writes.** Complementary short checks can have an extra nonzero integer entry at a foreign position invisible modulo three. Any two check lifts from the same short group must be proportional. Otherwise take a nonzero combination killing one of the five positions, divide by the content and reduce modulo three. A nonzero check would then lie in four positions of the group and at most two foreign positions. This contains no whole group. If their common lift has a foreign entry, take the heavy column found above for that foreign position. Its restriction in the present group must be nonzero to kill the lifted check. But the four actual large-side triples are supported entirely here. Their joint kernel has dimension one with all five positions nonzero, since its reduction has generator $1/g$. This would cost at least $4+5$ writes. Hence the lifts are entirely local. The check and the four triples have full rank, forcing every foreign restriction to vanish integrally.

This recovers exactly the physical hypothesis of [the LVII persistence and final triple argument](campaign57_readprivate.md). In particular the bank forced to contain $4,9,11$ fails on the actual list $4,\ldots,11$. These positions are the missing simultaneous obligations in any attempt to pay only for full windows. The reverse control at nine writes attaches a path on $0,\ldots,4$ to triples $056,057,058,069$ on $0,5,6,7,8,9$. Append both all-ones checks on their respective supports. The square determinant is a unit. The checker inverts it, discards the check columns and tests all ten erased positions. Two copies give the twenty-position control.

## Certifying only the unresolved suffix

[Batch model](campaign57_calibrations.md#certify-the-last-positive-and-vary-the-chain-length) · [Reader and withdrawal search](fiftyeight/calibrations_prefix.py) · [Exact trials](../artifacts/campaign58/calibrations_prefix.json)

For the one-error prefix problem the worst batch count with the original $2h+7$ read budget is now
\[
                            2h/5+\Theta(\sqrt h).
\]
The same order holds even if two fixed transverse parity tests are also available. Bounded excess is impossible. The constants in the second term remain open.

Set $B=\max(5,\lceil\sqrt h\rceil)$. After proposing $t$ prefix bits on $q$ reads keep $s=2t-q$. Let $d$ count the letters still awaiting a second test, starting at the last proposed one if any, followed by its trailing zeros. With no pending one, count only the pending zeros. A letter strictly before this region is trustworthy. If it were false the first fault was already needed to create it. A later positive could then never have occurred. When a batch proposes multiple letters, its reply must agree with the **entire** pattern for that proposal. A false earlier bit followed by a positive in the same batch would already require two errors. Each proposed bit has its own one-child test.

1. Until the buffer reaches $B$, use singles. While at least $9B$ letters remain, maintain $d\le s$. With $d\le s-4$, ask full levels of depth two if $s=B$, three otherwise. This advances two or three letters on three or seven questions and changes $s$ by $+1$ or $-1$.
2. With $d>s-4$, ask one-child tests down a chain of zeros, starting at size one, doubling after every all-negative batch and capping at $B$. A negative batch of size $k$ raises both counters by $k$. A positive at position $j$ advances $j$ letters, changes $s$ by $2j-k$, resets $d$ to one and ends this episode.
3. Before any new batch with $d\ge3B$ repeat the **first** $B$ tests in the pending region in parallel. On agreement reduce both counters by $B$. This checks the pending positive and some following zeros, or a segment of unresolved zeros. Matching responses prove each successive bit because one of the two answers is truthful. The rest of the same chain continues without restarting. When fewer than $9B$ letters remain, repeat all pending tests once and use the LV paired ending.

The counters obey $d<4B$ and, after bootstrap, $s\ge B$. Indeed, absent a partial check, the chain has accumulated at least $k-1$ spare units before its positive batch. With a partial check it retains at least $2B$ just after that check. Thus either kind of positive leaves $s>B$. A full level step also preserves the two invariants. Between successive depth-two batches there is a depth-three batch since partial checks leave at least $2B$.

An impossible or invalid main reply spends the fault and certifies the current tentative prefix. In particular a previously false prefix would have given only truthful negatives, which form a possible pattern. The rejected batch cost at most $s+1$, so read one remaining prefix bit singly and finish truthfully. On a mismatched **verification** of $k$ tests restart truthfully at $i=t-d$. The excess already spent above twice that restart position is
\[
                            2d-s+k\le d+k<8B.
\]
There are enough remaining letters to pay this excess in singles. The last main batch started with at least $9B$ letters left and advanced at most $B$. If no main batch occurred there is nothing to recheck. After paying any excess, process each five trustworthy new letters by complete two- and three-level batches for ten questions and use singles on the remainder. The truthful four suffix reads fit. The small final paired stage retains the earlier third-read rule for a disagreement and the seven-read suffix on the undisturbed path.

Each chain episode after a positive requires $B-O(1)$ new letters before it can start again. Even a very long episode advancing $r$ letters takes at most $2r/5+O(1)$ batches. Before the cap, doubling costs $O(\log(r+1))$ batches with bounded excess over $2r/5$. After the cap, each all-negative batch consumes at least five letters. At most $h/B$ partial checks occur, each permanently certifying $B$ letters. With the full-level count above, even the late restart costs only $O(B+h/B)$ excess batches. The replay uses $B=\max(5,\lfloor\sqrt h/2\rfloor)$, also of the required order, on all seven-letter words and selected structured words through height 120. It includes 4,741 flips and 4,741 invalid symbols, also in verification and at the last possible query.

For the converse, fix the hard suffix of LVI. Fix the two transverse answers in a nonempty joint fiber of two fixed affine Boolean functionals. Eliminate by **rightmost** pivots. Each pivot bit depends only on earlier free bits. Thus every prefix cylinder on this fiber is a free prefix cylinder, empty or constant. There are at least $h-2$ free bits. This argument also applies directly to two tests $x_i\oplus f_i(x_{<i})$ at distinct positions, including nonlinear $f_i$. The four fibers tested at height seven give 37, 35, 43 and 37 distinct restricted sets. The six required suffix reads and the same cut inequality $4(h-2)\le2h+1+5R$ give $R\ge\lceil(2h-9)/5\rceil$. Arbitrary adaptively chosen transverse questions are outside this bound.

## The square root is necessary

[Embedded rank and sharp cuts](campaign56_roundlimit.md#why-the-number-of-patterns-understates-the-obstruction) · [Independent cylinder tests](../test_composition58_calibrations.py)

A matching converse changes the interpretation of the extra rounds. A single error can keep an **entire second subtree** possible while the reader works efficiently on the first. This forces either a frequent loss of efficiency or a large unresolved subtree.

Fix the suffix. Work on the full binary prefix tree of height $H=h$, or the reduced tree of height $H\ge h-2$ just constructed. Even questions on either child cylinder are allowed. The transverse questions now have fixed answers. Start with the entire tree. After every batch retain one full binary tree embedded among the leaves that agree with the answers so far. Its root can move down and its edges can be subdivided. A cylinder is constant on this tree or cuts one of its edges. The truthful answers partition the leaves according to the components left by the cuts.

Let the current height be $a$. Choose an answer allowing the largest embedded height $a-k$ and retain such an embedding. The LVI cut lemma gives $m\ge2^k-1$ for the number of questions $m$ in the batch. Charge
\[
             s=m+5-4k\ge0,\qquad S=2h+7+5R-4H ,
\]
where $R$ bounds the rounds. At termination the height must be zero. Thus total slack along this truthful path is at most $S$. A batch is tight precisely when $s=0$, so $(k,m)$ is $(2,3)$ or $(3,7)$. In a tight batch every question cuts a distinct proper edge. The equality case of the cut lemma ensures that the root component has height $a-k$. All its leaves say no to every question.

**First batch of a tight run.** Put $r=a-k$. Consider the $2^k$ subtrees of height $r$ at depth $k$ of this embedding. Call one clean if no query cuts strictly inside it. The edge leading to it does not count. There are $c\ge1$ clean subtrees. There exist a clean one $U$ and a different one $V$ such that every leaf of $V$ answers within Hamming distance one of the common response of $U$.

* If $c=1$, every other subtree has exactly one internal cut and there are no other queries. Take any other subtree for $V$.
* Otherwise at most $c-1$ cuts can separate the clean subtrees, since each dirty subtree uses at least one internal cut. If two clean subtrees have the same responses we are done. If all are different, these $c-1$ cuts produce exactly $c$ components containing clean subtrees. Two adjacent components give the requested pair, since their responses differ on just the edge separating them.

Give the response of $U$ and retain $U$ itself at full allowed height $r$. Every leaf of $V$ remains possible with at most one flip. In every subsequent tight batch of this run use the root response, retaining a maximum embedding inside $U$. Every query cuts properly within that embedding. A cylinder meeting both $U$ and $V$ contains all of $U$, so none of these cuts can meet $V$. All its leaves therefore still fit with the original error allowance.

**Accounting on both histories.** If the subsequent tight batches of the run lose height $d$, and slack $j$ had already been consumed when it began, the resource already consumed, questions plus five times rounds, is $4(H-r+d)+j$. At this same transcript the algorithm must still be able to identify all of $V$, even with truthful responses from now on. Applying the rank adversary on $V$ requires at least $4r$ more on some continuation. Thus $4d\le S-j$. This holds separately at the end of each run, even though we next continue the main adversary inside $U$.

Non-tight batches number at most $S$ and lose at most $4S$ total height, by $k\le3+s$. The initial slacks of the tight runs are distinct integers between zero and $S$. The first batch in a run loses at most three. Thus
\[
           H\le4S+\sum_{j=0}^S\left(3+\frac{S-j}4\right)
             =\frac{S^2+57S+24}{8}.
\]
In particular $S\ge(\sqrt{3153+32H}-57)/2$. For the original question,
\[
                 \liminf_{h\to\infty}
                 \frac{R(h)-2h/5}{\sqrt h}\ge\frac{\sqrt 8}{5}.
\]
The same leading inequality holds with $o(\sqrt h)$ extra reads and $o(\sqrt h)$ additional independent fixed transverse parities. Each extra read costs one unit in $S$, each excluded pivot costs four. This proof uses a flip, so this conclusion concerns the model allowing flips. Invalid symbols alone would require a separate argument. The finite check tests all proper left and right cylinder subsets of sizes three and seven at height three, including those for which the rank decrease is smaller than the ideal one.

## Two withdrawals before the budget

Keep the four physical bills of [LVII](campaign57_calibrations.md#withdraw-one-address-before-disclosing-the-budget), including the subsequent erasure and the designation of primaries. Buy a prefix $P$, lose any subset $D$ of size at most two permanently, then learn the budget. The survivors must all be used. The counts at the last feasible prefix sizes are as follows.

| Restriction | One withdrawal, previous length | Two withdrawals | Number there | Longest with a common designation |
|---|---:|---:|---:|---:|
| Direct | 5 | 4 | 74 | 3 |
| Single supplier | 4 | 3 | 68 | 3 |
| Best in both | 2 | 2 | 18 | 2 |

Store all masks $(m,p)$ of chosen and primary addresses. For each $(D,\text{budget})$ require $m\cap P=P\setminus D$. Each failure excludes all extensions, so recursion over increasing addresses is exhaustive. Choose the paid primary bits $t$ on $P$ before the loss. Minimize over $t$ the maximum over these contexts of the least Hamming distance from $p$ on $P\setminus D$. All 74 longest direct prefixes need **exactly one** change. Twenty of the 68 longest single-supplier prefixes and sixteen of the eighteen best-both prefixes need none. The [witnesses](../artifacts/campaign58/calibrations_prefix.json) include one physical completion per context at each observed price. Their primary matrices have integer inverse. In the remaining coordinates each column of the spare block has gcd one. This is the Bézout test for reconstructing any lost primary. The four compulsory addresses are still added on completion. The earlier 44 construction, 49 question and 50 and 54 exclusions are unaffected.

## A fifth invertible sign cell is compulsory

[Previous floor](campaign57_voidcells.md) · [Census](fiftyeight/calibrations_cells.py) · [Gauge reduction](fiftyeight/calibrations_classes.py) · [Ideal tests](fiftyeight/calibrations_lifts.py) · [Lists](../artifacts/campaign58/calibrations_cells.json) · [Classes](../artifacts/campaign58/calibrations_classes.json) · [Elimination](../artifacts/campaign58/calibrations_lifts.json)

In the minimal rational, unmarked dimension-sum-sixteen question the $5\times3$ and $4\times4$ rectangles, and transposes, now require **at least five** invertible sign cells. There is no existence claim at five.

Use the same full affine orbits and signed channel tests as LVII, retaining exactly four invertible cells. The four stage counts agree with the corresponding earlier weighted census, including 645,765,120 and 469,217,280 placements after the common-sign test. Keeping representatives and column translates leaves 247 and 799 actual lists. Reorder rows to start on a singular edge, then apply the earlier magnitude and parallel-pair tests. Three more of the first kind fail.

For the remaining **scalar** equations a further symmetry is available. If $H_{ij}$ is the sign block, send it to $S_iH_{ij}T_j^\top$ with independent signed permutation matrices of order two. Send $p_i,q_j$ to $S_i p_i,T_j q_j$. Each equation $p_i^\top H_{ij}q_j=1$ survives, and the complementary product using $(p_1,-p_0)$ and $(q_1,-q_0)$ is multiplied by $\det S_i\det T_j$. Thus the pivot rank condition and nonzero weights survive. Restrict to invertible pivots of lexicographically maximal incident degrees, try allowed column orders and flips, make the first scalar row and column positive, and sort the remaining paired rows. Equal keys exhibit an actual equivalence for these equations. No assertion that this larger symmetry preserves extra address constraints is necessary. A failure to merge equivalent lists could only add work.

Use the [signed component parametrization](fiftyseven/_magnitudes.py). One nonzero value and its signed reciprocal per edge component suffice. Fix one by scaling. Keep every isolated channel as a free variable, possibly zero. Clear nonzero denominators. Test all direct equations and all two-row minors against the chosen nonzero pivot. Strip from the equations only factors of the required nonvanishings, keeping one copy of each other factor. If needed, adjoin the equation $h\prod f_i=1$ for those nonvanishings. Gröbner elimination over the rationals yields these exclusions.

| Rectangle | Representatives | Nonzero constant | Unit ideal | One univariate obstruction | Two steps |
|---|---:|---:|---:|---:|---:|
| $5\times3$ |132|28|101|3|0|
| $4\times4$ |144|15|119|8|2|

The last two records at list indices 621 and 666 force $c=-1$ and then $b^2-4b-1=0$, impossible over the rationals. A test permitting arbitrary real weights would not be justified by the irrational exclusions.

## Redesign after the second loss

[Original 37 leaves](campaign56_sparebits.md) · [Earlier fixed-leaf prices](campaign57_calibrations.md#spending-a-spare-before-a-third-loss) · [Redesign](fiftyeight/calibrations_spares.py) · [All eight installations](../artifacts/campaign58/calibrations_spares.json)

Allow arbitrary reassignment of the hidden old pair to 37 leaves. Keep the 36,995 initial price. A spare is chosen on the second leaf, before the next loss. Every actual receiver must recover an eight-row basis in both systems. With the third name public the sharp worst cap is **3,377**, with no additional pair bit. At that cap a kit of **five** outside names is necessary and sufficient on each start. The earlier 59-leaf and depth-nine, 45-leaf address controls concern the prior service and carry their previous prices.

Here is why redesign cannot reduce the cap. Even knowing the old pair $(7,9)$ in advance, the cheapest additional label permitting all possible third losses costs 3,377 on every start. Compute the private mask for each pair by intersecting the repair masks over further old losses. If the eight remaining old labels already work, accept every spare. Otherwise a seven-row survivor set must extend in both systems. The integer right null vectors of LVII test exactly this condition. A lost spare itself preserves the installed second delivery.

The two marked vertices are $5,7$. A second-leaf old delivery omits exactly three positions, containing at least one mark and never the triple $5,7,9$. Consequently the 36 edges on the other nine vertices require distinct leaves, plus one leaf for the pair of marks. Each of the 36 may take either mark as the third omission and additionally serve either or both endpoints paired with that mark. The last leaf may instead serve endpoints of the remaining two pairs in its triple. For any multi-pair leaf omitting $T$, a third name outside $T$ leaves just seven old rows in common. Intersect the simultaneous-extension masks of these eight seven-row sets. This is necessary and sufficient for a common public-name decoder. Inside $T$ use the old delivery.

The verifier tries kits in increasing cardinality among all 21 affordable names. First hit all private masks. Then recursively choose an uncovered marked pair with fewest compatible unused leaves. Fix its mark on a leaf, use a spare from the joint intersection and cover all extra outstanding pairs on that same triple. Covering both costs nothing further. Retain the private mask on every unused leaf. The first kit is $6,11,17,25,31$ on two starts and $6,11,17,24,31$ on six. The selected installations use 22 singleton, twelve double and three triple leaves. If a separate receiver must be told the private kit selection, this is a three-bit fixed-width name. A public leaf with its prescribed purchase already determines that name.

**Hiding the third name** while allowing loss of the spare itself requires exactly nine possible messages in the worst leaf, hence four fixed-width bits. For a lower bound take any two pairs in one leaf. Their union is a triple $T$. For each pair restrict the third loss to the nine positions outside $T$, including the spare. Any fixed eight-row answer can serve at most two of these eighteen receipts. For a single pair it has room to omit just two more positions. For both pairs it has room to omit just one position outside $T$. Conversely on a multi-pair leaf send one of the eight common outside-old repairs or the original delivery for all inside losses and spare loss. On a singleton use a repair named by the third old loss, reusing the original-delivery code on spare loss and on the extra omitted old name. Thus the same purchase cap is sharp even with no third name initially available. With no subsequent disclosure such a common service is impossible.

## Dates and prices on a delivered walk

[Installed walks and activation](campaign57_calibrations.md#selling-a-live-node-after-delivering-three-walks) · [Solver](fiftyeight/calibrations_decisions.py) · [All dates and thresholds](../artifacts/campaign58/calibrations_decisions.json)

Keep the 26 delivered walks, pricing customer activation at $c=0,1,11,12$. For each tree and signal block take the least maximum redemption bill over that block. One fixed slot is free. Two slots suffice for a customer-dependent choice because blocks have size at most two. Subtract the block optimum to obtain the regret arrays $x,y$ for the two possible markets, after the yes or no answer has been disclosed.

The purchased prefix now has a provisional market. At depth $d$ a change of market permits at most one replacement at price $\tau\ge0$. Every purchased position records the exact label, depth and membership mask. A completion on the other market must be a physical tree in the same catalogue. Let $r$ be the best worst regret keeping the prefix unchanged. For each pair of completions differing at exactly one purchased position take $(a,b)=(x_i,y_j)$. The exact price is
\[
           \min\bigl(r,\ \min_{(a,b)}\max(a,b+\tau)\bigr).
\]
The records retain every useful undominated pair in each direction and check all unchanged prices against LVII. Empty lists mean no strict improvement. This formula applies to all replacement fees, including the breakpoints.

For all four activation prices the first 24 yes histories keep regret zero through all four positions. On no the 20 conflicts recur with root regrets 1,17,18 in counts 4,8,8. Through three positions each conflicting pair can change for $\min(r,\tau)$. At the fourth position the four unit conflicts become unrepairable by one change. Four of the eight eighteen-unit histories have the asymmetric pair $(1,0)$ one way and $(0,1)$ the other. Thus at fee zero one direction costs one and the other zero. The remaining paid alternatives retain $(0,0)$. For the five-edit fee-twelve example the no conflict, and the yes conflict when activation is free, both cost $\min(1,\tau)$ through position three and one thereafter.

The reverse test forces a specific installed node to be withdrawn **before** the market is disclosed. Fix one primary completion before the withdrawal. For each possible position and each market minimize over trees changing exactly that position of the prefix. Include also the undamaged sale and minimize the worst case over primary choices. The first position can always be replaced and **no prefix of length two can guarantee replacement**. At the five-edit fee twelve even the root requires worst regret 23 on no. The three later yes charges give regrets 22,12,11. Optional recourse and adversarial address loss first disagree right at the root.

## Exact partial release with a common bank

[Late bank](campaign55_latebank.md) · [Law computation](fiftyeight/calibrations_banks.py) · [All 936 laws](../artifacts/campaign58/calibrations_banks.json)

Use a fixed script in each cohort and one common codebook installation. After $j$ of $h$ first questions have been dispatched, but before replies, the common bank becomes public. A delayed script must have the same first action in the two banks. An early script can select its first action by bank. Retain their pairs of individual bank peaks $(x,y)$ and $(e,g)$, with respective aggregate charges $c,k$ summed over the banks. The exact frontier is the undominated part over the stored sextuples of
\[
 \left(\max\{jx+(h-j)e,\ jy+(h-j)g\},\quad jc+(h-j)k\right).
\]
For aggregate billing use the same common normalization as in LVII. Worst individual receipts can be replicated independently within the named bank. This justifies adding peaks before maximizing over the bank.

Reconstruct the original history recursion on clean and already damaged masks. Identify equal rooted subproblems by their live multiplicities, legal stop and labeled children. At every installed codebook add the fees of the three outcomes to the corresponding child maxima, charge each visit by its multiplicity and add the three child totals. Prune both costs only together. Preserve root labels until forming the pairs, then discard coordinatewise dominated sextuples. All one-job extremes match their archived frontiers. The strongest aggregate-only disclosure law survives. At **37** installations some intermediate release with $2\le h\le9$ changes if the two cohort maxima are taken separately. At installation index 79 with $h=2,j=1$ the true frontier includes peak 41 at sum 2,361. The sum of separate maxima misses this point and needs peak 42 to do as well. The sextuples decide arbitrary $h,j$ within the stated shared installation model.

## One sign can make thousands of quotes silent

[Two-scale proof](campaign56_twoscales.md) · [Extended signed guard](campaign57_calibrations.md#two-calibration-windows) · [Coupled calculation](fiftyeight/calibrations_jointclock.py) · [Endpoints and contacts](../artifacts/campaign58/calibrations_jointclock.json)

Allow both $5\cdot10^{-8}\le a\le10^{-7}$ at reading 8 and $.003\le b\le.0038$ at 12, keeping the allowance .264 at 20 and $\epsilon=10^{-11}$ elsewhere. Apply the LVII shield, already proved with both upper endpoints over all 134 jobs. It covers 9,831 intervals and leaves the same 18 early and 36 late pieces. The LVI inequalities hold throughout their enlarged slab. Write $Q(\alpha,\beta,\gamma)$ for the largest capped rational strictly before the early tie at errors $-\alpha,+\beta,-\gamma$ on readings 8,9,10. Write $W_a(q)$ for the smaller late radius at reading 12 or 20 in job 18 when 8 can move, as in LVI. Its monotonicity on the quoted slab is strict in $q$, and $W_a(q)<W_0(q)$.

For independent errors the lowest purchase is $x=Q(a,\epsilon,0)$. Every late pair can use $z=Q(a,0,0)$, since $z<Q(0,\epsilon,0)$ even at the low endpoint and the row-10 single restriction is weaker. The only other possible tight early pair with 8 gives $x'=Q(a,0,\epsilon)$, with $x\le x'\le z$. The 8,12 and 8,20 pairs impose the two late requirements on $z$, with the actual signs. For nonlate pairs the error-free late rows stay slack up to the promise by the LVI budget inequalities, even at $x$. Thus the full radius is $W_a(z)$, blind is $W_a(x)$, and exactly one or two messages suffice according as $x=z$ or not. **A fourth quote is excluded throughout this joint box.**

Now allow a common signed calibration displacement. Each of the two named errors is its own positive allowance times the **same** unknown number in $[-1,1]$. At a negative displacement the 8,10 pair can attain both adverse early ends. The 8,9 pair cannot do that. On the positive half 8 is favorable, and 9 alone has its old allowance. Monotonicity of the early comparison in each adverse direction gives the exact worst quote $x'$ under this coupling. The late pairs with 8 still attain simultaneous adverse ends, so only the blind guarantee changes, to $W_a(x')$. This reasoning conditions on which pair is named. It does not require the same pair to realize both extremes.

| Denominator cap | Plateaux of $z$ | Silent, independent | Silent, common signed error |
|---|---:|---:|---:|
|473,859|3,882|314|2,807|
|532,468|4,895|242|2,742|
|532,469|4,895|242|2,742|

Enumerate neighboring fractions by determinant one with denominator sum exceeding the cap. For each $q=z$, solve the early equality for $a$, affine after clearing denominators. Its three thresholds in increasing order are the adverse 9, adverse 10 and unadjusted values. From the included left end of the plateau clip successively at the first two thresholds, each excluded unless clipped earlier by the closed parameter range. The verifier checks the binding quote comparison on every interval and stores the first newly silent witness. At all three caps that witness has independent $72952/151219$, common and fully informed $192187/398376$, and physical successor $119235/247157$. The actual fifth-to-first comparison passes then fails at the successive ties. The same check brackets the far-side reading 12 at both late error endpoints.

In reverse, visibly erase one sign calibration on the [LVII common offset problem](campaign57_calibrations.md#a-common-error-and-a-partially-disclosed-bank). Once paid, that failed comparison gives no result. With tolerance $k+t$ in the saving regime $t<1/4$ and fixed error magnitude at most $\eta\le t$, a second sign test suffices. Erasing the first test shows that two are necessary for the improvement, since no information was obtained. If $\eta>t$ even unlimited repetitions cannot distinguish the calibrated-zero interval. For $r$ still pending jobs with feasible raw and split bills $u,v$, the price is therefore $\min(ru,2+rv)$ in the first case, $ru$ otherwise. Seven explicit savings cases at $t=1/8$ include the joint $k=1$ bill $6\to4$. Its first strictly beneficial number of pending installations rises from one to two. The other six rise from two to three.

## The first joint-gain region and a new exact contact

[Threshold and clipped witness](campaign57_calibrations.md#a-strict-low-gain-interaction-at-fixed-protection) · [Certificate](fiftyeight/calibrations_fox.py) · [Exact edge and witnesses](../artifacts/campaign58/calibrations_fox.json)

Retain the protected label 23 at gain $a$, erasable 35 at gain $b$, five more purchases, banned 15 and 26, two erasures, no derivative charge, and all 104 original banks. Normalize by the mandatory maximum $D$. Take $q=.02501$. On the whole rectangle from unit gains through the first possible denominator changes, approximately $28.53628$ and $17.19167$ respectively, the following condition is **necessary and sufficient** to guarantee $q$.

Write $L=q/a$, $M=q/b$. The exact rational constants in the archive have the following approximate values.
\[
 \begin{split}
 q/f &= 1.000423743412,\qquad q/x=1.002242510087,\\
 (x,y)&=(.024954040313,.024555231661),\\
 (r,s)&=(.025140610771,.024405757575).
 \end{split}
\]
Require $L\le f$. If $L\le x$ this suffices. Otherwise require also
\[
                        M\le y+(s-y)(L-x)/(r-x).
\]
In particular at the first possible $a=q/f$ one needs $b\ge 1.020030044174\ldots$. The same five other purchases $0,4,12,18,31$ work throughout. These tests are on the joint two-gain surface. The old three infinite switches on 15 and clipped-segment example are preserved as separate controls.

To verify this result, clip each original mandatory maximum polygon at the signed thresholds of the mandatory and ordinary eligible rows. Split at zero on 23 and 35. The old maximum remains valid through the displayed caps by testing every polygon vertex. Regions with five mandatory successes or three active ordinary purchases impose no new condition. The remaining eight open cells have exactly four mandatory successes. Baseline bank zero is weak on their interiors. For sufficiency count strong members of the five purchases. For necessity count **all** ordinary eligible strong labels, irrespective of how many could be purchased. With fewer than two, 23 must be strong, since the adversary can remove all other successes including 35. With exactly two one needs 23 or 35 to be strong.

Map each closed cell to $(X,Y)=(|A_{23}|/D,|A_{35}|/D)$. A linear map in homogeneous coordinates with positive denominator maps this convex polygon onto the convex hull of its vertex images. In both tests the smallest $X$ for the fewer-than-two case equals $f$. In the two case the southwest supporting line contains $(x,y)$ and $(r,s)$ **on one polygon**, and every vertex lies on or above it with $X\ge x$. Since $f<q<r$, this computes the exact infimum of $Y$ with $X<L$ when $x<L\le f$. At $L=x$ the strict sublevel disappears. Strict failures persist on an open set by continuity, so the boundary convention follows without a sampling assumption.

At $(a,b)=(1.001,1.1)$ the optimum itself is **$0.02502326076592458\ldots$**. Solve the signed equalities $|K_{11}|=|A_{12}|=a|A_{23}|$ by intersecting the two homogeneous lines. At the archived point just four mandatory values exceed the contact and the only strictly stronger eligible purchases are 4 and 35. Bank zero and those two losses prove the universal upper bound. Reclip at the exact ratio. Where mandatory gains and 23 are insufficient, all strong eligible signatures contain either $4,12,35$ or $4,12,18,19,24,25,28,29$. Both meet the fixed plan in three or more labels. This proves attainment even without relying on a strong baseline purchase.

## When the paid pole tree is dominated on clean calls

[Clean charges](campaign56_poleprices.md) · [Earlier lost-digit experiment](campaign57_calibrations.md#a-visible-lost-pole-read) · [All policies](fiftyeight/calibrations_poles.py) · [Counts and representatives](../artifacts/campaign58/calibrations_poles.json)

Return the protection question to the two old strict decisions on the leading two display bits. Decision A asks whether $S_{2,2}$ exceeds $H_{12}$, and C whether $H_2$ exceeds $S_{2,2}$. Rebuild the 38 registers on all 12,376 nondecreasing sextuples using integer enclosures. A preorder read advances just its register. On a visible loss the register still advances but the population is unsplit. The program must deliver the same decision within **four** reads total.

At each mixed population try all 38 registers, including a constant digit, and recurse on *both* clean children. Keep all feasible continuations, stopping immediately on pure decisions and using label zero for empty children. No depth-three solution exists. Independently solve the unsplit state after each lost read for the cheapest remaining program, with lexicographic tie break. Each branch costs seven bits and each leaf two. In the clean recursion combine equal records only if they match in node count, visits, protected visits, protected nodes, summed repair bits and the set of entire distinct repair programs. This last union retains the overlap required to price a common book. Multiply child counts and keep one witness of each record. The final grouping by price keeps the lexicographically first clean word. The earlier solver reads every representative clean tree and its repairs back on the actual lists.

There are **16,100** shortest-depth A programs and **349,489** C programs, counting register names. These collapse to 741 and 6,887 different price records. The old six and three named clean optima are recovered. With $P$ branch nodes, $D$ total individual repair bits and $F$ bits in the $K$ distinct programs, pay either
\[
           P+D \quad\text{or}\quad
           \lceil\log_2(P+1)\rceil+P\lceil\log_2(K+1)\rceil+F .
\]
The first uses a protection mask in preorder and inline self-delimiting programs. The second stores $K$ and one pointer per node, zero for failure. Sharing wins strictly on 15,903 and 226,951 clean trees respectively, saving at most 13 and 12 bits. Even if the inline protection mask is free, the shared book wins 2,630 and 141 times. Include the clean tree and one bit for the cheaper format. Maximizing the fraction of all clean **visits** protected gives the complete successive installation choices below.

| Decision | Total bits | Clean bits | Protected visits | All visits |
|---|---:|---:|---:|---:|
| A | 102 |47|17,844|42,588|
| A | 110 |38|24,748|40,414|
| A | 122 |47|24,752|40,418|
| A | 141 |56|24,808|40,474|
| C | 103 |56|18,304|31,396|
| C | 114 |56|18,316|31,408|

The C tree at 103 total bits already protects over 58 percent. Neither old clean optimum reaches 49 percent. For A the greatest protected fraction comes with 15,666 unprotected visits, exactly as many as at 110 bits. For C it comes with 13,092 against 13,036 on the old 47-bit tree. A higher fraction can therefore **increase** the absolute number of exposed visits. These choices use the deterministic shortest repair for each failure. Jointly choosing different tied or longer repairs is a larger optimization problem.

## A chronological return code

[Five-row pool and prior controls](campaign57_calibrations.md#when-does-returning-a-request-help) · [Directed bounds](fiftyeight/calibrations_stream.py) · [All grid prices](../artifacts/campaign58/calibrations_stream.json)

An ordered stream **can** win on both unequal priors without grouping its packets by outcome. The additional ingredient here is serial dependence. Use the same three initial distributions on the ten unordered pairs. At each subsequent receipt redraw the pair independently with probability $\delta=2^{-e}$, otherwise repeat it. Draw the hidden physical pool uniformly per receipt. Use the original length $N=U+V$ equal to the old weighted receipt count. The marginal frequencies, expected ordinary inspection and sender costs of every fixed memoryless tree are unchanged. Keep both geometries and all roots, the pure receiver and every earlier memoryless control. Only the return link buffers its chronological binary flags for the known finite block. A batch of questions may wait for that block. Every absent request emits the corresponding flag.

Store two one-bit polarity words, pay $k+1$ bits to announce a nonnegative Rice parameter $k$, $\lfloor\log_2N\rfloor+1$ bits for length at the public maximum $N$, and one first flag. Thereafter the polarity alternates. A run of length $\ell$ uses the $k$ low bits of $\ell-1$ and the unary quotient with terminator. Pay for the final censored run in full. There are no free packet boundaries.

For hit probability $p=U/N$ the expected number of runs is $1+2(N-1)p(1-p)\delta$. Pay $k+1$ per run plus the expected quotients. The hit contribution, with $r=\delta(1-p)$ and $d=2^k$, equals
\[
 \sum_{j=1}^{\lfloor(N-1)/d\rfloor}
         (1-r)^{jd}\left[p+(N-1-jd)pr\right].
\]
The term counts initial and later starts with at least $jd+1$ consecutive hits. Exchange $p,1-p$ for misses. Compute both sums by doubling the sums of powers and their reverse-index weighted sums. Nonnegative operations rounded down and up at scale $10^{30}$ enclose all fees. No larger $k$ can help once every possible run has zero quotient. Root fees are independent of the later cuts, so the original root optima carry over. A root already failing before feedback cannot change the first winning grid point.

| Marginal prior | Earlier best | First winning $e$ | Parameter $k$ | Expected bill, rounded |
|---|---:|---:|---:|---:|
| Uniform | 28,673 | 7 | 7 | 28,661.751494 |
| Lengths | 22,698,103 | 7 | 8 | 22,679,503.000349 |
| Calls | 11,631,046 | 8 | 8 | 11,628,863.060564 |

The winning question uses row 1 and, on a hit only, asks for distance one in the circle metric. At $e=0$ ungrouped independent requests do not win in this code family. The calculation compares the specified grid $e=0,\ldots,14$ and the specified return code. Letting both endpoints use predictive cross-receipt strategies or requiring immediate feedback changes the question.

## The cost of the missing pivot

[Baseline inverse prices](campaign56_readback.md) · [Chosen physical entrants](../artifacts/campaign57/binthree.json) · [Reconstruction](fiftyeight/calibrations_joint.py) · [All deletion indices and selected prices](../artifacts/campaign58/calibrations_joint.json)

Retain the actual spiral representatives and signed noncrossing chord populations. Sum the products into the $x+y,x-y$ bins and, at 1,430, also $x+2y$. Rebuild the binary-selected square $A$ of order $N$, with determinant of absolute value $d$, and append the two physical readings $u,v$ chosen in LVII. This is a question about the integer row lattice of a **marked signed** measurement instrument. Dropping those marks, allowing cancellation in delivered unsigned counts or changing the two entrants would require new checks.

Set
\[
  G=(d u A^{-1},-d,0),\qquad H=(d v A^{-1},0,-d),\qquad
  C_{ij}=(G_i H_j-H_i G_j)/d.
\]
Exact lifting on the actual rows computes the integer vectors. The complementary $N$-row minors are $C_{ij}$ up to sign, by the two-row determinant formula. For the archived pivot $z$ with $\gcd(G_z,d)=1$, **the loss of any one $i$ leaves index**
\[
                             g_i=\gcd(G_i,H_i,C_{zi}).
\]
Indeed the gcd of all $C_{ij}$ over $j$ is the index after that loss. It divides the displayed gcd by taking the last two columns and $z$. For the reverse inclusion use
\[
   d C_{ij}=G_iH_j-H_iG_j,\qquad
   G_z C_{ij}=G_i C_{zj}-G_j C_{zi}.
\]
The two multipliers are coprime. This gives a linear-time test in the number of bins once the two inverse images are known. Any later exchange keeping $i$ absent must generate all the missing classes in the quotient. In particular with one extra proposal $w$ the gcd of the old $g_i$ and **all** new full minors using $w$ must become one. A favorable isolated small minor need not do that.

If $g_i=1$, Bézout coefficients on $G_i,H_i,C_{zi}$ give a relation $V$ of the installed rows with $V_i=1$. Then $e_i-V$ recovers the missing physical value. All integer recoveries of it have the form
\[
                           e_i-V+m C_{i,*},\qquad m\in\mathbb Z .
\]
This follows because the relation space after deletion is one-dimensional and the row $C_{i,*}$ is primitive. For a required population value $e_j$, append two zeros to $T=d e_j A^{-1}$. Choose $r$ with $rG_z\equiv T_z\bmod d$. Then $Y=(T-rG)/d$ is integral by the same two-row determinant identity with $e_j$ in place of $v$. Use $Y-Y_i V$ as the starting solution with zero in slot $i$.

For each such row minimize first the largest absolute coefficient, then its absolute sum. Both functions along the displayed integer line are convex. Start at the two integers bracketing the zero of the coefficient with largest slope. If necessary bracket an improving move and bisect. The two neighbors certify the lexicographic optimum because the minimum of the first function is an interval. An absolute sum counts signed unit additions with no shared intermediate values. The physical recovery price requires only one such row, since all other readings remain present. Population recovery is different. At 132 the calculation also optimizes every population row separately on each priced deletion. The reported sum is the sum of those rowwise optima. At 429 and 1,430 it follows the actual LVI peak population row. That is a lower bound for a reoptimized full peak after a different deletion.

| Population | Bins after appending two | Losses leaving odd index | Losses leaving index one | Largest index | Loss at coprime pivot |
|---|---:|---:|---:|---:|---:|
|132|134|103|78|38|1|
|429|431|314|255|1,368|4|
|1,430|1,432|805|656|2,874|1|

The old coprime pivot itself fails at 429. At 1,430 the first obstructed position in installation order is six with index **139**, so even binary full rank can miss the obstruction. At the two successful named pivots the new peak for the old worst population row is approximately $0.107054$ and $0.043521$ times the previous peak. The full 132-row peak at that pivot takes 149 bits, and the sum of absolute coefficients at the rowwise optima takes 160 bits, versus 152 and 163 when discarding the second entrant instead. At 1,430 the corresponding old worst **single row** takes 3,265 and 3,273 bits versus 3,269 and 3,277. Implementing recovery of the lost pivot reading itself uses every surviving address at these two pivots. This exposes a possible conflict between bit length and access count.

There is a useful further recovery bound. The quotient after a loss is cyclic of order $g_i$ generated by the missing row, since the original instrument spans the full integer lattice. Over one complete family of diagonal bins the sum is zero. Each chord column expands with total signed mass zero, and binning preserves that sum. Thus all the unused bins of the lost family together generate this quotient. For each distinct prime divisor of its order some such bin is nonzero modulo that prime. Taking one for each gives a sufficient set by Bézout. No unmeasured integer combination needs to be installed. For a prime-power obstruction one more physical bin therefore suffices and is necessary. Counting by this upper bound starting at zero extra bins gives $(78,52,4)$, $(255,144,30,2)$ and $(656,647,114,14,1)$. The [test](../test_composition58_calibrations.py) uses the maximum number of pairwise coprime nonunit parts of each small index. The entries beyond one bound required purchases from above. They do not prove that multiple additions are ever necessary.

## Retaining physical labels across two marked prescriptions

[Three-alphabet construction](campaign57_cliquethree.md) · [Overlap and withdrawal solver](fiftyeight/calibrations_decoder.py) · [Physical receipts](../artifacts/campaign58/calibrations_decoder.json)

On the $2,2,2,4,4,4$ product compare the two pinned 512-word installations. Each has seven 70-word labels plus one divided label of size 22. Require the divided label to keep its role and allow arbitrary permutation of the other seven. Charge one for each word changing its physical label. For the intersection matrix $W$ maximize $\sum_i W_{i,\pi(i)}$ by choosing each next column among the unused ones. The archive checks both divided rows and every ordinary inverse from the actual columns. In each list $B$ it solves $LB=I\bmod 7^4$ and checks $49LB-7^6D=49I$ with integral $D$. The divided row is valid since the original numerator is divisible by seven there. Permuting complete labels transports these integer identities.

The two divided lists are disjoint. The best common assignment retains **390 of 512** words, already attained by the original order. Losing one specified ordinary correspondence before the second sale cuts this to $297,286,279,285,296,308,308$ in slot order. Thus the worst guaranteed retention drops to 279. All seven labels are still purchased, but one particular pairing of them is forbidden. Losing the divided role outright cannot be priced by that permutation test. These are sharp assignment prices for the two marked presentations. They do not optimize the underlying partitions.

## Two conditional rotations, or an entirely different purchase?

[LVII comparison law](campaign57_calibrations.md#pruning-by-address-in-a-single-installed-tree) · [Optimal splits and fresh replay](fiftyeight/calibrations_rotate.py) · [All 240 cases](../artifacts/campaign58/calibrations_rotate.json) · [Explicit trees and navigation checks](../test_composition58_calibrations.py)

**One conditional rotation never suffices. Two disjoint rotations suffice in three cases.** A rotation exchanges a parent and an internal child, preserving the three attached subtrees in order. Disjoint means the rotated edges have no common endpoint. Two rotations designate changes between the two installed outcomes. If the stored tree is allowed one independent rotation for each outcome, the two resulting trees can differ by up to two rotations.

Rebuild the lower and upper pruned interval tables using the LVII stationary weights $L,R$. Retain all optimal splits at every interval. Visit all intervals reachable from an optimum using $R$. On the $L$ tree minimize the number of internal intervals outside that set by the same recurrence restricted to optimal splits, adding one for every missing interval. Reverse the roles and keep the higher bound. Each rotation removes exactly one internal interval. This proves an unconditional rotation lower bound for all choices of optimum trees. The bounds range from two to 38. In 237 cases they already exceed two.

For the matching upper test the two optimal roots can coincide. Then recurse on both children. Otherwise, for roots $p<q$ the first optimum must have $q$ as the right-child split and the second must have $p$ as its left-child split. Require both to be optimal on their respective subintervals. Charge one and recurse on $[l,p),[p,q),[q,r)$. Also test the reverse order. No disjoint rotation elsewhere can change the root. This recurrence is exact even with ties. Only layout indices and law parameters $(0,4),(3,0),(9,0)$ admit the transformation. Their ordered parent-child split pairs are respectively $(3,6),(7,8)$, then $(8,12),(14,15)$, then $(7,10),(2,3)$. The independent checks actually transform the three lower-optimal trees and verify the upper prices.

**Returning to the earlier installation.** Keep the specific common LVII tree. At each internal edge compute the exact two-node change for the lower and upper bill separately. Promote the child on whichever side saves more, or leave unchanged. Choose a maximum-weight matching by recursion with a flag for whether the root already belongs to a chosen edge. This is exact for that installed tree with disjoint edits. Every one of 240 cases strictly improves the stationary comparison count, but none reaches the two independent optima. Even the three positive cases above require attention to the first tree purchased.

Replay 4,096 calls per case with seed 58311 and the original file offset. Pay for the predecessor test, every exposed comparison, the full topology of $2K-1$ bits, pruning flag, initial index and index changes. On each miss include the cheaper of compulsory full descriptor reads or aligned reads with the rank bytes installed once, using the measured counts. A second tree pays another topology. The edited tree stores a count on $\lceil\log_2(K-1)\rceil$ bits plus an index among $K-2$ nonroot internal nodes and a side bit per selected edge. Hardwire the selected orientation in the traversal. Every internal node of the miss path, including a forced split, incurs the public-bound arithmetic charge. Flips cost $1/32$. The records separate exposed and traversed counts, so the installed choices can be repriced.

| Additional cost per traversed node | Common cheapest | Edited cheapest | Two trees cheapest |
|---|---:|---:|---:|
| Bound arithmetic $1/32$ |73|94|73|
| Also navigation $1/32$ |68|140|32|
| Also a separate edit check $1/32$ on the edited tree |120|0|120|

All these minima are strict on the fresh calls. They concern the installed choices fitted at the previous comparison tariff. They are sensitive to whether the side decision is already compiled into a traversal. The first layout at $q=0$ uses 10,102, 9,995 and 10,030 exposed suffix comparisons. Its edited tree also visits fewer internal nodes than either alternative. A later change of tariff would merit refitting the trees.

For the reverse packing test keep the first incompatible line and circle cuts. Add the same $1/32$ public traversal fee to each inspection on top of the original four-unit node installation. With the new call prior the hit controls tie for equality and ordered thresholds, at $51,410/32$ and $132,586/32$. On the misses the line comparison is $51,410/32$ against $81,898/32$ and the circle comparison $255,181/32$ against $320,381/32$. The ordered constraint remains costly after including navigation. These are scheduling tests of the requested bit. They give no license for the packing receiver to inspect a whole pair for the price of an individual row.

## What are the new deep connections between the recurring lines that the past campaigns revealed?

The [Geometry of Context](context/README.md) test asks what another observation can supply at the time a decision has to be made. These experiments show why that time belongs in the mathematics.

* **An erased answer can stand for a whole family.** The tight-run proof preserves an entire alternative subtree past a succession of honest replies. The converse intervention in the delivered market makes the *address* of replacement adversarial. Across all 26 deliveries two positions cannot survive even when a free root replacement is always legal. Returning the option of choosing the changed position buys three positions at price $\min(r,\tau)$ on the first twenty conflicts. The distinction between choosing the address and learning it survives passage to the integral designs. All 74 maximal direct two-loss prefixes require one change of primary, whereas one fixed forbidden correspondence among the marked lists costs up to 111 more changes of physical name. In the next market with one extra replacement we should compare the number of distinct histories still needing an answer, and separately the cost of serving them. An affordable answer separately for each marketed choice gives no bound on a common prefix.
* **A sign may be determined globally yet unavailable locally.** On the two free charts it is their overlap that forces one sign. In clock calibration the common error changes thousands of disclosure intervals even though the same pair of late contacts remains binding. In the reverse experiment a missing first sign raises the least number of pending installations that justify buying the calibration. The prospective test is to allow a known relative sign on just one pair of banks, then require a common fee recommendation for all unreleased jobs. The control will keep the sign private on each job. The 37 failures of separate peak maximization predict a change even before optimizing the release date.
* **The coefficient of a direction matters after a deletion.** A pivot coprime to the original determinant can have deletion index four after a further bin is purchased. In the reverse direction a physically added bin from the missing family can generate each prime-power quotient. That proposal can be tried at the [integral generation pilot](lvii_pilot/gln/acquisition.md) only after identifying its actual allowed local generators. Requiring a common purchase before one place is lost is a prospective transfer. Replacing the list by all integral combinations would erase the test. The next return to the spiral should compare peak coefficient, sum and number of addressed readings separately for the analogue of that common purchase.
* **The state used to charge a decision may be larger than its answer.** One chronological bit per request can be cheap when its runs persist. The ordered search paying for that bit still has incompatible misses once the public navigation price is added. In the reverse Pascal experiment the same installed edits that win 94 times at one tariff never win with a separate edit check. A finite feedback deadline is the next prospective intervention. Fix the deadline before refitting either the code or the tree, and include fees for each partial run at that deadline.

## Reproduction

At repository root use `python -B -m composition.campaign58 calibrations_prefix` and replace `prefix` by `algebra`, `banks`, `cells`, `classes`, `decisions`, `decoder`, `fox`, `joint`, `jointclock`, `lifts`, `poles`, `rotate`, `spares` or `stream`. For the rectangle sequence use the archived dependencies or first supply the newly produced `cells` and `classes` in order. All 15 panels had two complete runs. Their JSON matched each other and the archive byte for byte. All 18 controls in `python -B -m unittest test_composition58_calibrations` passed twice. The mathematical arguments in the chapter still require the stated model and proofs.

## Register

| ID | Actual outcome | Evidence |
|---|---|---|
| `jets` | Optional replacement works at price $\min(r,\tau)$ through position three on the 20 conflicts. Adversarial withdrawal already breaks every two-position contract. | [Dates](campaign58_calibrations.md#dates-and-prices-on-a-delivered-walk), [tariffs](../artifacts/campaign58/calibrations_decisions.json) |
| `packing` | Ungrouped chronological return flags beat the two unequal controls first at persistence exponents seven and eight in the grid. The ordered miss gap survives the Pascal tariff. | [Runs](campaign58_calibrations.md#a-chronological-return-code), [charges](../artifacts/campaign58/calibrations_stream.json) |
| `wires` | Both remaining unmarked rectangles require five or more invertible cells. Two withdrawals permit prefixes of lengths four, three and two. The 429 coprime pivot leaves index four. | [Rectangles](campaign58_calibrations.md#a-fifth-invertible-sign-cell-is-compulsory), [prefixes](../artifacts/campaign58/calibrations_prefix.json), [indices](../artifacts/campaign58/calibrations_joint.json) |
| `wire-recovery` | The one-error round excess has exact order $\sqrt h$, even with two fixed transverse parities. At one copy four reads are necessary through eight writes, with a genuine overlapping local control at nine. | [Converse](campaign58_calibrations.md#the-square-root-is-necessary), [checks](../artifacts/campaign58/calibrations_decoder.json) |
| `fox` | Exact first joint-gain boundary and optimum $.02502326076592458\ldots$ at the joint witness. Sharing reduces repair storage on 15,903 A and 226,951 C trees. | [Contact](campaign58_calibrations.md#the-first-joint-gain-region-and-a-new-exact-contact), [pole census](../artifacts/campaign58/calibrations_poles.json) |
| `clocks` | The two-error box requires at most two quotes. Sharing the sign increases the silent counts from 314 / 242 / 242 to 2,807 / 2,742 / 2,742. | [Contacts](campaign58_calibrations.md#one-sign-can-make-thousands-of-quotes-silent), [receipts](../artifacts/campaign58/calibrations_jointclock.json) |
| `phase` | A joint maximum changes 37 partially released installations. One lost sign calibration requires two attempts in the saving regime. | [Sextuples](../artifacts/campaign58/calibrations_banks.json), [reverse experiment](campaign58_calibrations.md#one-sign-can-make-thousands-of-quotes-silent) |
| `variations` | Redesign at 37 leaves still costs 3,377, with five spare names sufficient and necessary. A third name can be replaced by nine messages. | [Design](campaign58_calibrations.md#redesign-after-the-second-loss), [installations](../artifacts/campaign58/calibrations_spares.json) |
| `representations` | The vanishing quartic multiplier is impossible. A degree-thirteen cancellation is necessary at cubic flag 34. | [Bounded polynomial](campaign58_calibrations.md#a-bounded-polynomial-rules-out-the-vanishing-fifth-form), [volumes](../artifacts/campaign58/calibrations_algebra.json) |
| `pascal` | One rotation fails in 240 cases. Two disjoint rotations suffice in exactly three. Editing the installed common tree wins 94 times on fresh calls at the first tariff. | [Trees](campaign58_calibrations.md#two-conditional-rotations-or-an-entirely-different-purchase), [traces](../artifacts/campaign58/calibrations_rotate.json) |

## Next scope

| ID | Next experiment | Control and return |
|---|---|---|
| `jets` | Determine the first common contract after two changes, with the market allowed to change twice. | Fix both dates before fitting. Return the price of an address chosen by the other party to each surviving wire prefix. Preserve the five-edit asymmetry. |
| `packing` | Find the smallest finite flush deadline still beating each unequal control with a chronological return code. | Charge reset headers, absence and partial runs. Keep independent arrivals and compare a two-state predictive receiver under the same deadline. |
| `wires` | Test the five-cell rational floor, the outstanding 49 question and the least physical addition after loss of an obstructed pivot. | Preserve private columns and genuine integer addresses. Compare the 44, 50 and 54 controls and price a whole population beyond 132. |
| `wire-recovery` | Bound the leading constant of the square-root excess, then test adaptive transverse answers. Decide whether nine-write overlaps extend to all actual lists. | Preserve the late invalid reply, the second surviving subtree and both masks. Include the disjoint-bank option and test lost correspondences on both marked presentations. |
| `fox` | Determine the next contact after the first denominator change. Jointly optimize equal-price and longer shareable repairs. | Preserve all banks, 15 switches and the clipped segment. Compare whole shared programs with duplicated patch words at a fixed protection demand. |
| `clocks` | Permit different signs on the early and late errors, coupled by a bound on relative displacement. | Keep every cap, closed endpoint and physical successor. Feed the first changed silence price to the phase portfolios. |
| `phase` | Optimize the disclosure date when different cohorts may refit their policies, with one shared sign observation missing. | Require one bank per release history. Preserve the 37 contrary cases, list true joint peaks, and return a first delay decision to clocks. |
| `variations` | Price joint private kit and third-name disclosure with a payment for changing an installed delivery. | Retain eight starts, 37 leaves and the 59-leaf and address controls. Require one common public decoder and charge each change at the actual wire date. |
| `representations` | Test the nonzero multiplier by the shared-chart method. Resolve cubic quotient words against actual homogeneous coefficients and higher-dimensional omissions. | Distinguish the five flags with a possible cost-five definition. Keep all five formal readings and both priorities at every elimination. |
| `pascal` | Refit the edited installation under the measured navigation tariff, allowing successive rotations on adjoining edges. | Retain all optimum ties, fresh calls and the incompatible line and circle controls. Return the measured descriptor charge to the finite flush experiment. |

## Research omissions and constraints

### Policy restrictions

None affected the calculations reported here. The integer work concerns the specified signed incidence readings and their integral reconstruction.

### Interrupted investigations

The previous campaign interruption preceded these calculations. The mathematical starting points were recovered from the archived chapters and source. No missing pre-reboot result is used as evidence. Thermal holds paused individual checks. I stopped an unfinished pole enumeration and withdrew its queued follow-up before replacing them by a dynamic program that merges identical cost records while retaining every multiplicity. The clean and loss domains were unchanged. The final receipts below concern completed runs only.

### Mathematical obstacles

* The rational four-cell obstruction leaves five cells open, and the general 49 construction or exclusion remains unresolved. The nine-write local example by itself does not attain a common three-read installation. The stronger lower bound on rounds covers fixed affine or triangular tests, with no conclusion for an arbitrary adaptively chosen transverse family.
* The quartic projection argument leaves the nonzero multiplier. The cubic price test gives necessary conditions. Even a surviving volume and divisor test cannot produce the shared lower-order coefficients of all five readouts.
* The deletion indices are exact for the installed pair. The extra-bin bound need not be sharp for a mixed index, and changing the entrants may alter it. The spiral addresses came from the marked signed instrument. Unsigned and unmarked models would require different identifiability tests.

### Technical limitations

[Implementation and tests](../test_composition58_calibrations.py) use one pinned CPU, single-threaded linear algebra and thermal holds. Elapsed times under these limits are unsuitable for speed comparisons. The first prefix prototype sent the seven-zero word with a flip at the first reply into an inappropriate restart, spending 20 prefix reads against a spent-error allowance of 17. Ending with the paired rule fixes this short tail. The inverse calculation uses the full convex search even where the two integers nearest the first zero already pass the neighbor test. The first volume launch supplied its simplex in the wrong argument order. The corrected initialization uses the actual vertex and face arrays and the layout identities check all inverse updates.

### Scope deviations

* The jets experiment charges one optional change or one forced withdrawal. Further market changes and joint multi-address losses are prospective. The spare calculations allow an eventual decision message. Without further disclosure the specified common answer is impossible. The 59-leaf and address comparisons and the earlier wire exclusions are inherited controls, without a new optimization of them.
* The persistence experiment buffers a finite block and fixes the memoryless endpoints. Immediate feedback and jointly predictive senders remain open. The Pascal replay prices fitted trees and path arithmetic, with explicit tariffs and no claim about wall time. It does not refit after each tariff change.
* The Fox surface stops at the two gain caps, retaining the earlier infinite-switch and segment controls. Pole repair compares canonical shortest individual patches with sharing of identical whole programs. Simultaneous optimization among tied or longer programs and sharing proper suffixes are open. Constant reads on mixed clean states are included. Pure states stop. A physically missing digit advances its register.
* Phase uses one installed policy per cohort and a fixed common hidden bank. The clocks proof reuses the established interval shield and varies both allowances in its certified box. It does not optimize other error models.
* The inverse price at 132 covers every population row on the selected losses. At 429 and 1,430 the exact recovery prices cover lost readings and the old worst population row on selected losses. Full worst-row reoptimization there is deferred to avoid a dense integer inverse. The all-loss index lists have no such restriction.
