# LVI · Paying once through a change of sign

[Cap-one machines and physical edit commands](campaign56_editchain.md) · [LV tariff](campaign55_selectorbank.md) · [Program](fiftysix/digitquote.py) · [All intervals](../artifacts/campaign56/digitquote.json) · [Controls](../test_composition56_digitquote.py)

Use the two [physical schedules and signed matching priors](campaign55_momentreads.md). Serve $H$ records of one sign, then $H$ of the other, in both orders. The boundary is disclosed. The matching book for the first sign is already installed. An installed selector must tolerate **two** announced commands, with a physical initial, intermediate and final receipt for every record. The signs price the final messages. Edits are allowed adversarially within each final physical history. The receiver knows the final receipt. The public sensor receives commands but cannot inspect that receipt anew.

## Where the old noise test fails

A single persistent bad old bit propagates to a one-bit difference or to a double difference after copying the alias. For final physical word $x$ the possible observed words on these two schedules are exactly
$$
 \{x\}\cup\{x\oplus2^j:0\le j<9\}
 \cup\{x\oplus384:x_7=x_8\}
 \cup\{x\oplus192:x_6=x_7\}.
$$
The last set is new. It occurs at 116 A receipts and 122 B receipts. Aliasing followed by a removal below the copied pair can shift it down one position. No command duplicates the pair again. For sufficiency under the **physical** constraint start with all single flips and no error on every physical word, apply the same command to the true and observed words and discard a path only when the true image becomes nonphysical. Repeat and check the equality above on every receipt. The observed word itself can be impossible.

For example, on B start at 165, copy bit 7 onto bit 8 to get 421 and delete position 2, appending zero, to get 209. A persistent error in old position 7 produces observation 17. With a low query at message coordinate zero and a high menu $\{1,5\}$, the old one-command rule leaves 17 low even when all observed bits are retained. The final XOR of origins is 48. Only the high menu works. On A the analogous path is $7\to7\to7$ with removal at 3 and appended zero. Observation 199 now needs the high menu $\{2,5\}$.

## Installation comparison

Allow these options.

* Keep the current sender book. At the switch optionally send one announcement bit and a replacement book. For $v$ differing entries the replacement costs the lesser of 40 bits and $5+\lceil\log_2\binom{20}v\rceil+v$. This totals 32 including announcement on A and 31 on B. Prefix symbols cost one or two bits, plus an indexed access.
* Install a projection with the [literal two-step charges](campaign56_editchain.md#literal-installation). The low root can stop or offer a coordinate. The high root offers a coordinate or two alternatives. Two alternatives require one bit to name the coordinate and one bit for the answer. The ordinary sensor uses reliable transfer, one transient bad reading with repeated acquisition, or the persistent model above.
* As a separate control also allow a trusted connector with 512 table bits, nine live bits and one access. An ordinary full projection still pays the same reading and reliability charges as smaller projections.

Price the sensor once. It may be used on either or both batches whenever cheaper. For a fixed low root let $F$ be the physical receipts where it fails. Force the high label on every observation reachable from $F$, then close by all changes off the final projection. Here reliable and corrected transient acquisitions use the identity relation. A high menu must succeed on all receipts from which the resulting high set can be reached. This least high set minimizes price since the high root is never cheaper. Check all 511 nonempty masks, all low roots and every one- and two-coordinate choice for the high root. For equal widths retain a minimizer. An empty mask cannot improve this menu, since no single coordinate suffices and two communication bits already lose to keeping the book.

Complement preserves every origin XOR and the observation relation. Thus both the mandatory high set and the projection closure are complement invariant. The worst high charge applies to complementary final histories together. Complement exchanges signs without changing the deletion pair, proving equality of mean selector prices under both signs. Enumerate uniform deletions, adjacent pairs weighted tenfold, and early weights $(11-i)(11-j)$, as in LV.

## Exact switch points

The table gives the **first minimizing** batch length $H$ for each new layout at uniform deletions, with accesses, comparisons and reads costing $1/32$ bit each. Keep the original book until the first switch. Ties at endpoints are included in both intervals in the archive.

| Schedule | Acquisition | Ordinary connector only | Trusted connector also available |
|---|---|---|---|
| A | Reliable | 55 mask 118, 240 mask 380 | Same through 1,081, trusted at 1,082 |
| B | Reliable | 79 mask 189, 240 mask 508, 5,286 mask 511 | 79 mask 189, 240 mask 508, trusted at 739 |
| A | Transient or persistent | 160 patch | 160 patch, trusted at 544 |
| B | Transient or persistent | 155 patch | 155 patch, trusted at 423 |

The coincidence of the two error tariffs here does not persist at half price. At $1/64$ a transient sensor wins on both, including mask 380 on A and 508 on B. With the ordinary connector alone and a persistent fault the patch still wins in both cases. The abstract cover charges in [edit memory](campaign56_editchain.md) leave a concrete inverse question. Can a transition program for the 88-state controller undercut this installed envelope once the initialization and transitions have to be bought?

Archive entries give deletion law index, reciprocal fee, initial sign (1 positive, 2 negative), whether trusted access is offered, denominator, patch size and the interval list. A row is [first, last, installation, slope numerator, layout]. A blank last means unbounded. The bill is installation plus $H$ times slope numerator divided by the denominator. The layout records hardware, a two-bit usage mask over batches and the patch charge or zero. Identical price lines retain one representative. Intersect all pairwise integer half-lines, without a lifetime cutoff.
