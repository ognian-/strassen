# The exact price of protecting the arrivals

[Questions](campaign61_plan.md) · [Earlier proof](campaign60_horizons.md#what-protecting-every-new-name-changes) · [Implementation](sixtyone/horizons_roster.py) · [Incidences, prices and policies](../artifacts/campaign61/horizons_roster.json)

Fix middle first, $k=11+5d$ with $d\\ge0$ integral. Keep all $6k$ names active at issue. Require $k$ after the first retirement at threshold $k-1$, then at least $\\max(1,t-d)$ for $t=k-2,\\ldots,1$. The adversary retires one original per step. Charge each installation from its corresponding slot of the repeating nine-slot public roster, and each replacement from the retired name's actual raw priority. Each adjacent swap costs one. The middle and seed may be selected freely among legal arrivals.

**Simultaneous optima.** The minimum worst turnover is **three**. With $k=k_0+15q$, this and minimum installation are attained by the same policy.

| $k_0$ | Installation |
|---:|---:|
| 11 | $254+340q$ |
| 16 | $368+340q$ |
| 21 | $476+340q$ |

There was reason to expect a tradeoff. An installation at four in the [earlier game](campaign59_durable.md#prices-and-policies-on-the-nine-slot-agenda) costs 60 for a repeated middle-first design and 65 under a cap of one swap. At eleven the price of protecting every new name turns on **which incidence must be shared**. The seven-swap policy used the same letter for every source of a reusable type. Common incidence on the previously empty clauses suffices.

## Why these prices are unavoidable

The equality case of the [nested gap bound](campaign60_horizons.md#what-protecting-every-new-name-changes) forces four nested nonempty partial hit sets in one group A. They have sizes $d+2,2(d+2),3(d+2),4(d+2)$, with $d+3$ names outside the largest partial. In fact at $k=11+5d$ the three-gap alternative gives $k-d-4=4d+7>3(d+2)$. The largest partial $M$ satisfies $M-1+2\\ge k-2-d$, forcing equality everywhere.

Take the strongest A representative with weakest representatives elsewhere, with private parts $P_i$, occupied union $U$ and weakest A name $b$. The [transversal theorem](campaign59_durable.md#a-chain-inside-the-old-two-group-bound) identifies the partials as $R=P_A\\setminus b$. The common private witnesses are $C=P_A\\cap b$. Four nonempty hit sets require at least four clauses in $R$. Over the entire profile list only two choices reach four, in each order. The middle-first choices, in indices of the 1,188 letters, are

* $450,486,563,576,702,774$ with $b=559$,
* $451,487,563,577,703,775$ with $b=558$.

The only possible strongest A letter in either profile is 563. It lies inside $U$, covers $P_A$ and hits no other private part by choice of transversal. The [agenda test](campaign57_horizons.md#a-necessary-test-at-all-twelve-choices) on this family constrains the six groups to $17,18,20,20,\\{19,24\\},26$ respectively. Every original in a group must hit its own private part and miss something in each other private part, so the restriction applies to all $k$ slots of each group. It allows extra choices and gives a lower bound.

Now retire a strongest A name, followed by any loss outside A. At the first step a common witness of A must remain visible, since the partials and one arrival cover at most $M<k$. The arrival therefore misses some of $C$. At the second step no whole group is visible. The target $k-2-d=M+1$ requires the $M-1$ remaining names in the largest partial and **both** arrivals. The first arrival must meet $R$ or an originally empty clause. Meeting an empty clause forces all of $R$ by strict nesting. Test every letter hitting $R$ and missing some of $C$. There are none seed first. In each middle-first case there are 18, all exterior to $U$ and covering $R$. From the two possible raw priorities 35 and 59 of agenda 20 the minimum turnover is three and four respectively. This also explains precisely why the seed-first construction cannot recover the extra unit.

**Retire just one protected arrival instead.** Use the same strongest A loss first, then retire its forced outsider. Only $M-1$ partial originals and the new replacement can count at $t=k-2$. A whole A witness has $k-1$ remaining hits and is too large. Thus the gain is lost even with one such retirement. Shortfall $d+1$ remains attainable by the [unrestricted policy](campaign59_durable.md#the-sharp-shortfall-for-every-longer-withdrawal-schedule). This is a feasibility comparison independent of the price paid under protection.

**Installation.** Let $c_{ij}$ be the least swap price from public slot $i$ to a raw agenda of group $j$. For group prices $h_j$ take $v_i=\\min_j(c_{ij}-h_j)$. Every issue costs at least
$$
 k\\sum_jh_j+\\sum_{i=0}^{6k-1}v_{i\\bmod9}.
$$
Use $h=(-1,0,-1,-1,-3,-2)$ and $(0,0,0,0,-2,-2)$, taking the better bound. The [ledger](../artifacts/campaign61/horizons_roster.json) gives every $c_{ij}$, a realizing raw priority, both dual vectors, and matching assignments for $k=11,16,21$ and a separate block with 15 per group. A block adds ten complete rosters and costs 340 in both bounds. Concatenate it at the **beginning** to keep the phase of the base assignment. All assignments use agenda 24 at the fifth group and only raw 35 at A. The following construction supplies the matching upper bound even at the turnover optimum.

## How to reuse two types and keep a third in reserve

Use the first profile and $k$ copies of each letter outside A. In A use $563,562,561,560,559$ from strongest to weakest, with multiplicities $d+2$ on the first four and $d+3$ on the last. All can be furnished at the stated raw priorities. In each group the names have identical private witnesses except for the four nested partials in A.

For a new name $x$ use $x\\setminus U$ as its reusable exterior incidence. The policy ledger keeps the raw priorities, actual letter indices and triples of agenda, middle and seed. The following facts all use swap cap three from the particular source retired.

1. For each raw source there is a neutral letter inside $U$ missing $R$ and $C$.
2. There are 38 nonempty exterior incidences available in common across the installed sources. Every outsider hits every partial.
3. For each initial group and source, choose a first outsider missing at least one common private witness of that group. Its exterior incidence $X$ is common. Choose two other common incidences $Y,Z$ with $X\\setminus Y$, $Y\\setminus X$ and $Z\\setminus(X\\cup Y)$ all nonempty. The later realization of any type may use a different letter according to source. Only X and Y must have mutually private witnesses while both are in use. Z needs only a fresh clause on the final turn.

The first replacement supplies $X$ and keeps the remaining $k-1$ originals in the broken group visible. While all losses are in A, issue neutral names after the first. A common A witness and the first outsider suffice. At $t=1$ always issue $Z$, which then counts by itself.

After a loss outside A let $g_1,\\ldots,g_5$ be the remaining A multiplicities from strongest through weakest. Write $u$ for the current number of outsiders, before the next replacement and after the current retirement. At $t\\ge d+2$, check the levels
$$
 u,\\quad u+g_1,\\quad u+g_1+g_2,\\quad
 u+g_1+g_2+g_3,\\quad u+g_1+g_2+g_3+g_4.
$$
The last level is at least $t-d-1$ since at least one retirement was outside A. If $u\\ge t-d$ or a level lies in $[t-d,t]$, choose neutral. Otherwise one level is exactly $t-d-1$ by the gap bound. Add an outsider, taking X for the second and Y thereafter. This lifts the chosen level to the price target. At $2\\le t<d+2$ use neutral.

Here is why actual availability on the exterior clauses suffices. There are at most **six** X and Y names in total. The first mixed stage has at most two. Each subsequent compulsory increase after that stage loses access to at least one of the four positive-index levels previously in range. A level can lose at most one with each retirement while the threshold falls by one. It leaves the range only upwards and can never return. If the previous target was already met by $u$, another outsider cannot be compulsory. This gives at most four further increases. Also, at each compulsory increase the new total is at most $\\min(t-d,k-t)$, so at $d=0$ there are at most five in total.

For $t\\ge2$ the at most two X names always count. The Y names count unless there are more than $t$ of them. In that case $t=2$, or $t=3$ and $d\\ge1$. Either way the two X names already meet the target. Thus even the last stages pay for the promised coverage. Enumerating all remaining-multiplicity states at $11,16,21$ checks the bracket proof independently of the incidence construction. First steps are checked directly by counting visible names.

## Transfer

The common-incidence construction predicts that a shared predicate can be cheaper than a shared implementation. On the [priority registers](campaign61_horizons.md), require a common predicate but allow local completion after the register is known. In reverse, impose one common replacement **letter** per exterior type on this installation. The same six survivals and private-clause checks still suffice, but the proof at price three now needs a common representative from every retired raw source. The policy proves no such strengthening. A next test is to compute the minimum number of distinct admitted raw priorities attaining both optima and then to fix those priorities before revealing the retired group.
