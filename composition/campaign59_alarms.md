# LIX · Five local warnings and a common statistic

[Walk and rate region](campaign59_calendar.md) · [Prefix census](../artifacts/campaign59/calendar.json) · [Slope certificate](fiftynine/alarms.py) · [Intervals](../artifacts/campaign59/alarms.json) · [Independent checks](../test_composition59_calendar.py)

A sender about to order the first repair swap may know only a **warning** per board. Model it as a fixed deterministic function of the loss on that board, applied separately to each. The sender gets the entire warning word. Exact addresses arrive after the first movement but before the second. We ask for the same three-date rates as for full information, counting histories at movements 1, 2 and 5. We price the sensor separately. A common statistic, when allowed, depends on the whole input, arrives with the warnings and has $o(n)$ bits. No charge is transferred between boards.

**With a common statistic the exact minimum to preserve the entire end-3 region is five warning values. Without the statistic these five values fail.** Seven values suffice without one. The remaining six-versus-seven question is about this particular time of release. At end 1 two warnings suffice even without a statistic, by the two exclusive first actions and their simultaneous optimal continuation.

## A three-date check before passing to rates

On end 3 no single swap can serve both $a,f$. A single causal mark before any information is therefore too late even on one board. The two fixed partitions below illustrate what a coarse warning can force, with every assertion valid on all powers.

* Reveal $abcu$ versus $defv$. The first case must take 4 because it might be $a$. The second must take 11 by intersection of the first moves for $d,f,v$. Then $u,v$ cannot share a last history. This enforces $8^n$ leaves, attained with $2^n$ prefixes at both earlier dates.
* Reveal $abc$ versus $defuv$. The actions are again 4 and 11. Now $a,f,u$ force different second prefixes, since under 11 no continuation through the same second action can serve both $f,u$. This enforces $3^n$ second prefixes, attained with $7^n$ leaves by X,Z,W.

