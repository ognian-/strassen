# LIV · The memory needed to buy two licenses

Use [the physical graphs and fees](campaign54_licenses.md). Process the requested receipts after the registered crossing. Repetitions are allowed. On stopping, report a best purchase set after accounting for delivery. Prefer fewer licenses and then $A$ in a tie. State counts include the starting state after receipt one. They do not include reconstructing the route or the bill. When reporting inventory too, give the least number of inventory kinds on an optimal route for the selected purchase. Except for the opposite crossing the kind count is fixed by the requests.

## Why an additive calculation gives exact physical memory

For the parallel family and the selected disjoint and series examples, delivery has zero gain. Classify each receipt leg by

* $0$ for neutral,
* $A,B$ for an individual gain,
* $C$ for a common gain that cannot be used twice,
* $D$ for two separate gains on one leg,
* $E$ for a gain achievable only together.

The counters $(x,y,c,z)$ record private $A$ and $B$ units including both contributions of $D$, then $C$ and $E$. Each occurring positive unit type can be repeated independently. The [checks](fiftyfour/_billmachine.py) find a site of the third operation order with all incoming and outgoing legs neutral. Insert it before and after the chosen unit. This also realizes any additive history with any desired final site.

Minimize the count machine first, identifying states with the same future outputs on all type strings. For each of its classes $s$, replace every entry of the physical leg matrix by the class reached from $s$ by that entry. Count the distinct rows. **The sum of these row counts is the minimum physical memory.** Histories in different count classes can be distinguished by first going to the neutral site and realizing a separating continuation. Within a class, a different row gives a next site leading to distinct count classes. Equal rows have identical outputs and successors. For the inventory report, duplicate exactly the initial count class's distinct rows at sites with the order of 3. Every positive gain already certifies two kinds, and every such initial row is also reachable using two kinds.

