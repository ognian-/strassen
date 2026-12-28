# LVI · When paying for the side leaves no useful question

[Forward plan](fiftysix/reuse_plan.md) · [Physical key banks](../artifacts/campaign56/sidebanks.json) · [Paid installation](../artifacts/campaign56/sidebill.json) · [Native results](../artifacts/campaign56/tripleclock.json) · [Independent transcript replay](../test_composition56_sidebanks.py)

Reversing the paths on the [LV signed predecessor](campaign55_jetgates.md) changes both first useful prefix lengths. Keeping its six numeric addresses untouched makes every one of the 28 rows refuse in both lanes. Moving addresses with their paths restores every reply.

**Each held half still permits correction in four adaptive reads. Restricting the sparse bank to one prespecified path residue requires five.** On this smaller bank every physical address by itself identifies the graph side on truthful data. Knowing the side can still fail to distinguish the two installation decisions within it.

## Actual disagreements on held addresses

On each of 28 graph inputs retain all 18,750 paths and eight labels per path. Use the same 3,750 sparse paths and 15,000 dense paths as before. Independently reverse the path order in each lane, keeping the labels in order. Withhold the graph identity, terminal round count, side and installation decision. A unit tariff charges one per retained pointer and credits one per later pointer hit. A second tariff also charges one per allocated slot. Both tariffs and both physical caps yield the same four positive and 24 negative rows. Test them again in each order.

A question purchases the literal 24-bit key at one address, comprising the path's endpoint and label state. Each read must use a new address. Different labels at the same path are separate addresses. One answer can be replaced arbitrarily. In [the exhaustive survey](fiftysix/sidebanks.py), for each disagreeing pair find its first unequal key. The largest of these positions is the exact noiseless prefix requirement.

| Lane and order | First sufficient prefix | Held addresses | Disclose side | Also decide on side 0 / side 1 | Fixed / adaptive |
|---|---:|---:|---:|---:|---:|
| Sparse forward | 2,713 | 15,000 | 15,000 | 32 / 32 | 6 / 4 |
| Sparse reverse | 2,809 | 15,000 | 14,998 | 64 / 16 | 6 / 4 |
| Dense forward | 10,041 | 60,000 | 60,000 | 96 / 256 | 6 / 4 |
| Dense reverse | 10,073 | 60,000 | 60,000 | 224 / 112 | 6 / 4 |

For the frozen subset take the final half in the indicated order, retaining the zero-based **original lane** path indices congruent to three modulo five. On the 3,000 remaining sparse addresses there are 32 or 64 decisions on side zero but none on side one. All 3,000 disclose side. Both orders now need nine fixed or five adaptive. On the 12,000 dense addresses the 6/4 costs survive. Every chosen address in all eight experiments passes the disclosure check over the entire labelled table. This check assesses truthful replies. The recovery algorithm itself allows a wrong-side answer.

### Lower certificates and actual programs

Every address induces a partition of the graph rows by exact reply. For a fixed bank mark the subset of 96 opposite-decision pairs separated by that position. Each pair needs three marks in total, exactly the condition that the one-error balls be disjoint across decisions. To get a lower bound freely replace any covered subset by a covering superset and allow repeats. No multiplicity greater than three can help. Enumerate multiplicities zero through three over all maximal sets. The minimizing choices have enough distinct physical addresses in the indicated partitions, giving matching upper bounds. The sparse forward residue witness uses three addresses each starting at positions 20504, 16264 and 19664, zero-based.

For adaptive lower bounds allow repeats of any maximal partition under refinement. Any coarse question can be simulated by a refinement by mapping its symbols back, with at most one answer still wrong. With clean candidates $C$ and spent candidates $S$, the successor after the symbol with block $B$ is

$$ (C\cap B,\ (S\cap B)\cup(C\setminus B)). $$

Include $B=\varnothing$ for all symbols absent from the table. Stop if the remaining decisions agree. If two opposite decisions both still have their error available, two more tests cannot suffice. Follow the answer of the first on the next test and the second on the last. With even one unspent candidate opposite another decision, one further test cannot suffice. Recursively trying every allowed partition therefore certifies the lower bound. On the physical upper side an exhaustive search uses only the distinct positions of the fixed bank. The archive gives each program and its full transfer table. The independent tests recompute the candidates from the entire reply history on each reachable branch.

With the selected keys held fixed, withhold one graph from the response table. All eight banks recover the truthful label on 24 rows and refuse on four. Under one adversarial replacement the forward sparse residue test has 2,016 accepted and 336 refused trials. The reverse counts are 1,944 and 324. The remaining six banks each give 1,440 and 240. There are no wrong acceptances. The finite adversary uses each different present symbol plus one new symbol. Position selection is retrospective on graph labels, while the path halves and residue were held in advance. Fully training new banks without one of the 28 graph labels would test a stronger form of transfer.

### Price the check before trusting the side

