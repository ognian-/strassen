# LVI · One paid cache choice across recipients

[Forecast, split and prices](fiftysix/continuationfees.md) · [Earlier experiment](campaign55_cachegroups.md) · [Group receipts](../artifacts/campaign56/groupfee.json) · [Engine](fiftysix/groupfee.py) · [Checks](../test_composition56_groupfee.py)

## What is purchased

Use the twelve LIV inputs as training and all twelve LV boundary draws as held-out tapes. The latter are historical controls. The price and rule were committed before the extension. Rebuild the [actual filtered search](fiftyfive/cachegroups.py) with the pinned sibling revision in [the LIV setup](fiftyfour/_larch.py). Check every tie including multiplicities, projected and literal residues, visits, prefix result, support signature and tape digest. The final choice is frozen for all recipients on a side, even those it hurts.

The direct policy is free to install. Each other policy pays seven units once. Name a threshold 2 through 33 and use the first group with at least that many right continuations, caching literal or projected requests. Group sizes are stable on a tape. Charge one discovery on every nonsingleton query, even when none qualifies. A cached group's first projected use after initialization or expiry pays setup equal to the group size. Charge one access for literal or two for projected. Each miss pays one per right continuation and one write plus the number of tied output entries. Other groups keep the direct charge per continuation. Expiry compares the gap in surviving queries against a strict threshold of one or four or never expires. Ties in total charge go to direct, then the smaller threshold, then literal.

## Every integer lifetime

With a fixed policy and tape the price is affine in the number $h$ of complete passes, for all integers $h\ge1$. For a group with no cyclic visit gap beyond expiry, the first pass fills all its keys permanently. Otherwise, each later pass starts from the same effective state. Indeed a long wrap gap clears at entry. An internal long gap leaves the same suffix of the tape after the last reset. Therefore pass one is cold and every subsequent increment is identical. This also handles empty groups and projected setup. Installation contributes a fixed intercept.

Use the first two charges to obtain each line, check all lines on four and eight passes, then intersect the integer half-spaces for winning against every rival. Ties to an earlier mode require subtracting one on the right. The resulting intervals certify the minimum even when many lifetimes have the same policy. In the archive each lookup table row is total charge, discovery, setup, reads, writes, hits, direct tests avoided, expiries and peak resident entries. A sample lists lifetime, training and refitted IDs, then training, held, refitted tuples, excess cost and count of individually improved held tapes before the common installation fee. Each side pays one installation in this comparison. The first-mode control reproduces the earlier first-group bills before installation.

## Which choices transfer?

Without expiry the forecast succeeds. At two passes the selected rule waits for a group of size at least five and uses projected requests. Held service costs 132,307 against direct 147,438. It buys 15,520 discoveries and 5,211 setup, yet saves 15,131 units net. Only six of twelve recipients individually improve before the shared seven-bit charge. At four passes the optimum is already the literal first nonsingleton group on both populations. Every recipient then improves.

The following list covers **every** integer lifetime. Write P5 for projected service at threshold five and L2 for literal at two. Direct is uncached. The two columns show independent optima with the tie convention above.

| Expiry | Training | Held out |
| --- | --- | --- |
| None or four | Direct at 1, P5 at 2, P4 at 3, L2 from 4 | Direct at 1, P5 at 2–3, L2 from 4 |
| One | Direct through 5, L2 from 6 | Direct through 10, L2 from 11 |

Expiry four leaves the winning charges unchanged. It does change the affine bill of **54** of the 65 modes on each corpus, starting with threshold seven. The original horizons miss one transfer failure. At three passes P4 transferred from training costs 168,132 against 168,117 for P5. Conversely constraining the search to the two caches of the [unknown-deadline game](campaign56_waitfee.md) would lose 118 on the two-pass held optimum and 21 at three. The competitive constants of that game have its original smaller strategy class.

Expiry one gives the larger transfer loss. At eight passes the trained choice improves eight of twelve recipients but costs 598,125 in aggregate, 8,373 more than direct. Discovery alone charges 62,080, and 8,619 expiries are recorded. The held loss from training for $6\le h\le10$ is exactly $16,551-4,089(h-6)$. Outside those five lifetimes the same choice transfers at no loss under expiry one.

## The exact price of a corpus bit

Here the expiry and lifetime are public. Hide only which of the two populations is coming and choose one policy for the whole traversal, with the same installed prices. Compare against a policy informed of the population. At every lifetime omitted below one policy is optimal on both sides. At the six exceptional lifetime and expiry combinations up to the equivalence of four and no expiry, delete componentwise dominated **cost excesses** over the two independent optima. The whole set of distinct remaining pairs is $(a,0),(0,b)$.

* With no expiry or four at three passes, $(a,b)=(39,15)$. The options are P5 and P4.
* With expiry one at passes six through ten,
$$
a=1856+6588(h-6),\qquad b=16551-4089(h-6).
$$
The options are direct and L2. L3 ties L2 there.

The [tests](../test_composition56_groupfee.py) recover both pairs by checking all 65 modes. The deterministic price of hiding this bit is $\min(a,b)$. If one can randomize in advance, with the population chosen independently of the realized mode, a mixture using the first option with probability $b/(a+b)$ equalizes the two losses at $ab/(a+b)$. No mixture can improve because every choice lies on or above the segment joining those pairs. The worst deterministic loss is 8,444 at seven passes. The worst randomized loss is $125862936/23405$ at **eight**. Thus even the lifetime at which disclosure would justify the largest fixed charge depends on whether the buyer may randomize. This comparison uses absolute excess and the full threshold menu, with no intermediate decisions.
