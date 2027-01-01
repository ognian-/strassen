# LXV · Sending the same answer on either side of a loss

[Forecast](campaign65_renewal_predictions.md) · [Earlier client lists, definitions and prices](campaign64_renewal.md) · [Replay](sixtyfive/renewal.py) · [Calendar, memberships and calibration](../artifacts/campaign65/renewal.json)

A reply costing three names in each of two earlier experiments hides a different obligation in each. For proof memberships one early binary choice and one later bit suffice to precommit the last noisy purchase. For Green even the **entire** reply sent early requires exactly five names if the calibrated gain is known to the sender. These are single-service guarantees against every possible private installation in the stated list. No earlier transcript identifies the current one.

## The pooled proof calendar

Retain the original eight memberships, one noisy error across initial and suffix memberships, one fresh reliable membership, and the optimal suffix count on **each** old word. Every mask in each of the [two previous panels](campaign64_renewal.md#the-eight-proof-selections) is still available. This prices dependencies and edits on installed declarations. No theorem, export or verification status is inferred beyond [the proof audit](campaign62_renewal_clients.md#proof-status).

Pool the nine S and four T clients, identifying equal lists of eligible reliable masks. In the earlier notation these are eight $A$, one $B$, two $C$, and two $D=(C\setminus A)\cup\{128\}$. A change buys a fresh installation for the rest of the list until the next change. The first setting is free. We compare irreversibility of **physical purchases** with forbidding a later return even to an earlier mask. The calendar governs eligible masks for separate services. Reusing an installed mask does not require the service errors on distinct inputs to agree.

| Fewest changes using fresh names | Fewest changes forbidding return to a mask | Orders | Example deleting neutral $C$ |
|---:|---:|---:|---|
|1|1|8,580|BDDAAAAAAAA|
|2|2|23,478|ABDDAAAAAAA|
|2|3|3,822|DABADAAAAAA|
|2|4|2,730|ADABADAAAAA|

There are 495 orders after deleting $C$, each with 78 insertions. Every block containing both $A$ and $B$ is impossible. A block with $A,D$ requires 128. For a block with $A$ alone four further masks from $A$ are available, and for $B,D$ in any combination four masks in $B\cap D$. All these choices allow $C$. Thus with returns to a mask one can use 128, 42, 128 around the single $B$ as needed, using fresh names even on return. A single change suffices exactly when $B$ lies before or after all eight $A$.

Without return, at most one block can contain both $A,D$. The exact recurrence stores the previous block role and whether this unique permission is spent. Try an $A$-only role or 128 at $A$, a non-$A$ role or 128 at $D$, and the non-$A$ role at $B$. Charge one at a role change. At most four $A$ runs and three non-$A$ runs need distinct masks, so the role test lifts to actual permissions. The archive supplies an attaining mask word in each class. In the last example both $D$ occur between $A$ on opposite sides of the isolated $B$. One of the $D$ must cost two more changes. In contrast a **waiver** of $B$ at mask 128 needs no change and prices all orders, at one additional suffix membership there. Compare [deleting a real account edge](campaign65_horizons_veto.md), which can prevent a future request entirely.

## Binding the suffix before the reliable answer

Let $k$ be the private reliable mask. In the original order the sender sees its truth bit and transmits one of three names. Buying the suffix before any message fails even with unbounded reply size, because byte 19 leaves clients 5,6,7 and each pair can be together for some $k$. Any common single suffix would have to separate all three.

**Send the bit $[k\in A]$ before buying the suffix.** On yes use the required number of fresh noisy copies of mask 42, on no use 128. After the purchase send just whether the true answer differs from client 7's. These rules do not depend on the public byte except for the required count and physical name selection. Equivalently transmit the previous three distinct labels as a two-stage decision where the first stage identifies the installation class, using two distinguishable replies within each class. The early bit makes four joint pairs possible. It refines the shared zero of the former three-name code.

For example at byte 3 the two fresh copies of 42 distinguish client 3 from 6 or 7 while every $A$ separates 6 from 7. At 19 on $A$ the fresh 42 separates 5 from either remaining rival. Off $A$ the reliable reply separates 5 from both, leaving 128 to distinguish 6 from 7. The replay takes the union of possible clients on each public byte and two-bit answer over all attaining installations. It checks the required suffix distance strictly exceeds the sum of residual error budgets. Every suffix name avoids **all** possible reliable names on that byte and the old purchases. The opening, edit 34 and changed-body edge 32 stay distinct as before. A common two-name alphabet in the absence of an early indication already fails the earlier proof-panel test. At byte 19 each branch must still have two possible answers because the early bit depends on $k$ alone, each $k$ admits all three clients, and only one later noisy bit remains. Thus four terminal transcripts are necessary under this ordering. With no information about $k$ early the suffix cannot be bound at all.

## Five early names on Green

Keep all sixteen bins with pilots $A=g$, $B=g\rho$, $C=c(A-B)$ in units of known positive $v$. Let $1/2\le g\le1$, $1/8\le\rho\le1/3$, $c\in\{1,3/4,5/9\}$. Allow arbitrary private changes among those settings. An isolated demand still has all three possibilities even with only one change from the original mode to either alternative and no public date. Require the named surviving pair and $(A,B)$ after one pilot and its name disappear. As earlier there is no demand to identify $c$ on $AB$.

The original response after loss still needs exactly three names by the [physical triple](campaign64_renewal.md#green-calibration-gives-a-physical-three-way-collision). One might send the bit $[c=3/4]$ early and then report the survival of $A$. For surviving $A$ the ratios distinguish all possibilities. Without $A$, on the negative early branch comparing the larger value to $1/2$ does **not** generally distinguish 1 and $5/9$. For example $c=1$ can also yield $C<1/2$. Consequently this two-bit proposal fails if the late bit is required to mean survival. A valid two-stage code instead sends $[c=3/4]$ early and sends $[A\text{ absent and }c\ne5/9]$ late. This reconstructs the earlier three-way reply. For $c=5/9$, $C\le35/72$ ensures a pair in the shared zero cell with maximum below $1/2$ has lost $A$. Forcing the late bit to be survival requires **three** early mode names if all three pairs of absent-$A$ modes can collide, a test given below.

Now require the whole message before loss and permit the sender $(c,g)$, without $\rho$. Define $r$ as smaller over larger in the unlabelled bag. On $AB$ this lies in $[1/8,1/3]$, on $AC$ in $[2c/3,7c/8]$, and on $BC$ in
\[
                  I_c=[1/(7c),1/(2c)].
\]
In the last case the smaller value is always $B$. If the larger is $y$, gain is $y(r+1/c)$. With $A$ present it is $y$. Surviving-$A$ comparisons give no conflict because of the disjoint ratio intervals. For two modes $d,c$ of smaller and larger gain respectively exactly these gain ratios are forbidden for equal replies.

* Compare $BC$ at $c$ with either $AB$ or $AC$ at $d$. Take $r+1/c$ on the intersection of $I_c$ with the other ratio interval.
* Compare $BC$ at $c<d$ with $BC$ at $d$. Take $(r+1/c)/(r+1/d)$ on $I_c\cap I_d$.

Intersect the resulting closed intervals with $[1,2]$. Every point is realized by choosing $y$ for the smaller gain and solving for both attenuations $\rho$. Thus the conflict graph on all setting-gain pairs is exact, with vertices conflicting only when the desired outputs differ. In particular every distinct pair of modes has a $BC,BC$ conflict with suitable gains. This proves the survival-only statement above. Sending just the mode before loss, even without limiting alphabet size, fails within mode 1.

The following complementary finite tests prove the exact price **five**, using only rational arithmetic for the conflicts. Use normalized gains $2g$. For $v=28,40$ start with 1 and multiply successively by $(v+1)/v$, clipping the final point to 2.

* At 28 use all 21 **points** in each setting. The 386 directed conflict pairs make four colours impossible. The checker adds a clause for at least one colour per vertex and a prohibiting clause at each edge per colour. Multiple colours at one vertex can always be reduced to one.
* At 40 take the 29 **closed intervals** in each setting. Across intervals $[a,b],[e,f]$ prohibit identical colours whenever $au\le f$ and $bw\ge e$ for some forbidden ratio interval $[u,w]$. The 947 pairs admit the following five-colour words in setting order. A common endpoint may use either of its intervals.

```
11133344444002222233333111111
11111144444444222223244000002
11111144444000000000000000000
```

Decode by testing the three surviving pairs at each setting, recovering gains and attenuation ratios and keeping those matching the colour and physical ranges. The exact conflict graph guarantees uniqueness of the required output. The archived replay reconstructs the original hidden reading $M=T+(Y-gT)/(g\rho)$ at all pilot losses and the earlier named gains. The two other gain plates, phase, simultaneous constraints and sign-blind controls are unchanged and replayed.

Here the [prefix calendar](campaign65_horizons.md) suggests charging the times of the sensor and its fallback separately. In return, the five-name lower bound shows how to exclude a continuous response rule by a finite list of *actual* collisions. The interval upper works because all points in one bin use the same response. In the proof experiment each decided noisy name must likewise work on the whole block of private possibilities. Neither proof relies on independence between such obligations.