For $w$ positions store $17w$ address bits and $28(24w+2)$ response bits including decision and side. Each instruction stores two 28-bit sets, a $w$-bit used set and a four-bit next position. The six-address programs have 70 instructions and occupy 8,810 bits. The two nine-address programs occupy 12,743 and 12,329 bits. Framing and computation of the optimal program are separate from this deployment tariff.

[Charge](fiftysix/sidebill.py) one per 24-bit word rounded up at table load and one per key to verify every position across the 28 rows. To discover the positions from scratch also charge the full bank survey on every row. Each online interrogation costs one random access, 28 comparisons and a binary-search allowance equal to the bit length of the number of instructions. The worst six-position program therefore costs 144 online units per graph and 536 for installation and verification. The nine-position programs cost 180 online and 783 or 766 upfront.

Compare one use of all 28 graphs to choosing the same installation decision on every row. The latter declines all. On the sparse lane after slot charges, verified adaptive service saves 21,655 units per sweep on the full half or 20,647 on the residue before setup. A smaller saving wins sooner. Charging the full surveys of 420,000 and 84,000 respectively makes the strict break-even dates 20 versus five sweeps. On the dense lane at 256 KiB with slot charges, reversing the input moves the break-even from 90 to 95 sweeps for the whole half, 18 to 19 on the residue. At 1 MiB the dense dates are 16 and four respectively in both orders. These are counts of the declared operations. CPU measurements follow separately.

## Timing the 105 triples

[The native comparison](fiftysix/tripleclock.py) compiles the original suffix solver with [one additional treatment](fiftysix/_triple.hpp). Load the LV dictionary of 105 triples, three bytes each, with 2,058 seven-bit indices in 1,801 bytes. Validate all 16,464 label distances against the exact signed breadth-first traversal. Materialize five round masks per path, paying to decode all eight labels, and compare the entire mask buffer with the exact one. The packed buffer plus 2,116 bytes fits even at the smaller cap. The count method uses a 2,058-byte length table. The two capped treatments divide the remaining memory after that table and $5n$ bytes by eight to obtain the pointer limit, capped at $8n$. Verify physical pointers after every growth, including the last interrupted stage.

All treatments pay their first 22 empty checks. The exact method pays its signed search, the count method pays its quotient traversal, each capped method pays that traversal and index setup, and the packed method pays its mask construction. The frozen selector inspects 512 keys on the first 64 paths and takes the index if at most 128 are eligible. Each comparison prices one deployment on a lane. Thus the following sums charge common preparations for each treatment wherever they would be required by itself. The actual solver executes all treatments on shared data and verifies each option and winning path count. Each of the two builds ran twice on the pre-interruption host, with both orders and both lane sizes, giving 112 deployments per execution.

| Deployment component totals, seconds | A first | A reuse | B first | B reuse |
|---|---:|---:|---:|---:|
| Direct | 3.732 | 4.148 | 3.243 | 3.452 |
| Exact with signed search | 2.284 | 2.609 | 1.950 | 2.122 |
| Count | 2.407 | 2.598 | 1.946 | 2.083 |
| Index 256 KiB | 2.478 | 2.706 | 2.024 | 2.182 |
| Index 1 MiB | 2.305 | 2.487 | 1.916 | 2.082 |
| Selector 256 KiB | 3.343 | 3.662 | 2.795 | 2.969 |
| Selector 1 MiB | 3.217 | 3.623 | 2.790 | 2.926 |
| Packed exact | 2.318 | 2.660 | 1.956 | 2.127 |

The two predicted comparisons both hold. Packed service beats direct on aggregate in all four executions, individually on 104, 100, 105 and 98 deployments. It beats count in only one aggregate. On the sixteen five-active-round deployments the large index beats packed in each aggregate. This is a crossover in service clocks, distinct from the pointer tariff above.

The 92,968-byte instrumented executables cost 32.448 and 15.716 seconds to assemble and compile, including packing the existing LV byte tables into the binary. Pay that once per build. The complete processes with shared map building, all alternatives and controls took 834.703, 881.925, 833.865 and 903.852 seconds respectively. The table excludes the common binary fee, generation of the original LV catalogue and the audit. On this shared host these are paired component comparisons, with no inference about other machines. From the repository root run `python -B -m composition.fiftysix._receipts tripleclock RECEIPT` on a timing file from the tripleclock panel. It validates the full bills, setup, caps, occupancy and graph outputs separately from the deterministic archive. B uses the first independent central replay, which completed both executions and matched the full archive before the host restart.

These experiments test the converse of [the rooted-triple result](campaign56_batchtriples.md). A common bank on the full halves can pay for side verification and still supply a short adaptive answer. Yet restricting the bank to a different address set can erase the time advantage of counting questions alone. Conversely the shorter read sequence in the full bank bears a higher survey cost. A useful next test would restrict the choices by **distinct paths**, price the resulting survey, and fit positions on 27 labels before observing the last.
