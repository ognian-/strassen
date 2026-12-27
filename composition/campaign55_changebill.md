# When can waiting to buy the same signal help?

Keep the four actual [omission matchings](campaign54_transport.md) and their metrics. Start with two public positions at $P$, sell once to $Q$, then allow two consecutive resales to $R$ and $U$. At each date at most one position can be assigned a different name, with the two current names always distinct. The three transfer rates are $tD,uD,d_j$ in order. Charge $s w_y$ once on the first change of a position initially called $y$. Buying the name back confers no refund. Use both the max and the sum weights from LIV. All prices are nonnegative.

* Locked fixes the first original position forever. Survival requires at least one original position unchanged on each branch.
* **One change** allows the designated first position to change identity once. The second can be resold freely. This includes locking it in advance as a choice. Survival can permit a second change of the first position if the second position survives.
* Choosing which position has the one-change limit after seeing a branch imposes no restriction in three transitions. One position necessarily changes at most once. This gives the free-position control.

Choose $P$ **before** the signal in each comparison. The particular demand is public at the last transfer. The earlier purchase of a binary signal costs $f$ on every branch using it. We price only this extra information. The matching and the late service instruction remain mandatory.

## The obstruction and its first escape

**Paying at the middle date cannot help when the same fee is owed on every branch.** An early buyer can ignore the information until then. This holds under every one of the contracts, even if $P$ is subsequently optimized.

The demands, in order, are $a=\{4\}, b=\{5\},a,c=\{2,5\}$. The first target carries $a$, the second carries $b,c$. The late price for $b$ if offered a fixed state never exceeds that for $c$. Any signal cell containing $a,c$ already charges the full ambiguous price. Copy a policy on that cell, using its $c$ branch for $b$. Thus the original source and xor signals have no value alone. Even if either arrives free at $Q$, paying for the target selectively still cannot beat paying up front or never. The cell containing $a,c$ alone proves the lower bound. If a binary event separates both copies of $a$ from $c$, there are exactly two possibilities up to labeling. Either it reveals the target, or **it singles out the exceptional double request $c$**. Only this last event can create a strict timing advantage. This classifies all binary conditioning events on the four inputs. We grant the same event at $Q$ to all strategies. In the last case the remaining cell contains both copies of $a$ and $b$. Source and xor each leave $a,b$ together there. Buying the target is sufficient.

Here is an exact example. Designate position 3 in $P=(3,12)$ for one change. Set $t=1/4,u=1/2,s=1/4$. The fees where conditional purchase strictly beats the better of advance purchase and no purchase are

| Weight | Open fee interval | Best fee for the advantage | Strict savings there |
|---|---:|---:|---:|
| Max | $(1/4,4)$ | 1 | $3/4$ |
| Sum | $(1/4,11/2)$ | 1 | $3/4$ |

At max weight the unconditional early target price before its fee is $61/4$, a compulsory middle purchase costs $62/4$ before the fee and event-only service costs $65/4$. Set $Q=(3,2)$. If $c$ is announced, make the allowed change of 3 to 5. This costs $62/4$ total and uses no purchase. Otherwise buy the target. For $a,b$ respectively resell the second position to 4 or 5. The two bills are $43/4+f$ and $49/4+f$. At $f=1$ the unpaid branch is worst. At $f=1/4$ it ties the best advance strategy, and at $f=4$ the paid $b$ branch ties event-only service. The [ledger](../artifacts/campaign55/changebill.json) includes the optimality checks, the source-position matchings and both weight comparisons through references to the original offers.

## Exact intervals for any tariffs

Fix $P$ and a first sale $Q$ including the lost positions. Include this common first bill in all quantities. Let $A_Q,B_Q,C_Q$ be the individual best bills for $a,b,c$, each allowed a separate $R$. Write $X_Q=\max(A_Q,B_Q)$. Let $H_Q$ be the best bill on $a,b$ using one common $R$ and allowing separate final instructions. Then
\[
 T=\max(\min_Q A_Q,\min_Q C_Q),\qquad
 B=\min_Q\max(C_Q,H_Q).
\]
Here $T$ buys the target before $Q$, excluding its fee, while $B$ uses only the exceptional event. Advance knowledge can serve $b$ by copying $c$. Revealing $c$ later cannot improve the individual minima. A compulsory middle purchase before choosing $R$ costs $\min_Q\max(A_Q,C_Q)+f$. Without the conditioning event the ambiguous price replaces $H_Q$ by the analogous common-$R$ bill on $a,c$.

