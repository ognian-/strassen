# How many entries must all channels share?

[Forecast](campaign65_forecasts.md) · [Earlier construction and transport](campaign64_angles.md) · [Physical settings](sixtyfour/menus.py)

[Finite certificate for 300 channels](campaign65_subsets.md) · [Interactive proof](sixtyfive/subsets.html)

## Result

At the $n$ evenly spaced angular stations of LXIV each station forbids one open arc of width between one spacing (strictly) and two spacings (inclusively). These arcs came from the actual Gaussian and hexagonal mixtures at 13 and 37. Disclose an arbitrary list of station names, one per channel. From a preinstalled menu of setting vectors choose **one index** for all channels. Let $M_n$ count the minimum number of entries for $n$ channels. Then
\[
           M_n=n+\log_2 n+\tfrac12\log_2\log_2 n+O(1).
\]
Thus the restricted two-group construction gives the general price up to a bounded additive term. We do not assume common singletons or binary choices in the lower bound. We make no claim of uniqueness or priority.

Every angle fails at least one name. Replace it by the center of that station, which fails only there. This can only improve the installation. So in each channel the $n+q$ entry labels are partitioned into at most $n$ blocks according to their single failed name. A request defeats the menu exactly when choosing one block per channel can cover the labels. If $b$ distinct channels can cover at least $q+b$ labels, the remaining channels take one still uncovered label each. The same argument excludes $n$ or fewer entries. Split blocks to get exactly $n$ nonempty blocks per channel, making the adversary weaker. The nonsingletons in each channel are disjoint and have total excess $\sum (|B|-1)=q$.

