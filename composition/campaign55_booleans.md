# When arbitrary Boolean questions beat parity

[Prediction](fiftyfive/disclosure_plan.md) · [LIV parity optimum](campaign54_paths.md) · [Proof checks](fiftyfive/booleans.py) · [Capacity tables and tariffs](../artifacts/campaign55/booleans.json)

**At four bits no Boolean question helps, for any of the stated prices.** When protected questions cost at most ordinary ones, the first strict improvement is at seven bits and the new optimum is explicit. With a genuinely exposed ordinary channel we obtain a strict interval at 23 bits using only ordinary answers, even with one arbitrary error.

Keep the earlier decision problem. Histories are $n$ independent binary choices, with two opposing actions per bit and a dominated alternative. An incorrect bit costs one. Abstention costs $c$ per bit. A private terminal coin is allowed. Set $a=\min(c,1/2)$. Pay one fee $s$ if any choices are left unresolved. Questions are now arbitrary Boolean functions of the input, adaptively selected from the transcript. A protected question costs $p$, an ordinary one $u$, and at most one ordinary reply may be flipped or flagged invalid. All prices are nonnegative. Minimize worst bill plus expected terminal loss.

## A bound for every adaptive tree through four bits

For $n=1,2,3,4$ the [parity formula](campaign54_paths.md#formula) remains exact. At four this simplifies to
$$
                  \min(4p,7u,4a+s).
$$
The old fourth offer $4u+1+s$ cannot improve these since $a\le1/2$. Suppose a Boolean tree strictly improved the parity optimum with bill $J$. Let $B$ be the least integer with $2^B\ge n+B+1$. Then
$$
                   J<np,\quad J<(n+B)u,\quad J<na+s .
$$
A leaf reached after $i$ protected and $j$ ordinary questions must have $i/n+j/(n+B)<1$. If ambiguous, let its surviving words have Hamming diameter $D$. On a pair at this distance the uniform two-point prior costs at least $Da$ even with a randomized terminal rule. Thus $ip+ju+Da\le J-s$ and
$$
                       D<n-i-\frac{nj}{n+B}.
$$
When $J\le s$ an ambiguous leaf is impossible except at equality with zero loss and no positive query expense, which the three strict inequalities exclude.

For $n=2$ add two restrictions. The parity strategy checking one bit twice, then using protection or stopping on agreement, costs at most $\max(4u,2u+\min(p,a+s))$. Thus $(i,j)=(1,2)$ is impossible and $(0,2)$ permits only one survivor. If $J<4u$ these follow already by using denominator four in place of five. Otherwise they follow from the price of agreement.

Bound each leaf size by the largest possible size at the allowed diameter. For $n=4$ the size bounds for diameters $0,1,2,3$ are $1,2,5,8$. The resulting permitted leaf sizes by $i$ and $j$ are
$$
\begin{pmatrix}
8&8&5&5&2&2&1\\
5&5&2&2&1&1&0\\
2&2&1&1&0&0&0\\
1&1&0&0&0&0&0
\end{pmatrix}.
$$

Now allow the surviving words at each node to have **any** geometry. Keep only the number clean and the number already spent, and discard the flagged invalid branch in this lower bound. Let $F_{ij}(t)$ be the largest spent population supportable with $t$ clean words. If the leaf bound is $q>0$ an immediate stop offers $q-t$ for $0\le t\le q$. A question splits the clean words into $x,y$ with $x+y=t$. Let $U,V$ be the two child bounds at these clean sizes at the next question counts. For a protected question add the candidate $U+V$. For an ordinary question require $U\ge y,V\ge x$ and add $U+V-x-y$. Indeed the lying copies of the opposite clean class must fit on each side. The existing spent words go to just one side each. Empty unsupported branches cannot add capacity. These rules maximize over every possible question, without assuming linearity or equal-sized branches.

Working backwards gives largest relaxed clean populations $1,2,6,14$ at lengths one through four. They are all strictly below $2^n$. At four, for example, on a first ordinary reply the spent allowance at eight clean is only three. Splitting the sixteen unevenly also fails, as the [complete row](../artifacts/campaign55/booleans.json) shows. [Independent tests](../test_composition55_booleans.py) try every clean and spent split directly. The same relaxation allows 44 and 94 at lengths five and six. This failure of the bound is inconclusive about strategies there.

## An exact first improvement for $p\le u$

Replace every ordinary question by its protected counterpart and follow the honest answer. This never costs more. A parity leaf of depth $i$ leaves an affine space of dimension at least $n-i$. At least that many coordinates have uniform marginals on the space. The parity optimum is consequently $\min(np,na+s)$, attained by immediate protection or immediate stopping.

For arbitrary Boolean questions the same formula holds through six bits. At seven the optimum becomes
$$
                 \boxed{\min(7p,\ 7a+s,\ 4p+1+s)}.
$$
The exact open interval of strict improvement is
$$
                         \frac{1+s}{3}<p<\frac{7a-1}{4}.
$$

Here is the size argument. A strategy strictly beating both original offers has depth $i<n$ and any ambiguous leaf has diameter $D<n-i$. To cover all words by the leaves of a binary tree some leaf must have at least $2^{n-i}$ words, by the binary prefix inequality. Through seven bits the elementary bounds below give **strictly fewer** except at $n=7,i=4,D=2$, with equality at size eight. Thus an improving tree needs a leaf of that kind.

* Diameter one permits two words. At diameter two translate a word to zero. Every remaining word has weight at most two. The two-element sets intersect pairwise. If there are at least two singleton sets, every pair contains them both, so there is either no pair or the whole family has size at most four. With one singleton every pair must contain it, giving a subset of a radius-one ball. With no singleton, intersecting pairs either share a vertex or form a triangle. Thus the bound is $n+1$ for $n\ge3$, and at $n=7$ equality requires a full ball.
* To bound larger diameters compress each coordinate downwards, replacing a lone upper element of a two-point fibre by its lower mate. Diameter cannot increase. If moving one word increases its distance to a retained upper word, the latter already had its lower mate, giving the new distance in the original set. Iterate to a family closed under subsets. Two members then have union of size at most $D$, by comparing one to the part of the other outside it.
* For diameter three on more than three active names there are only singletons, the empty set and pairwise intersecting pairs. This gives at most $2n$ words. On three names at most eight words occur. For diameter four on at least five active names there can also be triples, each two sharing at least two elements. They either all contain one common pair or lie in a single four-set, by comparing any two different triples. At six or seven names there are at most four or five triples respectively. One triple rules out all pairs disjoint from it, three or six respectively. Two distinct triples at six rule out at least five pairs. Hence the bound is $1+n+\binom n2$ at six and seven. With only five names, complement pairs give the bound sixteen.
* Whenever $D<n$, antipodal pairs give at most $2^{n-1}$. At $D=5,n=7$ equality would put one of every pair in the family. For any included word, every neighbor of its complement is excluded by distance six. Thus every neighbor of the word is included. This contradicts exclusion of its complement, giving the sufficient upper bound 63.

On a full seven-bit ball the prior uniform on the seven neighbors of its centre forces expected loss at least $\min(1,7a)$ by checking each marginal. The second alternative cannot yield a strict gain over stopping immediately. Hence any gain requires cost at least $4p+1+s$.

For attainment partition the seven-cube into sixteen radius-one balls, ask the four protected bits identifying the centre and answer with that centre. A direct construction is given below. At $p=a=1/2,s=0$ this costs three instead of $7/2$. Even allowing $u<p$ this particular procedure beats the parity optimum exactly when $u>2/7$. For smaller $u$ the parity offer $7u+1$ suffices. For larger $u$ all parity offers exceed three. In the nontrivial agreement branches the prices are $2u+3,4u+2,6u+3/2$, all above three there.

## A strict interval using only ordinary answers

Set $n=23$, $p\ge1/2$, $a=1/2$, $s=0$. Divide the cube into radius-three balls and transmit the twelve-bit centre index with seventeen ordinary questions correcting one answer. The bill $17u+3$ beats **every parity tree** exactly on
$$
                             1/3<u<1/2
$$
for this construction. At the left boundary the parity offer $23u+1$ ties it, at the right boundary immediate guessing ties it. In between, the exact-transmission offer $28u$ also loses. All disagreement costs $(23+b)u$ for $b\ge3$ exceed the proposed cost, while the sole $b=2$ agreement has price $2u+11$. This gives the strict interval without an assumption about the overall Boolean optimum.

Here are self-contained certificates for both constructions. On the binary labels $z$ of length 4 or 12 let the centre be the exclusive-or of $g$ shifted left by $j$ over the set-bit positions $j$ of $z$, with $g=11$ or $2787$ in decimal respectively. The [enumerated weights](../artifacts/campaign55/booleans.json) have a unique zero and smallest positive value three or seven. Linearity of the centre list gives these minimum distances. The disjoint balls exhaust the cubes since $16(1+7)=128$ and $4096(1+23+253+1771)=2^{23}$. Hence the index is a well-defined Boolean vector of the original input. Its components vanish on every singleton word and at zero and are nonconstant, so they cannot be parities.

In the longer example label seventeen positions by integers 1 through 17. Place the twelve index bits at the non-powers of two and choose the other five so that the exclusive-or of the occupied positions is zero. Ask the resulting seventeen Boolean questions. A single flipped answer makes that sum equal the flipped position. Replace an invalid symbol by zero and apply the same rule. The checker verifies all 143,360 index and corruption scripts, including clean receipts. Every input in a given ball follows the same script and has final error at most three. No actual misread can leave the decoder without a permitted terminal decision.

The count bound transfers the [live and spent distinction](campaign55_inspectionword.md) to a geometry of terminal decisions. The opposite transfer is to retain distances inside those two sets when checking a noisy inspection. At five and six bits the count-only bound no longer settles the mixed-price question. Keeping the intersections of the possible terminal balls would test whether the same survivors could actually occur on every required branch. At 23 bits we have proved a strict gain, leaving the optimum and the first strict ordinary-only length open.