For arbitrary nonnegative fees and tolls this gives a finite exact algorithm. With $g_A,g_B,g_*$ as in [the bill](campaign54_licenses.md#the-exact-bill-including-simultaneous-fees), cap $x,y,z$ at the first integers with $xg_A>f_A$, $yg_B>f_B$, $zg_*>f_A+f_B$, respectively. Ignore a counter at zero rate. Once a private threshold is passed every optimum contains its license. Once the joint-only threshold is passed both are compulsory. With equal positive rates cap $c$ once $cg_A>\min(f_A,f_B)$. All nonempty choices now gain the same increment. If $g_A>g_B$, cap it when $c(g_A-g_B)>f_A$. Thereafter $A$ beats the empty set and buying both beats $B$ alone. The reverse order is symmetric. These caps preserve all maximizing sets, including ties. Partition refinement starts from outputs and subdivides by successor class on each letter until stable. [Independent checks](fiftyfour/tollgap.py) also minimize directly with physical last sites before count minimization, for both the stated convention and reporting all maximizing availability sets.

## Closed formulas at equal tolls

Suppose the common net rate is $g>0$ and put $r=\lfloor f_A/g\rfloor+1$ and $s=\lfloor f_B/g\rfloor+1$. Write

$$
M(r,s)=\sum_{i=1}^{r}\sum_{j=1}^{s}\min(i,j)
      =\sum_{h=1}^{\min(r,s)}(r+1-h)(s+1-h).
$$

For parallel or disjoint offers the minimum is

$$
1+r n_A+s n_B+rs n_{AB}+\mathbf1_{C\ {\rm present}} M(r,s)n_{\rm all}.
$$

Here $n_A,n_B$ count the different rows when retaining just that **private** gain. $n_{AB}$ distinguishes the two private gains but ignores $C$. $n_{\rm all}$ distinguishes all three.

Indeed $x,y$ cap at $r,s$. When both caps hold, buying both is permanent. With just one cap reached only the other private counter matters. Below both caps, keeping $c$ through $\min(r-x,s-y)$ suffices. At that value some purchase is strictly profitable and further common gains affect all nonempty choices equally. Different private counts are distinguishable by saturating the opposite private count and testing exactly when both are bought. Distinct relevant common counts separate by adding common gains until a first strict purchase. The row coefficients follow by retaining the type increments still capable of changing the count class.

| Selected offers | $n_A$ | $n_B$ | $n_{AB}$ | $n_{\rm all}$ | Inventory addition |
| --- | ---: | ---: | ---: | ---: | ---: |
| Separate parallel | 6 | 3 | 8 | 8 | 7 |
| Coupled parallel | 3 | 3 | 5 | 6 | 6 |
| Separate disjoint | 8 | 5 | 12 | 12 | 11 |
| Coupled disjoint | 3 | 3 | 5 | 5 | 5 |

Thus any overlap adds a cubic term at equal growing thresholds. This can happen even when a distinct list can never justify buying both at those prices. The [counts and coefficients](../artifacts/campaign54/billstates.json) include all 266 parallel choices.

### Series offers, zero tolls

Here $C$ is absent and $E$ is present. Use $g=1$ and put $\sigma=r+s-\lfloor f_A+f_B\rfloor-1\in\{0,1\}$. For the two selected series offers the exact minimum is

$$
1+r n'_A+s n'_B+(rs+M(r,s)-\sigma)n_0.
$$

| Moves | $n'_A$ | $n'_B$ | $n_0$ | Inventory addition |
| --- | ---: | ---: | ---: | ---: |
| Separate | 37 | 19 | 39 | 36 |
| Coupled | 4 | 2 | 5 | 4 |

Once only $B$ is strictly profitable in isolation and the pair is not chosen, the remaining threshold is $r-x-z>0$. Every $A,D,E$ step reduces it by one. This gives $r$ classes with $n'_A$ distinct outgoing rows. The other single purchase is symmetric. Buying both persists.

In an empty-output class take $a=r-x$, $b=s-y$, $d=a+b-z-\sigma$, all positive, and $k=d+\sigma$. The complete distinction is

$$
(d,\alpha,\beta)=(d,\min(a,k),\min(b,k)).
$$

For a suffix adding $P,Q,H$ to $x,y,z$, the empty output needs $P<a$, $Q<b$, $P+Q+H<d$. The single $A$ needs $P\ge a$ and $Q+H<b-z=k-a$, symmetrically for $B$. The remaining case buys both. These tests are unchanged by truncation. Pure $E$ tests recover $d$. Pure $A$ tests recover $\alpha$ by the first single $A$ or its permanent absence, and likewise for $B$.

For each $1\le\alpha\le r$, $1\le\beta\le s$, the range of $k$ is $\max(\alpha,\beta,1+\sigma)$ through $\alpha+\beta$. Every such triple is realized by $a=\alpha,b=\beta,z=\alpha+\beta-k$. Counting gives $rs+M-\sigma$. Within these classes the $A$ successor agrees with $E$ exactly if $\alpha=k$, and the analogous test holds for $B$. The $D$ successor agrees with $E$ exactly at $d=1$ when $D$ occurs. Otherwise it advances two units and has a distinct successor. The [row check](fiftyfour/billstates.py) gives the same $n_0$ for all eight projections and checks the formula against minimization for both values of $\sigma$ and every $1\le r,s\le7$. At $r=s=10,\sigma=1$, the separate parallel, disjoint and series purchases require 3,971, 1,331 and **19,437** states respectively.

## A discontinuity at equal tolls

Keep the selected parallel offers, $f_A=2$, $f_B=1$, $\tau_A=0$ and $\tau_B=1/N$ for any integer $N\ge3$. Then the decision alone requires **$48N+71$ states for separate moves and $32N+48$ for coupled moves**. At $\tau_B=0$ the answers drop to 137 and 94. A very small toll difference cannot be discarded in an unbounded stream.

The complete additive distinction is

$$
u=\max(-1,N(2-x)-c),\qquad v=\min(2,y),\qquad
w=\mathbf1_{x+c\le2,\ y+c\le1}.
$$

With $v=2$ buy both when $u<0$ and otherwise $B$. With $v<2$, $w$ means no purchase. Otherwise choose $A$ for $u\le N$ at $v=0$ or $u\le1$ at $v=1$, and $B$ elsewhere. Incrementing $x$ subtracts $N$ from $u$, incrementing $c$ subtracts one, with clipping. The empty flag can only fall. While one, $x\le2,c\le1,y\le1$ so the key identifies the original counts and determines its update.

Saturating $y$ and pumping $c$ distinguishes every $u$. Saturating $x$ and pumping $y$ distinguishes every $v$. The pairs admitting both flag values are $(0,0),(0,1),(N,0),(N,1),(N-1,0)$. Every other reachable pair has one value. This gives $6N+11$ count classes. The row coefficients are obtained by merging exactly the next types with the same update.

| Condition | Count | Active distinctions | Separate rows | Coupled rows |
| --- | ---: | --- | ---: | ---: |
| $u=-1,v=2$ | 1 | none | 1 | 1 |
| $u=-1,v<2$ | 2 | $B$ | 3 | 3 |
| $u=0,v=2$ | 1 | $A,C$ together | 8 | 3 |
| $u=0,v<2$ | 4 | $A,C$ together and $B$ | 8 | 5 |
| $u>0,v=2$ | $2N$ | $A,C$ separately | 8 | 4 |
| $u>0,v<2$ | $4N+3$ | all | 8 | 6 |

[Tests](../artifacts/campaign54/tollgap.json) extend to $N=128$. The formulas count exact decisions for the specified tie order. Even allowing any optimal answer cannot restore bounded memory as $N$ grows. With $y\ge2$ and $x=0$, a run of common gains forces $B$ below $2N$ and both above it. Counts spaced by two through $2N$ are distinguishable by a common continuation avoiding equality.

## When the inventory can change

For the opposite crossing $B=(12,4)$ the previous neutral reset would spend the second inventory kind. Use a separate machine. Cap the two private counters as before, remember whether $X$ or the third order $Z$ has been visited and, while one-kind delivery through $X$ is possible, accumulate the detours $\rho$ up to the first sum exceeding $p$. As soon as $Z$ appears drop that sum. Include the last leg to delivery when reading the output. The [machine](fiftyfour/exitmeter.py) uses a common tick for rational charges. Arbitrary fixed real charges also have a finite set of sums through the cap since the positive increments have a positive minimum. Minimizing this actual reachable machine gives the exact answer for specified fees. Small panels were rerun with uncompressed sites.

Here is a closed form for **every** $p\ge0$ at zero fixed fees and zero tolls. For purchase alone use $n=\lceil p\rceil$.

| Moves | $n=0$ | $n=1$ | $n\ge2$ |
| --- | ---: | ---: | ---: |
| Separate | 28 | 380 | $314n+64$ |
| Coupled | 12 | 156 | $372n-279$ |

For purchase with inventory let $j=\lfloor p\rfloor$.

| Moves | $p=0$ | integer $p\ge1$ | $0<p<1$ | noninteger $p>1$ |
| --- | ---: | ---: | ---: | ---: |
| Separate | 431 | $417p+428$ | 477 | $417j+474$ |
| Coupled | 197 | $496p+99$ | 197 | $496j+102$ |

**Layer proof.** Keep two flags $F$ for the seen individual gains. The detours at these prices are integers in $[0,5]$. Every within-order receipt leg costs zero detour and gives no gain. Between orders there is a neutral zero-detour round trip, and either private gain can be triggered at zero detour. The [physical words](../artifacts/campaign54/exitmeter.json) $1,0,19,1$ and $1,11,4,1$ in the two graphs add one detour and no flags. They are receipt sequences. At the same starting and finishing site the shortest positive detour via a single opposite-order receipt is two for separate moves and one for coupled moves.

* After a visit to $Z$ or exhaustion of the stock advantage, the base states keep $F$, the row of next flags and the result at delivery. There are 28 or 12. The current flags can be read by requesting a $Z$ site and stopping. A different next-flag row is detected by one request before that test.
* After touching $X$ without $Z$, let $r=p-\sum\rho$. For purchase alone the live layers have $r>0$ and $F$ incomplete. For inventory use $r\ge0$ and allow all four flag sets. Every layer is attainable at every eligible site with every such $F$, using the zero and unit trips above. Different remaining amounts for a fixed $p$ differ by whole units. Stay in the higher amount's current order for one step. If flags agree, that advantage cannot shrink relative to the other history. Move to $Y$ with zero extra detour, then spend exactly enough neutral units to separate the strict purchase comparison. For inventory, set both flags at zero detour and separate the weak comparison. This distinguishes live layers from each other and from the base states.
* Within one live layer compare the physical next-flag row, the output upon immediate delivery and the row of next detours truncated at $\lceil r\rceil$ for purchase alone or $\lfloor r\rfloor+1$ for inventory. Ignore detour entries that already force both purchases when inventory is unreported. A difference in any retained detour gives distinct next layers. Equal rows have identical future behavior.
* Before any $X$ or $Z$ visit the remaining amount is $p$. Count only rows at $Y$ with empty flags. They are distinguished from live $X$ histories of the same amount by stopping in $Y$. Even if the other history ends in $X$, requesting a $Y$ receipt either changes its flags, reduces the remaining amount, or allows this stopping test. A neutral zero-detour trip through $X$ makes the budget test available on continuations. At zero price this initial distinction is required only for inventory.

The [layer count](fiftyfour/exitlayers.py) computes the distinct signatures. For example, with separate moves and positive integer $p$, purchase alone has 28 base states, 52 initial rows at $p=1$ and 53 thereafter. The live layers contribute 300 at $r=1$, 311 at $r=2$, then 314 each. All entries and delivery tests have stabilized by layer six because no detour exceeds five. This proves the linear tails after a finite check. The [records](../artifacts/campaign54/exitlayers.json) include intermediate counts, checks against direct minimization through integer price twelve and additional half-integer controls.
