# Successive returns and the reference reservation

**A third price interval is possible even with one move each way.** The extra interval comes from a second reservation rule in the competing quote. With the original quote there are still at most two, however many times the outsider can return. The [first proposed change](fiftysix/return_predictions.md) still gives only two on the exact slice below.

## What is paid on a branch

Follow the [three-job rules](campaign54_flags.md) with unresolved pair $S$. An outsider nomination costs the flag $h$ on both answers, and after nomination the possibility of a return costs $g$ on both its answers. When the obligation returns, complete the new layout. It becomes the initial layout of another round, with its busy locks released. Stop at service or after the second return. Thus the five leaves pay
\[
             h,\ h+g,\ 2h+g,\ 2h+2g,\ 2h+2g .
\]
There is one eventual service, hence one waiting and mismatch bill. Charge $w$ per job actually moved. The arms 2 and 3 cost their labels once each on the branch that uses them. Keep all [three release rules](campaign55_releasebill.md) for arm 4, including every new job start in the last one, with all initial occupants reserved together. A partially started job is charged at start. The public $p$ and all the other prices are nonnegative.

The [enumerator](fiftysix/reserved.py) keeps the serving positions and all started jobs. Its paths are $(q,r,t,z,s,u,v)$ with outsider layouts $r,s$, layouts at interruption $t,u$, and returns $z,v$. Thus the last two branches have purchased and moved along $q,t,z,s$ and $q,t,z,u,v$, respectively. The [ledger](../artifacts/campaign56/reserved.json) gives all unit-cap frontiers under Joint, Drain, Busy and First for both duplicates. A row $(a,b,c,d,e,l)$ costs $a+bp+cf+dw+eg+lh$. Take the maximum of the rows within a policy, then the minimum over policies. Deletion requires pointwise coefficient domination by a row in the opposing maximum. The branch generator accepts independent caps.

## A bound for any number of cycles

Against the original $5+f+p$, every policy starting with 4 has only upper thresholds and constant tests for strict advantage. A policy starting without 4 has paid both other arms. Its first purchase of 4 would supply a serving branch with at least one mismatch, already too dear. This applies to interruption too, since the completed outsider branch contains that same job start. Thus policies starting without 4 can win only by staying without it, giving lower thresholds alone. The union has at most two intervals. An injective service cannot strictly beat the original quote. This proof survives arbitrarily many returns, independently of both caps.

At zero fees and $p=0$, a two-arm plan beating the reference can always use arms 2 and 4. In pair order start at $(2,2,4)$, with the outsider last. Drain may move to $(2,4,4)$ then back. Joint may retain the original layout on a return. For Busy and First no started job may be reversed. Working with two available arms forces a complete swap of all three positions after a return. With two available outward moves, Busy uses
\[
       (2,2,4)\longrightarrow(2,4,2)\longrightarrow(4,4,2).
\]
With two return moves it can instead start just one pair member, as First must. Exchange arm names on the next cycle. These same paths work at every repetition. Buying both 2 and 3 cannot be strict at these prices. Consequently Busy succeeds exactly when the caps sum to at least three, and First exactly when the return cap is at least two. The [replay](../test_composition56_reserved.py) checks both directions on every cap pair and unresolved pair. The direction of the advantage in LV survives repeated service.

## Exact repeated price in Drain

For $(2,3,2)$, $S=\{0,1\}$, allow one move on each leg. With $k\ge1$ possible cycles and job release, the best two-arm bill is
\[
 k(h+g)+2kw+\min(3+(k+1)p+2f,\ 6+f).
\]
Here the duplicate pair must use the same arm. Each outsider must move one member of that pair onto the other arm. The return must undo that move. Thus each cycle starts exactly one more job on 4 if present. At the final return the best initial configurations on $\{2,4\}$ and $\{2,3\}$ have at least two mismatches and one mismatch respectively. Using $\{3,4\}$ has at least two mismatches and costs one more than using $\{2,4\}$. The repeating layouts $224,244,224$ and $332,232,332$ attain both lower bounds with no earlier branch dearer. The second duplicate $(2,3,3)$, $S=\{1,2\}$, has the same minima at $w=0$, via $244,224,244$ and $233,223,233$. There the expensive mismatch on the latter plan is forced on the outsider. In fact with $\{2,4\}$ the initial two 3 demands already cost two mismatches. With $\{2,3\}$ either the initial arrangement costs a mismatch or the outsider must do so. The remaining arm choice $\{3,4\}$ forces at least two mismatches on one of the two layouts.

First let the reference pay the cheaper of $k$ repurchases or retention for $D$, so its price is $5+f+\min((k+1)p,p+D)$. Write $L=2-f-k(h+g)-2kw$ and $H=1+k(h+g)+2kw$ for the first duplicate. The exact strict test is
\[
   \left(L>0\ \text{and}\ kp<L+D\right)
   \quad\text{or}\quad p>\max(H/(k+1),H-D).
\]
At $k=2,f=7/4$ and zero remaining fees the gap is $[1/8,1]$ for $D=0$, and $[1/4,3/4]$ for $D=1/4$. The price changes both endpoints but adds no component here.

## A third component with a credited emergency quote

Change the outside option explicitly. It promises both normal and interrupted operation. Normal reservation costs $p$. Emergency service has four replacement starts available, with credit $1/8$ on each start and the option to cover all four for $7/8$ total. The quote charges the worse service bill
\[
       5+f+G(p),\qquad G(p)=\max\{p,\min(4(p-1/8)_+,7/8)\}.
\]
It is nondecreasing. These contractual credits apply only to the competitor. They model a different reservation schedule, independent of the internal job movements. They are an additional experiment, separate from the first registration.

At the same two-cycle prices the exact strict region for two-arm plans is
\[
       [0,1/8)\ \cup\ (1/4,3/8)\ \cup\ (1,\infty).
\]
Indeed use $3p-1/4<G(p)$ or $1<G(p)$, splitting at $1/6,11/32,7/8$. If injective service is also available on our side, replace the middle interval by $(1/6,7/8)$. Whenever the quote exceeds $5+f+p$, holding $234$ wins with no movement. Where it equals that amount, no policy with an injective serving branch wins. The excluded endpoints are ties. Both duplicates obey these conclusions. A changing reference has to be specified to count intervals. For example, the first tariff is concave, whereas this one has a new upward change in slope.

This is a reverse test for [repeated transport](campaign56_rarebit.md). A worst service bill can increase with every added obligation even when the saving over a competing contract reverses direction. In both tests the contract specifies which starts incur new charges. Open questions include the sharp maximum over other changing references with boundedly many rates, the first tariff across all caps and the full positive-fee comparison between Busy and First after multiple returns.