The conditional option costs
\[
 \min\left(B,\min_Q\max(C_Q,X_Q+f)\right).
\]
For each $Q$ with $C_Q<B$ and $X_Q<T$ take the open interval $(C_Q-T,B-X_Q)$. Exactly their union gives a strict advantage over $\min(B,T+f)$. All such intervals contain $B-T$ and have nonnegative lower endpoint. Indeed $T\le\max(X_Q,C_Q)$. Hence the advantage has one interval, with largest saving at the shared fee. The formulas include all optimal $Q$ choices, including the case that a different $Q$ optimizes each endpoint. Choice of $Q$ and of the actually served branch must be kept separate.

At $t=3/4,u=1/4,s=1/2$ the [checker](fiftyfive/changebill.py) tests every feasible initial pair with both tariffs.

| Rule | Distinct initial choices | Strict intervals, max | Strict intervals, sum |
|---|---:|---:|---:|
| Locked | 28 | 0 | 0 |
| Survival | 27 | 7 | 10 |
| One change | 210 | 20 | 20 |
| Free positions | 105 | 12 | 10 |

Locked has no conditional advantage at any tariff. Locking 2 makes completing $b$ equivalent to completing $c$. Locking 5 already satisfies $b$, so no purchase in the remaining cell is necessary.

## Free choice of the initial pair eliminates the advantage

Use the same formulas with minima over both $P,Q$, retaining a common $P$ in $T$. The proof works for both weights and all three unlocked contracts. Suppose there were a witness with $X_Q<T$ and $C_Q<B$.

To transfer one position from $y$ to a required destination $r$, after $Q$ the cheapest available direct move is optimal even among two-step transfers. For each intermediate name $z$ check
\[
 d_j(y,r)D(y,z)+d_j(z,r)D(y,r)\ge d_j(y,r)D(y,r).
\]
This checks the two direct prices at their crossing as in [LIV](campaign54_transport.md#knowing-the-target). The three destinations in this experiment pass for all sources. With both earlier dates available, triangle inequality for $D$ gives the same conclusion using the cheaper of $t,u$. A direct move also never raises the loss charge. Apply this bound separately to each position in a proposed path.

Let position $x$ supply 4 on the $a$ branch. If that position could also supply 5 on $b$ within the $X_Q$ bound, even tested as a single trajectory without the other position, take that original name with a fixed 2. Transfer directly to 4 or 5 after advance target disclosure. If its original name is 2 instead, start at $(2,5)$ and use the transfer to 4 only for $a$. Both choices contradict $X_Q<T$. Thus $x$ neither starts nor stands at 5 and the other position $y$ supplies 5 for $b$. Moreover $y$ cannot stand at 2 in $Q$. From 2 the direct move to 4 is no dearer than to 5 under the respective tariffs. That would give the same contradiction using $y$ for both demands.

On the $c$ branch, if $x$ supplies 2, start instead with its original name and a fixed 5. Repeat its move to $Q_x$. After the event transfer it directly to 2 on $c$ or use the early part of its best remaining direct plan for 4 in the other cell. The latter already serves $b$ by the fixed 5. This gives an event-only bill at most $\max(C_Q,X_Q)<B$.

Otherwise $y$ supplies 2 and $x$ supplies 5. Both must change after $Q$. Their combined transfer cost alone is at least $(8+6)\min(u,1)$, by the minimum nonzero distances into 2 and 5. Together they also lose both original service charges. Start instead with $(4,5)$ and only on $c$ transfer 4 to 2 at cost $9\min(u,1)+s w_4$. This is no greater since $2\min w_i\ge w_4$. Again $B\le C_Q$, impossible. If even the initial pair can depend on the paid target, the early transfer bill is zero, so that more permissive timing cannot create an advantage either.

## Reproduction

The [records](../artifacts/campaign55/changebill.json) price everything in quarters. State index $210h+14a+b-[b>a]$ is the ordered pair $(a,b)$ with the two-bit lost-service mask $h$. Each path stores indices at $Q,R,U$, extra fee and total. Each policy records its value, a path for every input in the given order and indices of all worst branches. The policy columns give blind, early, compulsory middle and event-only, followed on strict cases by the two endpoints, best fee, saving and conditional policy. The shift panel includes every positive lower endpoint at the second test prices. [Independent tests](../test_composition55_changebill.py) verify the transfer, mask and service rules, equality cases and interior optimum. The same timing distinction explains why a reliable address in [noisy comparisons](campaign55_stopaddress.md) changes the total path bill only if a received transcript can affect a later choice.
