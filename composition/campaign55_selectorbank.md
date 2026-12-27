# LV · A public decision that can be used after the prior changes

[Public sensor and tariffs in LIV](campaign54_sensor.md) · [The two sender books](campaign55_momentreads.md) · [Exact edit memory](campaign55_editsignal.md) · [Checker](fiftyfive/selectorbank.py) · [All integer lifetimes](../artifacts/campaign55/selectorbank.json) · [Controls](../test_composition55_selectorbank.py)

Keep both physical schedules A = 01133454430 and B = 01022313324, their labelled matchings and all 1,100 physical histories on each. There are 216 and 240 possible receipts respectively. A central prefix book is installed. A deployment may keep it, replace it for a shifted law, compute a public selector or install a full trusted lookup. The shift can be to either sign, with $2\pm z$ weights over forty. Repeating the test with no shift controls the baseline. The sender knows the current source message. Only sensor reads can fail. The successful protocol must deliver the source **under all three priors**. The forecast affects price only.

The public sensor has a nine-slot buffer before the final receipt. It cannot reread this buffer after a named edit. Position zero comes first in transmission. Allow no edit, a named assignment at any slot, setting the last slot to the preceding one, or deleting any slot and appending a given bit at the end. Any old buffer is permitted. A final receipt must be physical. Take the worst fault and old buffer per final physical history, then average the resulting charges over that law. This prices a one-step correction window without assuming that deletions themselves form a stationary process under these edits. The edit name and new bit are available to the instrument. The receiver knows the final receipt exactly.

## The alias doubles an error

A public bit selects between two address books for the receiver. Its cheaper root can stop or offer one coordinate query. The expensive root offers one or two coordinate queries. Prices are zero, one or two communication bits respectively, with one bit to choose between two queries followed by the reliable answer. A double origin accepts a root if its coordinate set intersects the message XOR. A unique origin accepts any of them. As in LIV the cap is two and unnecessary queries are allowed.

Let $F$ be the physical receipts where the cheap root fails. For reliable acquisition use $D(S)=S$. With a single persistent incorrect old bit, take

$$D(S)=S\cup\bigcup_{i=0}^8(S\oplus2^i)
 \cup\big((S\cap\{x_7=x_8\})\oplus384\big).$$

A splice or assignment propagates at most one old error. An alias can copy a wrong seventh bit onto the eighth. Conversely no change realizes every single fault and the alias realizes each indicated double. This relation is symmetric, including the double. For a final projection $K$ close $D(F)$ under every change outside $K$, obtaining $L$. These and only these observations **must** receive the high label. Check the high root on $D(L)$ intersected with physical receipts. This is necessary, and sufficient by labelling just $L$ high. Enlarging $L$ cannot improve the tariff. For each low root and all 512 masks the checker tests high roots in increasing price order.

The difference from treating every fault as a single **final** error is real. For A with mask 506 and coordinate masks 4 and 36, receipt 3 can become 387. The old rule accepts every single error yet selects an illegal root on 387. B has the same failure at mask 487 with roots 32 and 34. On each schedule this invalidates ten of 87 recorded old winners grouped by deletion law, projection size and one-step input width. These counts retain ties only via the first lexicographic winner. The checker replays every selected sensor on all old buffers, legal edits and allowed corruptions, including 82,120 and 91,120 persistent tests per rule.

Every set $F$ is invariant under complementing all receipt bits because this complements the origins and preserves their XOR. $D$ and projection closure preserve that symmetry. Complement exchanges the two signed laws with the same deletion weights. Consequently **every such public installation has exactly the same expected bill at both signs and at the midpoint**. This applies to every $|t|<1$ for priors $(1+t z)/20$. The code verifies the paired masses on uniform, adjacent-upweighted and early deletion. The prior can change the relative merit of the sender without changing this sensor.

## Paying for the update

Retaining the final $k$-position projection $K$ literally requires the old slots

$$J=K\cup\{i+1:i\in K,\ i<8\}\cup\{7:8\in K\}.$$

Identity, removal at the low end and aliasing individually force these inputs to reproduce the **projection** on arbitrary buffers. No others are needed. Write $r=|J|$. A reliable or persistent sensor reserves $r$ reads. For a single transient bad answer reserve $2r+1$ reads and $r+1$ comparison or resolution operations. Read each twice until the first discrepancy, use a third read there and finish the rest once. The trusted direct table instead has a paid full-width live input and one trusted access. We show results both with and without this separate connector.

