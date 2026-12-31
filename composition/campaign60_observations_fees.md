# An outside activation fee buys a fourth interval

[Question](campaign60_observations.md) · [Symbolic induction and linear tests](sixty/observations_faces.py) · [Results](../artifacts/campaign60/observations_faces.json)

The side paying a fixed fee matters. Keep the [two-arm service and job-start convention](campaign59_spiralrights.md#how-many-price-intervals-can-appear), caps $(2,1)$, $k\ge1$ possible returns, nonnegative mismatch and move charges $f,w$, no flag charges, $p>0$. Let $H\ge0$ be a separate licence paid once by the service on any branch using arm 4, including initial use. Let the outside service post

$$
  Q=A+\min(\lambda p,\mu p+D),\qquad \lambda\ge\mu\ge1,\quad D\ge0.
$$

Charging extra waiting jobs on a contract increases its slope. These deterministic quotes are disclosed before purchase. Discovering the quote only after starting service would require a different policy definition.

**All Busy horizons.** With $A=5+f$ there are at most **three** strict advantage intervals for either demand, for every $H$ and both delayed slopes. With arbitrary $A$, including outside activation, the maximum is **four**, already at $k=2$.

Take demand $233$, $f=24/5$, $w=1/10$, $H=0$, slopes $3,1$, $D=12/5$. Without activation there is only $(17/2,\infty)$. Add $34/5$ to both outside contracts. The exact strict set becomes

$$
 (2/5,1/2)\ \cup\ (11/10,13/10)\ \cup\ (7/5,29/20)\ \cup\ (17/10,\infty).
$$

For an independent control use $k=3,f=10/3,w=1/30,H=0,A=5+f$. Keep the base quote and permit one extra contract using
$\min(32p,9p/2+47/10,p+203/30)$. This gives
$(23/135,1/5)\cup(1/3,19/30)\cup(1,13/12)\cup(11/10,\infty)$.
Removing the middle or the last option leaves three or two intervals. Removing the first keeps four but introduces positive outside activation.

## Finite proof at unbounded horizons

Generate every [legal triple](fiftysix/reserved.py) $(r,t,z)$ of completed outsider, interruption and return from layout $q$. Retain a row
$(a,b,c,d,e,g,l)$ denoting
$a+(b+gn)p+cf+(d+ln)w+eH$.
Here $n=0$ at the base horizon, increasing by one per two further returns once periodicity is certified. Immediate service uses base $1+2[2\text{ purchased}]+3[3\text{ purchased}]$, wrong final jobs and the 4 licence indicator. Purchases persist on their actual branch. Take the maximum of immediate service, completion at $r$, and the continuation via $t,z$, adding every changed job and start on the corresponding route. The initial presence of 4 costs one start regardless of multiplicity. Within each maximum remove coefficientwise smaller rows. Remove a policy if some other policy has each of its rows coefficientwise bounded by a row of this policy. Both deletions hold for every nonnegative tariff and $n$.

At all twelve states retain exact diagrams through six returns. Match the lists at four and six and subtract the start and move entries to form $g,l$. The lift at $n=0$ is checked at four. Two applications of the same legal recursion with dominance in seven coordinates return exactly the lifted diagrams with $b,d$ replaced by $b+g,d+l$. This equality proves sufficiency inductively at even horizons from four, and one update gives the intervening odds. Initial states give five cases, $1,2,3,4+2n,5+2n$, stored in that order. On $232$ each list has only three policies. A policy wins on an interval by linear inequalities.

For $233$ use a second small certificate. To have at least $m$ components there must be $2m-1$ increasing positive prices alternating strict win and failure, permitting equality at a failure. Introduce variables standing for $U_i=np_i$, $v=nw$, $S_i=\lambda p_i$, $T_i=\mu p_i$. Relax the first two to arbitrary nonnegative nondecreasing $U_i$ and a nonnegative $v$. Relax the other two to $S_i\ge T_i\ge0$. For every actual slope pair $(b,g)$ and $B=S,T$ retain the following restriction. The sequence

$$
 0,\ B_1-bp_1-gU_1,\ \ldots,\ B_{2m-1}-bp_{2m-1}-gU_{2m-1}
$$

is either nondecreasing or nonincreasing because its physical value is a single constant times the price. Use the same variables across all rows and prices. Each alternating test is now a Boolean combination of rational linear inequalities. All five are infeasible for $m=4,A=5+f$, and again for $m=5$ with $A$ free. The attached verifier replays the ten infeasibility tests with Z3 linear real arithmetic. Every physical counterexample would also solve the relaxation. The witnesses above use literal tariffs, obtaining endpoints by intersection on each policy followed by union with isolated ties left out.

At ten returns with $H=0$ and the original $11,1$ slopes the two controls $(f,w,D)=(1,1/78,3),(9/10,1/1000,2527/1000)$ reproduce
$(4/13,49/156)\cup(9/26,\infty)$ and
$(0,173/3000)\cup(297/1000,299/1000)\cup(3/10,\infty)$.


## First and the two-step limit

With $A$ arbitrary, $\mu=1$ and $\lambda\ge k+1$, First still has at most one strict interval. The [LIX argument](campaign59_spiralrights.md#first-has-a-common-comparison-point) bounds all effective slopes by $[1,k+1]$ using the two-step limit below. The licence only increases the cost of the first later use of 4 relative to any uncharged immediate stop. Each policy's relative cost decreases weakly to the quote kink and increases weakly afterwards, so the common comparison survives.

A wait increasing the late slope from one to two instead can split First. With zero activation fees, first slope $k+1$, late intercept $D$ and the same base $5+f$, each example has empty strict set at late slope one.

| Demand | $k$ | $f,w,D$ | Strict set at late slope two |
|---|---:|---|---|
| 233 | 5 | $97/32,1/32,91/16$ | $(227/160,47/32)\cup(47/32,\infty)$ |
| 232 | 9 | $24,3,119/2$ | $(29/4,21/2)\cup(21/2,\infty)$ |

Reducing $D$ to $363/64$ and 59 respectively gives positive gaps, with intervals $(91/64,93/64)\cup(95/64,\infty)$ and $(29/4,10)\cup(11,\infty)$. An all-horizon maximum for First at the altered late slope remains open.

**No cap increase permits consecutive double starts.** Each job moves at most once in a full round by the lock. A double therefore ends with two jobs on 4, leaving only one new starter possible on the next completion or return. This works even with both caps removed. The test checks every cap pair through three on both legal rules. Under First with $(2,1)$ a returned double must start with 4 absent. The next **return** gives zero starts, although the next completion can add one. This follows by the two allowed forms of return from $abb$, changing the singleton to the missing letter or both repeated slots to it. An initial 4 similarly blocks starts on that first return. These are exactly the conditions for the old $j+1$ cumulative bound at round $j$ including a possible completion.

Relaxing the return cap by one makes **two followed by one** possible indefinitely, even at outward cap one. In First use $433\to443\to344$ and $344\to334\to433$, with the intermediate positions denoting the actual interrupted layouts. Each changes one repeated job on interruption, the singleton and the other repeated job on return. With Busy under the original caps the same swaps are available by changing the singleton and one repeated job first. For either such rule the sharp maximum through $j$ returns including the initial charge becomes $1+\lceil 3j/2\rceil$, by pairing rounds. This is the first loss of the old slope bound without violating the impossibility of adjacent doubles.
