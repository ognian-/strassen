# One named deletion after merging interval jobs

[Prediction](fiftysix/continuations.md) · [Earlier prices](campaign55_overwrite.md) · [Continuation ranks](campaign54_hall.md#smallest-sufficient-message-at-a-legal-cut) · [Counts](../artifacts/campaign56/onedelete.json) · [Verifier](fiftysix/onedelete.py) · [Independent tests](../test_composition56_onedelete.py)

Take $t$ of the $n$ public job names, one nonempty interval per job on $m\ge n$ sites. The request names **one** job to remove, without its old interval. The output after arbitrary refills to $n$ jobs is feasibility of an injection. Temporary failure is allowed. At full tight capacity with twelve jobs this takes **59 bits**, versus one for an uneditable result and 76 for arbitrary deletions. The distinction comes from directed reachability across the intervals.

## One response without the unedited state

Let $v_i$ be the ordinary LIV profile for the list excluding $i$, with its rejecting value when impossible. After deletion the retained jobs have $f+1=n-t+1$ slots of future demand. Every distinct tuple $(v_i)$ must remain distinct. Request the differing name, then use an interval repeated just past its smaller threshold, filling the remaining demand by whole-line jobs. Rejection versus feasibility needs whole-line jobs only.

For $t\ge2$ that tuple also handles **no deletion**, arbitrary further merges and requests for names arriving later. If some entry rejects, so does the intact list. Otherwise start with $q(J)=\min_i v_i(J)$ on each nonempty interval. Subtract one precisely where
$$
                     \max_i v_i(J)=|J|-t+1.
$$
Cap the resulting array at $f$ and take minima over supersets. This recovers the intact profile, with any negative value signaling rejection.

Indeed if $|J|<n$, the displayed test forces *all* the other $t-1$ jobs inside $J$ for each deletion. A strict superset would give strictly higher slack and the cap cannot be active. Thus all $t$ jobs are inside, and this one deduction is exact. At $|J|\ge n$ even the corrected value cannot fall below $f$. Elsewhere the uncorrected deletion minima already bound the original profile from above. Conversely each intact minimizing window of slack below $f$ either contains everybody or admits a deletion outside leaving that slack unchanged. This proves equality, including a failed full list with every deletion feasible. For $t=1$ all deletions coincide. With deletion optional retain the ordinary singleton instead.

At a join use the ordinary LIV merge once for each name, replacing the appropriate child by its deletion row. This is sufficient even with several children read simultaneously. Write $B_t$ for the ordinary alphabet, $b_t$ for its bit width and $D_t$ for the editable alphabet. For explicit counts start with $D_1=B_1$, append each singleton type, merge every old row with it and add the old intact rank as the new row. Sort rows and discard duplicates. Each retained sorted list with multiplicities $u_j$ contributes exactly $t!/\prod_j u_j!$ to $D_t$ because all renamings occur and the intact profile is determined. This finite recurrence works at arbitrary $m,n$.

## Failures have one surviving profile

An infeasible list with some successful deletion has a unique minimal dependent subset $C$. Indeed any minimal failure in the original jobs remains dependent under adding more jobs, and two distinct minimal failures would still leave a failure on deleting any one name. To see the latter, take their witnessing Hall windows or site unions. Each has exactly one more job than sites. Their common jobs are feasible so the union exceeds its sites by at least two. The successful deletions are precisely $C$. Any future jobs yield the same result after any of these deletions. If refills failed for one deletion but passed another, the expanded list would have two distinct minimal failures, which the same argument excludes.

A circuit of $c$ jobs has neighborhood a consecutive interval of $c-1$ sites by minimality and the interval condition. Thus its surviving profile has a run of at least $c-1$ sites of rank zero. Conversely such a window contains singleton pins on each site in the [canonical rook presentation](campaign54_hall.md#a-partition-on-one-more-vertex), none removed as spare saturated arcs since the cap is positive. Replace $c-1$ consecutive pins by $c$ copies of their hull. Removing any one restores the same response, since all its sites must be occupied. So each live $(t-1)$-profile with longest tight run $a$ contributes $\sum_{c=2}^{\min(a+1,t)}\binom tc$ dead states. Add one all-reject state for $t\ge3$. At $m=n=t$ the surviving profiles are precisely the nonempty masks of possible free sites and tight runs are runs of their complement. A binary run counter suffices. The panel compares this formula with every stage through six sites.

## Counting the live end states at all tight sizes

Fix $t=n=m$. In one perfect assignment draw arrows from each occupied site to all sites allowed to its job. A deletion frees the site $x$ of the deleted job and exactly the sites reachable from $x$ are possible final holes. Shift the occupants of a simple path toward its end to free the last vertex. Conversely compare any new assignment with the fixed one and follow the alternating path. Reachability sets are intervals since extending a reached site appends an interval containing it. These sets can include sites **outside** the deleted interval. For jobs $[1,1],[1,2]$, deleting the first can free site two even though that job could never occupy two.

The complete reachability relation is a reflexive transitive relation on the sites with interval rows. Conversely every such relation is realized by making the rows themselves the job intervals. It is determined by the multiset of named responses. For each distinct response interval $M$, its originating sites are exactly the points in $M$ outside all strictly smaller response intervals contained there. Indeed a site reached from $M$ has response contained in $M$ and every site reaches itself. These origins are the strongly connected component of $M$. A relation whose component sizes are $k_j$ therefore contributes $n!/\prod_j k_j!$ labeled answers.

Here is an efficient [inclusion–exclusion recurrence](fiftysix/_sources.py). Use exponential series $V(z;x,y)$ for the live counts weighted by $x^p y^q$, where $p,q$ count closed prefixes and suffixes, including empty and full (one each on the empty line). Closed means no arrow out. The factorial labels cancel on multiplication. In copies of $V$ replace $x^p$ by $x+\cdots+x^p$ for a right extension into a gap from a selected source to its left. Replace $y^q$ by $y+\cdots+y^q$ for a left extension from the right. Call the replacements on $y$ alone, $x$ alone or both $L,R,M$ respectively. Put
$$
 A=\sum_{j\ge1}\frac{z^j}{j!}V(z;1,1)^{j-1},
 \qquad W=LA-WMA,\qquad V=xy+WR .
$$
All positive sizes follow recursively since $A$ has zero constant coefficient.

Mark any nonempty collection of source components (no incoming path from outside) with alternating signs, starting positive for one. The total weight of each nonempty relation is one. In order of marked positions the members of each marked component are consecutive, since it reaches its entire span and cannot reach any other marked point. No unmarked row can cross a marked point. The intervening gaps thus carry independent relations. Within a marked component of size $j$ the $j-1$ gaps are completely spanned, producing $A$ including the factorial for its identical labels. No prefix or suffix can stop between members of that component. In the gap to its right the source may reach any closed prefix. These are precisely the choices preserving interval rows and transitivity, since no gap reaches back. If it takes the $i$th such prefix starting with zero, $p-i$ prefix cuts survive there. The suffix count obeys the reversed rule, independently, even when two extensions overlap. The exterior gaps contribute $L,R$ and shared gaps contribute $M$. Summing $LAR-LAMAR+\cdots$ proves the equations. This is also a reverse test for separating geometric incidences by histories. Identification by mutual reachability alone fails on two sites. The alternating counts with directed extensions recover the actual response census.

## The last address and the full installation

Follow LV's rectangular tables with one packed output per tuple and public input order. Use the specified stream with one table per distinct operation and arity. Each new job arrives as an interval and the leaf converter to $l=B_1$ types costs $\binom{m+1}2 b_1$ bits, paid once. Let $d_t$ be the bit width of $D_t$. Charge
$$
 A_i=lD_{i-1}d_i,\quad R_i=iD_i b_{i-1},\quad J_i=lB_{i-1} b_i
$$
for editable append, deletion projection or ordinary append. Appends start at two. Projection at one is free. For an optional request at any time the installed cost adds all three sums through $n$ to leaf conversion. For a single public request date $t$ add $A_2,\dots,A_t$, $R_t$ and $J_t,\dots,J_n$ with $J_1=0$. Each separate table here addresses all its indicated inputs. As a different implementation, a **single final lookup** including the request and all remaining literals costs $tD_t l^{n+1-t}$ bits on its own. It receives the refill even if an intermediate answer already fails. At $t=1$ with certain deletion one can drop the editable state, a separate optimization. These are prices for the specified interfaces. No minimality over alternative installation schedules or code-specific wiring is assumed.

| Jobs and sites | $D_{n-1}$ | $D_n$ | Single lookup before / after last literal | Installed stream before / after | All dates |
|---|---:|---:|---:|---:|---:|
| 3,3 | 36 | 121 | 2,592 / 2,178 | 606 / 2,883 | 3,207 |
| 4,4 | 739 | 2,380 | 221,700 / 95,200 | 23,025 / 137,660 | 151,085 |
| 4,6 | 2,750 | 10,282 | 2,112,000 / 658,048 | 107,424 / 914,740 | 973,776 |
| 5,5 | 22,107 | 71,954 | 19,896,300 / 5,396,550 | 1,298,886 / 8,109,200 | 8,804,147 |
| 6,6 | 946,392 | 2,912,591 | 2,086,794,360 / 366,986,466 | 92,891,880 / 592,352,568 | 639,323,070 |

Delaying disclosure until the final literal has been consumed lowers the one lookup here while raising installed storage. At twelve tight sites the last editable count is $418550084561671409$ live plus $4035096$ dead. One final table would take $391762879153501288680$ bits. Projection followed by the ordinary final table takes $60271212177461736720+319488$. The two smaller entries after each price pair in the archived late rows are state plus name bits separately, and jointly indexed state and name plus the remaining typed literals. No table of that scale was allocated. Only the end-state formula was evaluated at twelve, since the general recurrence explicitly enumerates intermediate orbits. Counting the penultimate state there without such enumeration remains open.