For a concrete failure of retaining just the answer, consider A with $K=118$ and queries at coordinates 2 and 5. Old physical receipts 140 and 240 have the same selector bit. Remove the first slot and append zero. Receipts 70 and 120 force opposite coordinates. On B at $K=508$ the alias takes 114 and 134 to 114 and 390, again forcing opposite coordinates after the old bits agree. A's mask 118 has 29 distinct future response vectors for the prescribed truth table with no change and setters, 29 after adding the alias and 98 after adding splices. The [legal-choice comparison](campaign55_editsignal.md) instead permits any valid coordinate per edit and needs just nine states in the full model. Distinct responses over a fixed finite set of announced one-step edits are necessary and sufficient for reproducing a fixed truth table. Those state counts include outputs assigned off the physical graph.

## First profitable installation

Use one bit per installed or reserved live bit, actual communication per message and one unit per access, read or comparison priced at $1/32$ bit, with $1/64$ as a control. Hardwired affine routing, the small protocol menu, deletion schedule and ordinary receiver decoder are public. The following installations have separate input assumptions and the prices compare these exact layouts.

* Keep the already loaded book with one source-indexed access. For a shift install a literal 40-bit replacement or patch the old twenty trits. A patch with $v$ changes sends five bits for $v$, $\lceil\log_2\binom{20}v\rceil$ bits for the changed subset, and $v$ bits for choosing between the two remaining symbols. Decode at installation. Both alternatives pay one **additional** announcement bit for the shift sign, once per batch. The occasion of a shift is disclosed. The neutral book remains available for rollback. Reading source displays instead of an available source index is priced in the [individual-record comparison](campaign55_momentreads.md).
* A sensor pays $r$ live bits, $2^{k-1}$ bits for the complement-folded table and nine mask bits unless $k=9$. It pays one access plus acquisition work. A constant projection with no informative signal cannot improve on keeping the book in these cases. The trusted direct connector pays 512 stored bits, nine live bits and one access. A full projected sensor using the ordinary connector is available separately.

The table reports the **first strict victory over keeping the old book**, uniform deletions at $1/32$. The last column gives the actual lower envelope, with entries marking when each replacement is first strictly better than keeping the preceding minimizer. Integral ties are included on both intervals in the archive.

| Shift | Error | Literal new book | Patched | Sensor | Direct | Best replacement sequence |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| A either | Reliable | 821 | 661 | 114 | 1,043 | sensor 118 at 114, direct at 2,236 |
| A either | Transient or persistent | 821 | 661 | never | 1,043 | patch at 661, direct at 1,085 |
| B positive | Reliable | 1,641 | 801 | 206 | 862 | sensor 189 at 206, sensor 508 at 481, direct at 1,477 |
| B negative | Reliable | 235 | 178 | 127 | 691 | sensor 189 at 127, sensor 508 at 481, direct at 1,477 |
| B positive | Transient or persistent | 1,641 | 801 | never | 862 | patch at 801, direct at 864 |
| B negative | Transient or persistent | 235 | 178 | never | 691 | patch at 178, direct at 845 |

For A, keep costs $49/32$ per message and the reliable sensor costs $32/H+5/4$ at lifetime $H$. Its five selected bits require **seven** paid old slots. The shifted patch costs $33/H+237/160$. The trusted table costs $521/H+33/32$. For B the negative shift has the larger patch, yet pays for it earlier. The old neutral book has slope $-3/20$ in $t$, and the shifted mean is $(32-4|t|)/20$. Hence the advantage of switching is $t/20$ on the positive side and $7|t|/20$ on the negative side. A's advantage is $(4|t|-1)/20$, recovering the switch at $1/4$ before setup charges.

At $1/64$ a transient sensor now wins on A at 228, before direct wins at 1,361. A persistent sensor still loses. With the trusted connector removed at $1/32$ the B positive reliable case changes again. After 508 a full folded sensor, mask 511, first wins at 10,572. The masked selector shares the ordinary raw acquisition channel throughout. The data therefore distinguish a tariff effect from giving a direct table a more reliable input.

Each archive regime gives the number of distinct worst-case high sets, envelope rows and replay witnesses. Rows list deletion law index, reciprocal fee, prior index (neutral, positive, negative), exclusion of trusted connector, common denominator, first strict beats and [first, last, setup, recurring numerator, layout]. A blank last endpoint means unbounded. Intersect the integral half-lines of all pairwise price comparisons for each candidate. There is no lifetime search cutoff. Replay entries contain mask, two coordinate sets, visits, state and support counts, and old-state merger failures. For each edit type the second witness demands opposite **mandatory** choices. A next test is to fit a smaller controller directly to the compatible legal choices, charging its transition table, then require a second unannounced edit on the same live state.
