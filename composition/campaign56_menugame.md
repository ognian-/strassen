# LVI · When to enable a route and when to buy its price

[Commitments and fees](fiftysix/reuse_plan.md) · [Decision solver](fiftysix/menugame.py) · [All budgets, endpoint prices and choices](../artifacts/campaign56/menugame.json) · [Independent short trees](../test_composition56_menus.py)

**With 600 ms credit, keeping both activation times available cuts the guaranteed loss to 11,462 ms.** The better of the two separate activation rules costs 12,687 ms. Among the three limited balances the middle one also gives the largest premium for unknown stopping, 3,308 ms. Buying access to both routes early costs 80, above the 70 needed for one late route. Buying one early for 40 can still win when the remaining budget makes a conditional purchase impossible.

## What the public flag permits

The nine jobs and their distinct three-way postings were set before the [paired workers](fiftysix/menuclock.py). Both compiled routes share a per-job surplus $v\in[45n-1,55n-1]$ in ms over the direct service before fees. The two uncertain prices are read jointly. At a known posting $j=(r,b)$ charge regret relative to the best of $(0,v-r,v-b)$. Each action's regret is convex in $v$, so a maximum occurs at an endpoint. Without a usable quote maximize over all three postings too. In this experiment a revealed posting always permits one action to win throughout the interval. This follows by comparing its lower and upper surpluses with zero, and its two fees with each other.

At each job buy any subset of the two routes at 40 each, and optionally issue a pending read at 35 during the preceding service. Job one has no pending option. At most two of the eight public revision flags can fire. The flag is seen even if no read was bought. Unexpired reads remain valid. Expired reads supply no guarantee about the current menu. A current quote costs 100. After deciding on this query, and after receiving any valid answer, enable at most one extra route at 70. Deferral remains free. Pay for every issued quote, successful or otherwise. Only these information and activation fees draw down credit.

## Exact adversarial calculation

Let $K_i$ be the best worst loss with the first $i$ jobs announced as the complete workload. Compute each separately. For any specified stopping benchmarks $T_i$ the continuation value is the minimum possible worst premium at any later stop. Use the state $(i,b,k)$ after $i$ jobs, with $b$ units of credit and $k$ flags left. Past charges add to this value. At nine the value is $-T_9$.

* Minimize over subsets and pending issues, restricting every purchase to remaining credit.
* Take the worse of stopping now and continuing, except before job one. A pending issue has already charged its activation and issue fees at a stop. A purchase without a pending issue takes place only after continuation is confirmed.
* On continuation maximize over allowed flags. With prices still hidden, minimize over buying a current quote or staying blind. With prices known, maximize over postings **outside** the action minimum. With prices hidden take that maximum **inside** it. Every action pays any required revision, the interval regret and the next state's value after deducting fees and adjusting the flag count.

This exhausts the legal moves. Independent future posting and service choices let the adversary attain each maximization following the observed purchase. Past service observations cannot improve this value. For known endpoints remove the stopping alternatives and set terminal value zero. For unknown stopping take $T_i=K_i$. At each minimum fix the first tied action in solver order. Count every maximizing branch by summing counts across ties and multiplying by the number of attaining service endpoints at a terminal action. The count includes flags even on unread jobs, current postings and upper or lower endpoint choices. A lapsed old price is irrelevant and counted once. Counts describe the chosen deterministic policy.

| Credit in ms | Early activation only | Late only | Joint | Joint with immediate queries only | Joint with pending queries only | Joint premium over known horizons | Worst branches at terminal / prefix optimum |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 300 | 22,837 | 27,157 | 22,827 | 22,827 | 22,837 | 2,083 | 416 / 2,432 |
| 600 | 12,717 | 12,687 | 11,462 | 12,687 | 13,780 | 3,308 | 512 / 3,328 |
| 900 | 3,695 | 3,635 | 3,635 | 6,746 | 12,153 | 1,668 | 36,864 / 16 |
| Unlimited | 1,300 | 1,210 | 1,210 | 1,530 | 12,153 | 105 | 5,242,880 / 256 |

Here 3,000 covers even the sum of all possible charges. With unlimited late activation the service part can be made perfect on all jobs, with 630 activation charges on a worst path. The immediate first quote, eight pending reads and two refreshes add 580. Equivalently a blind action on a new posting with unrestricted activation still has worst service loss exceeding the fee for a current purchase. At the unlimited prefix optimum there is still a 105 premium. Replacing pending reads by immediate purchases throughout makes the prefix premium vanish **relative to the immediate-only optimum**, at a higher terminal cost.

Fixed deferral guarantees 40,896 with 37 worst full-length flag sequences. Its 129 worst stopping branches include all prefix flag sequences. The previous [5,201 ms premium](campaign55_quotes.md) is rechecked on its original bands. It would cover all the joint premiums here. This is a comparison of amounts between two different games.

At 600 the posted prices and nominal surplus give 5,818 for the terminal-optimal policy and 3,784 for the prefix-optimal one, versus 20,164 for deferral. In the first policy job eight pays a pending read and a refresh. In the second the seventh job takes a pending read, the eighth declines both readings, and the ninth enables rebuilding early with just 55 credit left. The second policy's eight known-horizon prices before the final job are 170, 340, 510, 1,445, 2,293, 4,317, 5,219 and 6,517. A later credit change can alter the entire purchase schedule.

This transfers to hidden steering writes as an exposure rule. Before issuing a stored measurement lock enough to cover every tracker debit. Buy resumption only if the residual balance covers its public response fee. An inverse edit that restores a good answer after losing the validity guarantee tests the sunk charge. The converse is visible in the price game. An expired answer can leave the best action unchanged and still reduce the affordable options. Charges survive both kinds of reversal.

## The converse with a count before revision

The [sensor installation](campaign56_motionswitch.md) makes the first summary public before purchasing a replacement. Its per-table minimum can be reproduced here when purchasing expiring quotes is forbidden and there is no more service after the present job. Condition on a known quote, fix the early menu, and compare the least regret in that menu with the least regret after buying one additional route. If a new route costs $P$ and there is sufficient credit, the saving is the positive part of the unpriced regret reduction minus $P$. With a common bound on the number of refreshes, the continuation price of using credit also enters that difference. These additional terms prevent using the static switch thresholds as if they were dynamic guarantees.

A numerical reverse check distinguishes the criteria. At sensor fee 24 on based inputs, allowing a new bank after the early order gives total 77,142 against 79,744 for late only. The peak comparison reverses, 97 against 95. At display credit 600 the joint rule can improve the peak guarantee too. At 900 that strict advantage disappears even though the same revision and expiry choices remain available. Thus the ability to buy a late action does not by itself predict a strict advantage in the worst case.