Call channels colors. A family survives at excess $q$ if no selection of $b$ blocks of distinct colors has union of size at least $q+b$, for any $b$. We use this condition also on abstract families of disjoint nonsingletons over a common set, one family per color, of total excess $q$ per color. In the proof any excess above a required amount can be trimmed by shortening or dropping blocks. We prove that every surviving family has
\[
                   N\ \le\ (1+o(1))\binom{q+2}{\lfloor(q+2)/2\rfloor}
\]
colors. Even a constant multiple suffices. For the other direction the [two shared groups](campaign64_angles.md#an-exact-formula-for-the-two-shared-groups) permit $\binom{q+1}{\lfloor(q+2)/2\rfloor-1}$ channels. Add $n-2$ common singleton choices when the desired number of channels is $n$. The two bounds and the central binomial estimate give the displayed formula.

## Step 1. Most colors have exactly two large blocks

Here and below discard $o(2^q/\sqrt q)$ colors at a time, keeping the original names on the remainder. We can assume $N\ge 2^q/(10\sqrt q)$, since otherwise the desired bound already holds.

Give each vertex a distinct rational Vandermonde vector in dimension $2q$, with powers from zero through $2q-1$. Use each block's wedge in the exterior algebra as its vector. Products of total degree at most $2q$ are nonzero exactly for disjoint blocks. The total size in one color is at most $2q$.

Greedily choose a block of a fresh color adding more than $\sqrt q$ new vertices while possible. If $g$ choices have union $E$, survival gives $g(\sqrt q-1)<q$ and $|E|<q+g$. Discard these colors. Every remaining block has at most $\sqrt q$ vertices outside $E$. Use a basis extending the vectors on $E$. In the basis for exterior powers, at most $\sqrt q$ factors of each monomial come from beyond $E$. Thus all remaining vectors together have span dimension at most
\[
                    2^{q+O(\sqrt q\log q)}.
\]
This already gives the same coarse upper bound on the number of colors. Indeed take a basis from the blocks, delete every color used and repeat for $q$ rounds. If one color remains, replace its blocks in turn from different basis rounds. Each original vector is spanned in every round, in its own degree, so multilinearity permits a replacement preserving the nonzero product with the other current blocks. This produces disjoint blocks of distinct colors with excess $q$, impossible. The argument includes families with arbitrarily many vertices.

Restart the basis selection after the greedy step, this time using only blocks whose size lies **outside** $[q/2-q^{9/10},q/2+q^{9/10}]$. Call these replaceable sizes, and the sizes inside the band large. The dimension needed in one round is now at most
\[
             2^{q+O(\sqrt q\log q)-\Omega(q^{4/5})}.
\]
Indeed pad the first group of basis positions to $\lceil q+g\rceil$. For the restricted degrees the number of positions chosen in this group differs from half its size by at least $q^{9/10}/2$ for large $q$. The binomial tail bound follows by estimating the exponential moment of the centered sum by $\cosh(t/2)^{\lceil q+g\rceil}\le\exp(\lceil q+g\rceil t^2/8)$ and optimizing. The remaining factors have at most $(2q+1)^{1+\sqrt q}$ choices. Deleting the colors in $q$ such bases costs $o(2^q/\sqrt q)$.

Every remaining color must have at least two large blocks. Otherwise replace everything except at most one as above. Three are impossible by total excess for large $q$. Write its blocks as $A,B$ and $t$ small blocks. Their combined small excess is $O(q^{9/10})$, hence their total size is $O(q^{9/10})$. Every remaining color can replace all its small blocks together while keeping $A,B$, using colors outside the remaining family. In particular **all the remaining large blocks form an antichain**. If $A\subseteq A'$ from a different remaining color, replace the small blocks, then use $A'$ instead of $A$. The union cannot shrink. Within a color $A,B$ are disjoint and nonempty. This also excludes repeated large blocks.


## Step 2. One color tests the whole family

Choose $b=1$ or $2$ large blocks of distinct remaining colors with union $T$. After paying those choices the required excess on the complement is
\[
                        d=q-|T|+b .
\]
It is positive by survival and at most $q/2+O(q^{9/10})$. Ignore the $b$ colors chosen. Restrict every other color by removing $T$ from each of its original nonsingletons. The remaining excess is
\[
 q-|T|+\#\{\text{vertices of }T\text{ outside this color's support}\}
          +\#\{\text{whole blocks of this color inside }T\}.
\]
Here support means the union of nonsingletons. Each whole block loses one less excess than the number of its vertices removed. This explains the second correction.

Call a color exceptional for this choice if the remaining excess is at least $d$. Trim the restrictions of the exceptional colors to excess $d$. They must survive, since an attack on them outside $T$ completes the original attack. By the coarse bound of Step 1, there are at most $2^{q/2+o(q)}$ exceptions, uniformly in the choice. This also covers bounded $d$ by the same basis selection in dimension $2d$ without the greedy step. Always count the chosen colors themselves as additional exceptions.

We cannot take a union bound over all pairs of colors. Here is a smaller complete test.

1. Write $U$ for the union of **all** remaining large blocks. For each of up to $2q+1$ distinct vertices in $U$ fix a single large block containing it. A common nonexceptional color exists for this list by the uniform bound. For $b=1$ both corrections must vanish. Hence its support contains the selected vertices. Its support has size at most $2q$, proving $|U|\le 2q$ and allowing all of $U$ to be tested.
2. Consider all subsets of $U$ of size at most $10q^{9/10}$. Whenever one can be covered by two large blocks of distinct colors retain **one** such pair as a test. There are $2^{o(q)}$ tests since the size bound is sublinear. For large $q$ it includes any union of two small blocks contained in $U$.
3. Choose a remaining color outside the exceptional lists of both steps. There is one since $2^{q/2+o(q)}$ is negligible compared with the remaining family. Write $V$ for its support. Then $U\subseteq V$. No two large blocks of different remaining colors can cover two whole small blocks of this chosen color. Otherwise some retained test would have done so, contributing at least two corrections for $b=2$.

Thus a single actual partition supplies all the small blocks needed in the count. The choice of representative tests is made before naming that partition.

## Step 3. Count by complementing entire blocks

In $V$ let the $t$ small blocks of the chosen color have total size $s$. The rest has size $D=q+2+t-s=q+2-o(q)$. Record a large block of any remaining color by its intersections with these $t$ small blocks and with the remaining $D$ vertices.

For fixed small intersections the records on the $D$ vertices form an antichain, but counting all $2^s$ possibilities separately would be too expensive. On each small block identify each subset with its complement in that block. There are $2^{s-t}$ combined records after these identifications.

Within one such record take any inclusion chain of subsets of the $D$ vertices. Two large blocks over that chain must come from distinct colors, since the two large blocks of a single color have disjoint **nonempty** restrictions there for large $q$. Their small intersections must differ by at least one complement, by the antichain property. They can differ by at most one, since two complements would cover two small blocks in violation of Step 2. A binary cube has no three vertices pairwise at distance one. Consequently at most two large blocks in this record occur over any chain, including repeated positions on the chain. For $t=0$ at most one occurs.

Average over the initial segments of a uniform permutation on $D$ vertices. A subset of size $j$ appears with probability $1/\binom Dj$. Thus with $N'$ remaining colors we have
\[
         2N'\le 2^{s-t}\cdot 2\binom D{\lfloor D/2\rfloor}.
\]
Since $D+s-t=q+2$ and $D/q\to1$, this gives
\[
        N\le (1+o(1))\binom{q+2}{\lfloor(q+2)/2\rfloor}.
\]
We have counted both large blocks of every color. The resulting factor of two relative to the construction affects only the bounded term in the price. This proof depends on the second test. Antichain counting on the raw support alone could lose a factor exponential in the number of small blocks.


## One more channel changes the leading constant

For $n-1$ channels the old exact answer was $n$. For $n+1$ channels let $n+q$ be the new minimum. Write $H(x)=-x\log_2 x-(1-x)\log_2(1-x)$. We obtain
\[
  \left(\frac1{H(1/3)}-o(1)\right)\log_2 n
       \le q \le \frac{2\log_2 n+O(1)}{\log_2(8/7)} .
\]
Thus **one** further question costs $\Omega(\log n)$ additional entries. The fixed-length *message* need not grow even by a bit.

The required saving to defeat the list has fallen to $q-1$. We may still apply the earlier greedy bound at $q$. After the greedy step remove $q$ successive bases of all block sizes at most $q/3+1$. The monomial count with at most $\sqrt q$ positions outside $E$ is now $2^{(H(1/3)+o(1))q}$ per round, by the binomial theorem applied with weights $1/3,2/3$. If the number of channels were at least $2^{(H(1/3)+\delta)q}$ for any fixed $\delta>0$, almost all would remain. Each has exactly two blocks of size above $q/3+1$. The single-block tests of Step 2 still give a common set $U$ of at most $2q$ vertices containing them all, since the exceptional count per test is at most $2^{(2/3+o(1))q}$.

Keep the smaller large block from each remaining color. Its size is at most $(q+2)/2$. No such block can be covered by two others. Otherwise replace the small blocks in its color as before, keep the other large block and substitute both covering blocks. This costs one more channel, so still gives the required saving $q-1$. Bisect each kept block as equally as possible. One half is contained in no other kept block, since otherwise two others cover it, or one does. Hence these private halves are all distinct. They have size at most $q/4+O(1)$ and use at most $\sqrt q$ positions of $U\setminus E$. There are at most $2^{(H(1/4)+o(1))q}$ options, a contradiction. This proves the lower bound. Keeping only the ordinary antichain condition would miss this change.

Conversely keep the same $n-2$ common singleton choices as before. Up to **three** channels can now strike the shared part. Give each channel a binary column describing its partition of $m$ shared entries. Every three columns must realize all eight patterns, so one entry avoids any three specified requests. With $2(n+1)$ independent uniform columns the expected count of missing patterns is $8\binom{2(n+1)}3(7/8)^m$. Choose $m$ so this is below $n+1$ and delete one column from every defective triple. Keep any $n+1$ survivors. This proves the upper bound without assuming that distance four on pairs of columns suffices.

## Change the width without changing the rays

On the projective circle let the forbidden width be strictly above $k$ spacings and at most $k+1$ spacings, in the single-interval range of LXIV. Each setting fails at least $k$ consecutive station names and can be replaced by the midpoint of any such $k$-run. This fails exactly those $k$, including at the upper endpoint because the arcs are open.

When $k$ divides $n$, at **every channel count** the exact price becomes the old price with $n/k$ names. Restrict the adversary to every $k$th station. Each retained run contains precisely one of these names. Conversely divide the names into disjoint consecutive $k$-runs, implement each setting as a midpoint and answer a request by its run. Thus moving just past width two at 300 gives a new diagonal at 150 channels. With $300$ channels the original 310-entry construction fails for a stronger reason than overlapping intervals. In fact every fresh channel with $m$ entries still uncovered can hit at least $\lceil m/150\rceil$. For the last 150 channels reserve one entry each. Even the crude rule of hitting at least two until 150 remain forces more than 450 entries. The general upper bound from independent choices remains finite.

If $k$ does not divide $n$, the disjoint-run upper construction uses $\lfloor n/k\rfloor$ runs, leaving unused stations with no failure. For a lower bound take $\lceil n/k\rceil$ distinguished names with cyclic gaps at most $k$. Every run meets one of them. This brackets the price by successive alphabet sizes. The cost of the single common setting stays impossible over the full named family, whereas choosing a setting for just one request still needs only two disjoint runs when $2k\le n$.
