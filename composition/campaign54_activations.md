# One common budget creates one more private installation

[Construction](fiftyfour/activations.py) · [Examples and guards](../artifacts/campaign54/activations.json) · [Original activation model](campaign53_information.md#one-exceptional-budget)

Choose $k$ of $n$ sites. Each client names sites it requires and has a cap on one of $t\ge2$ positive additive price functions. An obstruction fails jointly and passes after deleting any one client. Let $H(t)$ denote the largest obstruction with ordinary caps in the chosen regime. For $n=k$ it is one. Otherwise LIII gives

$$H(t)=\max\left(k+1,\max_{0\le r<k}\left[r+\min\left(t-\epsilon_r,\binom{n-r}{k-r}\right)\right]\right).$$

Here $\epsilon_r=0$ with arbitrary caps or even just one client one unit below its type's ordinary cap. If only $e$ types can grant one waiver each, use $\epsilon_r=[r>e]$, including $e=0$ for fixed caps.

**Two independent tightenings** cannot raise the unrestricted $H(t)$. This remains true if one client holds both separate tests. Outside a minimum set of clients covering the required sites each indispensable client needs a uniquely tightest bound on some type. Several tests on one client can only use up those directions.

**One additional client allowed a sum cap $A+B\le c$** gives exactly $H(t+1)$ for every one of these regimes, leaving $e$ unchanged. It can be specified in advance that the sum cap will be $\delta$ integral units below the sum of the two tightest ordinary caps whenever the extra direction is needed, for *any* $\delta\ge1$. The upper bound follows by treating the sum as an additional type without exceptions. The issue is attainment with this dependency.

## A fixed comparison

Take $n=5,k=3,t=2$. Two required sites cost eight each on both types. The three fillers cost $(4,1),(1,4),(3,3)$. Subtract the fixed payments before comparing budgets.

* With separate caps $(2,3)$ or $(3,2)$ the two ordinary tests suffice to exclude all fillers. The two requirement clients may have one unit of slack on the same first type or use a unit each on distinct types. Both give four indispensable clients.
* With caps $(3,3)$ the last filler survives. A sum cap of six leaves it untouched. A sum cap of five removes just that survivor and gives **five** indispensable clients. Removing a requirement allows a second cheap filler in place of its expensive site.

The record keeps every separate cap pair from zero through five, their survivors and the smallest possible sum. Already $n=3,k=1,t=2$ with just the three fillers works. This is the first possible strict gain.

## All finite site limits

Use the usual singleton obstruction for $k+1$ and the single impossible cap for $n=k$. For a larger term of the formula let $r$ be the compulsory count, $q=k-r$, and $d$ the remaining number of clients. Thus $d\ge q+2$. Use $d-1$ ordinary types and the sum of the first two. Order the $q$-subsets of fillers by their binary place values. Write $m=\delta+2$. Give all fillers base price one on both first types.

For $q=1$ the first three increments are $(m,0),(0,m),(m-1,m-1)$. Use individual increment caps $m-1$ and sum cap $m$. If $d=3$ duplicate the third price on later fillers. Otherwise later increments are zero.

For $q>1$ the first three sets share $q-2$ sites. On the other three sites they are the three pairs, in the order of the single site omitted. Give every shared site increment $(m,m)$. Give the omitted sites respectively $(0,m),(m,0),(1,1)$. Relative to the full shared core, the first three increment totals are

$$(m+1,1),\quad (1,m+1),\quad (m,m).$$

Use individual caps $m$ and sum cap $m+2$ on this scale. Each of the three sets fails just its own test. Any other set with the core has at most one special site. Losing a core site saves $(m,m)$, enough to take even all three special sites. Thus all later sets pass all three tests. The core charge is essential. For example with $n=5,k=3,t=8$, omitting that charge would let later private sets trigger the first tests as well.

For positions four through $d-1$ give each its own price of two on its sites and one on all others with filler cap $2q-1$. Use the same rule for the last if the list ends at $d$. Otherwise exclude the tail beginning at position $d$ by the binary price with cap one less than the first tail weight. Add the compulsory prices to all caps. On the first two types charge $(q+1)(m+1)$ per compulsory site, on the ordinary subset types two, on the tail type more than the total filler weight. Thus deleting a compulsory site allows any $q+1$ fillers. Deleting a price test allows its indicated private set.

Give the requirement clients a spare flat type if available. Otherwise $d=t+1$. They may all use the first type with cap one higher than the single strict client. With waivers there must be $r\le e$ distinct eligible types and each client uses a different one. This proves sharpness. Across 3,960 settings through ten sites with $\delta=1,3$ the checker inspects all 146,592 installations. The extra direction raises the bound by one in 478 of the 990 strict cases.

## Minimum prices and the role of other clients

Suppose a block exceeds the **unrestricted** old bound. A minimum collection covering the $r$ required sites must have size $r<k$ and all $t+1$ remaining price clients must have distinct private witnesses. Otherwise the old counting bound already applies. Let the individual caps be $a,b$ and let $\delta=a+b-c$. The sum witness forces $\delta\ge1$ for integral charges and integral caps. The $A$ witness has $A\ge a+1$ and $B\le b-\delta-1$. The $B$ witness satisfies the reverse inequalities on the two types. Hence **both totals must change by at least $\delta+2$** between these two private installations. With one filler this is also a sharp price spread.

When $t=2$ the witnesses can be chosen one site exchange apart. Among completions containing the required sites the sum sublevel is connected by exchanges. Replace overpriced fillers by the cheapest ones, breaking ties in a fixed order. Every point in the sublevel must fail at least one of the ordinary tests. It cannot fail both. A path between the two kinds of witnesses crosses between these classes. Other client tests can disconnect this path.

| Largest positive integral site price | Least $n$ exceeding the old bound | $k$ at attainment | Least $t$ there | Clients |
| ---: | ---: | ---: | ---: | ---: |
| 4 | 3 | 1 | 2 | 3 |
| 3 | 4 | 2 | 4 | 5 |
| 2 | 7 | 3 | 16 | 17 |

For maximum price $M$, two filler sets differ by at most $\min(q,n-k)$ exchanges and each changes either price by at most $M-1$. Thus at three units one needs two exchanges, forcing at least four sites. At two units one needs at least three. Equality at six sites forces complementary triples, one all $(2,1)$, the other all $(1,2)$. Every triple then has the same sum and the private sum witness is impossible. At four sites for $M=3$ and at seven for $M=2$ there is no room for any compulsory site. At the latter $k$ is three or four. Comparing $t+1$ with the $r=1$ term of $H(t)$ gives the stated minima on types.

The archive gives literal prices, caps and deletion witnesses for all three rows. In the last, start with the complementary triples and add $(2,2)$. The individual caps are five and the sum cap nine. Of the eighteen mixed triples on the first six sites, exclude those containing one fixed cross pair and those contained in a four-set with that pair and one more site of each color. Together these remove six triples. Use twelve private triple tests on the rest. Each of these extra constraints is implementable with prices one and two. A triple through the seventh site and a different cross pair still witnesses the sum. A constant unit price everywhere cannot give a gain.