For products, varying any symbol within its warning while holding the whole warning word fixed proves the same compulsory first actions. Conversely the [one- and two-board enumeration](campaign59_calendar.md#small-boards-and-the-first-extra-message) gives the full-information comparison on the same dates for both the eight- and four-letter tests. A sender seeing every address at movement one can choose its first action **according to its proposed continuation**, even for $u$.

More generally, on any finite tree of legal histories with full information and three fixed dates the upper rates are characterized by requiring, for every input law, a single legal channel with the three bounds
\[
           I(X;P_1),\qquad I(X;P_1,P_2),\qquad I(X;P_1,P_2,P_3)
\]
below the corresponding budgets. Here $P_j$ records the new segment at its date. The independent-coordinate proof at each date works on the same averaged channel. In the [type proof](campaign58_rates.md#a-general-two-date-calculation) round the **complete** joint types once, then add a third conditional covering step under each chosen pair. The costs add by the information chain rule. With only a warning at date one an additional nonanticipation constraint is necessary. It is often insufficient to check this constraint separately on every input law since the sender may not know which law to use.

## Why these five suffice if the counts arrive

Choose
\[
                        ab,\quad c,\quad de,\quad fv,\quad u.
\]
Use the physical forwarding table for other losses. The common statistic gives counts of $a,f$ in the two mixed classes, at most $2\lceil\log_2(n+1)\rceil$ bits. Replace $d,e$ in the planning law by an equally weighted split of their total. These two letters have identical parent menus, but need different final children.

For this law use a mixture of the allocations from the rate proof, which meets both rate budgets. In every such channel the probability of choosing first action 4, written in the order of the five classes, is a mixture of
\[
                    1,\quad \frac12,\quad j=\frac{1-k}{2-k},\quad 0,\quad r.
\]
The remaining probability uses 11. In particular two hidden distinctions in $ab,fv$ have deterministic first actions. The sender can round the counts of first actions **within each warning** before learning anything further. There are at most $2^n$ possible first histories. Only the split $de$ can be correlated with the assignment invisibly.

To see why this still works, combine $d,e$ into one letter while covering second actions. The combined word, first actions and all their joint counts are known at this point. Use the conditional type construction under each encountered first word, grouping also by its combined type. The number of distinct first words of the chosen marginal counts is at most $2^{nH(P_1)}$. If we used all these words we might spend more than the desired $2^{n I(X;P_1)}$ in the joint count. Instead **choose the first words by type covering on the warnings**, with the common counts as an extra polynomial index. This achieves the latter exponent because the conditional first law factors through the warning. Keep one selected word per requested warning word. The first conditional counts then hold for every refinement after combining $d,e$. Complete the second stage under that word, then cover the final lists for the combined word. For the last expansion allow both choices at every $de$ position. This multiplies the last count by $2^{n_{de}}$, exactly the increase of the last information under the equally weighted split. The earlier informations are unchanged. Rounding and the union of polynomially many types cost $O(\log n)$ further bits. With separate $a,b,f,v$ warnings this argument also proves the seven-value upper bound without extra counts.

## Why fewer cannot suffice

Use the corner with early base two and the least achievable terminal base. In the formula for $B$ some active $\theta$ lies in
\[
                    39/64 < \theta < 41/64 .
\]
Indeed the [upper interpolation outside](../artifacts/campaign59/alarms.json) works there at $(2,7.4969)$ while the [lower certificate](../artifacts/campaign59/support.json) exceeds that price inside. Taking the maximum over the compact interior interval proves attainment. Throughout it, $t=2^{-1/(1-\theta)}$, $1/2<r<1$, $0<j<1/4$.

Use independent letters of probabilities $p_i=z_i/B$. In any limiting averaged channel at this corner, both information bounds must be tight. Here is the equality argument on actual prefixes. For a first-two-action parent with conditional law $s$ on X, Y or Z, every last letter is a singleton. Writing $H$ for entropy, one has
\[
              w H(s)+\sum_i s_i\log_2 z_i\le0
\]
with equality only at $s_i=z_i^{1/w}$ on its **whole** menu, by relative entropy. For a parent contained in W, bound the posterior entropy after the last action by that after the second. This gives $H(s)+\sum s_i\log_2 z_i\le0$, with equality requiring the whole W posterior and no further information. Averaging proves the lower bound $\log_2 B$ on the weighted information. A strict subset of each available maximizing menu is impossible in equality. The only possible positive parents therefore have full projected menus.

Sum their probabilities by menu. Since $a,f$ have unique menus, X and Z get $z_a^{1-1/w}/B,z_f^{1-1/w}/B$ respectively. Then $b$ determines Y and the remaining mass determines W. The posterior equalities give exactly the allocation in the rate proof. By the physical census a full X or Y starts in $\{4,12\}$, a full Z or W starts outside. The conditional probabilities of this event on the eight letters are precisely the five **distinct** numbers above.

For independent inputs the average single-coordinate channel to the first move must factor through the warning in the limit. Even with an extra statistic of entropy $o(n)$, conditional independence given the warning word gives
\[
 \sum_i I(X_i;P_{1i}\mid S_i)
 \le I(X^n;P_1^n\mid S^n)\le o(n).
\]
Here $S_i$ is the per-board warning. Convexity at the common law gives the assertion for the averaged channel. Thus five warning values are necessary and at size five their classes on the eight letters are forced.

## Why the totals matter

Remove the common statistic. Under the forced five warnings, the individual first actions on the first independent law are in fact 4 and 11. The class $ab$ forces 4 by $a$. A full Y used with first action 12 would have to serve $b$ with positive probability, impossible. The class $fv$ uses 11 by the full Z action on $f$. A full W must then use 11 by its positive probability on $v$.

Keep **the identical law of warning words**, moving all probability of $b,e,v$ to $a,d,f$ respectively. Hence the same averaged first channel must still be used. Denote the eight original probabilities by $A,B',C,D,E,F,U,V$. Let
\[
 h(x,y)=(x+y)\log_2(x+y)-x\log_2 x-y\log_2 y,\quad
 s=A+B'+C/2+(D+E)j+Ur .
\]
The first information on the new law is
\[
          I_1=h(s,1-s)-C-(D+E)h(j,1-j)-U h(r,1-r).
\]
Under 4 the second action separates $a,d$. Under 11 it separates $u$ from **all** of $c,d,f$. These are facts about the actual prefixes. In particular a path starting $11,14$ could have served $e,u$, explaining the choice to move $e$ as well. Conditional on the first action and then restricting to either separated subset only decreases the information lower test. Consequently
\[
 I_2\ \ge\ I_1+h(A+B',(D+E)j)
      +h\left(C/2+(D+E)(1-j)+F+V,\,U(1-r)\right)>1.001 .
\]
The final inequality uses [outward interval evaluation](fiftynine/alarms.py) on 256 pieces of width $1/8192$ at 25 decimal places. This contradicts the early budget of one bit. It is a two-law obstruction even though each law by itself has a feasible warning-respecting channel.

**Next test.** Separate $a,b$ but leave $f,v$ together, then try the opposite. Under 11 the remaining freedom is how many $v$ use W with $u$. Determine whether a single first allocation covers every split with later adaptive routing. Compare a bounded global signal with the two counts. For other dates retain the actual shorter menus and the conditional dependence on the initial order.
