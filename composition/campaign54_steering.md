# LIV · Charging a partial tree before the stream stops

[Prior full tree](campaign53_online.md#steering-after-a-burst) · [Prospective choices](fiftyfour/prospective.md) · [Physical tapes](../artifacts/campaign54/steertapes.json) · [Stopped bills](../artifacts/campaign54/partial.json)

**A partial forest can keep the excess over scanning below a chosen reserve at every check, including the last.** Every newly acquired block contributes to the current answer. None is built after service. A stronger condition forbidding even a useful acquisition at the last check would forbid every acquisition. An adversary could stop on the very first such check. Starting from a cold scan with no cheaper observation, a guarantee of zero excess for every prefix also rules out paying any positive premium for that first acquisition.

## A service rule with a sharp guarantee

There are $N=48$ live cuts, in fixed address order. Partition them into $L=N/m$ consecutive blocks. Take the two highest scores with earlier positions winning ties. The two winners of a union belong to the union of the local top pairs, so the roots need no global tree. A block has bottom width $m$, each next width rounded up after division by two. Let $B_m$ be the sum of those widths through one, and $C(m,d)$ their sum after taking the minimum with $d$ on every level.

The [reader](fiftyfour/_steer.py) pays in node visits as in LIII. Its inputs while cold are the public write count $w$ and the live records needed for the scan. Addresses are available only on tracked writes. Independent audit data are kept outside the selector.

1. With any installed blocks, debit one for **each** tracked write, even outside the blocks. Stop tracking and discard all if the reserve is exhausted by a write or the count reaches 48. A tree with zero remaining reserve can survive unchanged when there are no writes. With $d$ distinct dirty leaves in a block, abandon it before repair if $1+C(m,d)>m$. Otherwise visit its dirty union of $u\le C(m,d)$ nodes and debit one root visit for the summary.
2. Keep a separate trigger using $q=N-L-w-C(N,w)$, a lower bound on the saving for a full partition at the tested widths. The reserve guarantee below is independent of that estimate. Add $q$ to the previous trigger balance and clip to $[0,c]$.
3. For an immediate acquisition, require $q>0$, sufficient reserve before this check's refunds and a full trigger. Waiting uses the trigger **from the preceding check** and again requires $q>0$. Reset the trigger on acquisition. At most the first missing block is bought. Building during service replaces $m$ scan visits with $B_m$ visits, so the premium is $c=B_m-m$. The speculative control first scans that block and buys it after service at $c=B_m$. Scan all remaining uncovered positions. No implicit return is credited for stored nodes at the end.
4. Refund $m-1-u$ for each block repaired or reused. A second version clips the reserve back to its starting value after each check and forfeits the excess.

For step 2, each level has at most $\min(w,L b_\ell)$ dirty nodes for component width $b_\ell$. At 4, 8 and 16 the combined widths are initial segments of the full tree widths. At 24 they are $48,24,12,6,4,2$. The full tree ends with $3,2,1$ instead of $4,2$, and $\min(w,3)+\min(w,1)\ge\min(w,4)$. Only actual refunds fund purchases.

Let $T$ count tracked writes, $I$ acquisitions, $R$ total refunds, $E$ forfeited credit, $A$ the initial reserve and $z$ its remaining balance. For **every** stopping time $t$ in checks, even with adaptively chosen writes,

$$
\operatorname{bill}(t)-Nt=T+cI-R=A-z-E\le A.
$$

Debits occur only when affordable. Every allowed repair has $u+1\le m$, so refunds cannot be negative. This proves the identity and the bound by induction. It includes a refused repair, all tracking whose result was discarded and the last unused investment. A freshly used block still pays its entire premium even when no later check will use it.

At $m=8$ and $A=48$, two checks without a write install the first block at a premium of seven. Choose a legal reversible adjacent swap after seeing the purchase and perform it 41 times. Tracking consumes exactly 41, the reader drops its state and scans. Excess is exactly **48** and remains there without another source of savings. [Physical replay](fiftyfour/steertapes.py) finds such a swap and checks the physical live scores on every one of the 144 schedules. Repeated touches and distinct dirty addresses have different prices.

## Every prefix on the original six streams

Keep the LIII order and periodic strides across all 144 schedules per stream, including the initial check. All 121 stopping points are tested. Add a seventh stream attempting 43 swaps immediately after an observed acquisition of the waiting rule with $m=8,A=48$ and one elsewhere. Attempts need not be legal. Only actual writes reach the monitor. All policies on that row see the **same** resulting tape. The adversary reacts to the specified reader alone.

Each row below has scan price 836,352. The partial policies use width eight and reserve 48 without forfeiture.

| Stream | LIII full | Speculative | Immediate | Wait | Wait's worst prefix excess over scan on one order | Independent block hindsight |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 145,152 | 211,536 | 204,624 | 224,064 | 7 | 190,080 |
| 5 | 442,080 | 687,672 | 477,216 | 511,344 | 33 | 444,456 |
| 43 | 836,352 | 843,264 | 842,256 | 836,352 | 0 | 769,824 |
| Equal bursts | 613,080 | 843,264 | 842,832 | 843,264 | 48 | 490,896 |
| First unequal | 746,616 | 843,264 | 842,556 | 843,072 | 48 | 517,272 |
| Second unequal | 934,510 | 843,264 | 843,012 | 843,122 | 48 | 668,686 |
| Reactive | 162,072 | 843,264 | 842,904 | 842,904 | 48 | 202,248 |

The original terminal waste prediction holds against the speculative control wherever it buys. Its last check can strand 15 visits on an unused block. Both ways of building during service reduce that particular waste to zero. Waiting can still cost more than immediate service. In the second unequal case the waiting policy paid 6,420 tracked writes, 826,528 scan visits, 2,758 repair visits, 786 root reads and $442\cdot15$ construction visits. Of its tracked writes, 5,594 fed no eventual repair. The loss against scanning falls from 98,158 to 6,770. On the first unequal row it rises from a saving of 89,736 to a loss of 6,720.

The [full comparison](fiftyfour/partial.py) varies $m=4,8,16,24$, reserve $0,8,16,48,96$, both refund conventions and all three timings. It reconstructs the earlier full-tree dynamic program at every step. A separate lower comparison allows independent activation and free discard per block with perfect knowledge, tracking charged only inside a retained block. From previous cold and warm bills $a,b$ put $v=\min(a,b)$. The next pair is
$$
(v+m,\ \min(v+B_m,b+w_{\rm block}+u+1)).
$$
Start cold. A new warm block serves its acquisition check. Allowing all blocks to change simultaneously and dropping the reserve gives a relaxation. The full-tree comparison has a different operation set.

Identical complete tapes are shared only after recording the physical order, changed addresses and live scores. The seven rows give 2, 4, 4, 4, 12, 28 and 4 distinct tapes. The order map restores every multiplicity. For the default rule the archive contains every distinct prefix and both reference bills. For other policies it gives totals, largest prefix loss with its tape and check, and peaks. At width eight at most 90 nodes are retained, with 25 distinct pending marks at the observed maximum for the default rule. Each merge uses at most two winners from each child. Local scratch also needs at most $B_m-m$ parent addresses and a list of at most $2L$ block winners. These are counts of logical records. The visit tariff excludes allocator and sort time. All removed blocks have already been paid for. The reported terminal stock has no resale value.

## More reserve can hurt at the third check

[Literal schedules](fiftyfour/reserve.py) · [Bills and reserve balances](../artifacts/campaign54/reserve.json)

Start with two write-free checks, width eight, no forfeiture and reserves 8 and 16. The same acquisition leaves 1 and 9. Two subsequent writes at cuts 1 and 6 give the smaller policy one charge and a forced discard. The larger one pays two and visits seven dirty nodes plus the root. Both total prefixes now cost **8 and 9 above scan**. Replace the two addresses by 12,12. The larger policy can keep the first block intact, so the excesses become **8 and 2**. The first possible difference is this third check. The first can only raise a trigger, and the second can only make the same first purchase. Both pairs of swaps are physically legal on every schedule.

Even forfeiting a refund can help. Start both at eight and permit only one to exceed it. After three unchanged checks both are back at eight. A pair of writes at cut 12 leaves six before the refund, preventing another purchase, then the unchanged block refunds seven. Balances are now 8 and 13, with identical bills. Make nine writes touching three distinct first-block addresses and forcing rejection. The larger balance loses one visit. Move all nine to cut 12 and it saves six. This fifth check is earliest. Through three checks at most one block can have been built and reused once, with refund at most its premium. The first possible forfeiture is at the end of check four.

## Can an exhausted reader return?

[Disjoint tests](fiftyfour/recharge.py) · [Per-policy records](../artifacts/campaign54/recharge.json)

If the preceding answer is public and the next check has no writes, one summary read replaces 48 visits. The resulting refund of 47 suffices to restart. With private storage charge one per overwrite, including the first. The same identity holds with copies on the debit side and recovered visits on the refund side. Once both credit and the stored answer have disappeared with no block left, the private reader is trapped at scanning. If the **last** credit paid for retaining the answer, it can still return on a zero-write check.

We took seeds 54,061 and 54,062 on the six periodic streams and the original reactive schedule. A second reactive schedule triggers on the public-answer policy with a seven-write limit. Replay all alternatives on each resulting tape. For each policy the 16 populations contain 278,784 checks, with the same multiplicities and no independence assumption. Count a resumption only for an actual new block after a refund from an empty reserve and an empty forest.

| Previous answer | Tracking limit | Visits | Times refunded from empty | Subsequent installations counted as resumptions |
| --- | ---: | ---: | ---: | ---: |
| Absent | 7 | 9,700,932 | 0 | 0 |
| Private | 7 | 9,806,208 | 0 | 0 |
| Public | 7 | 9,582,924 | 447 | 436 |
| Private | 48 | 11,003,760 | 144 | 144 |
| Public | 48 | 10,139,211 | 1,513 | 1,502 |
| Public, no blocks | — | 12,713,762 | 0 | 0 |

The private exception at limit 48 is real. It occurs on the second seed in the stream selected by the public adversary. The price of writing one pair can both exhaust the budget and preserve the only route back. The next comparison should optimize the choice of which pair to retain when one uncertain edit may already have occurred before a restart.
