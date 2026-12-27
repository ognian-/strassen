# Buying a predecessor index for the right questions

[Incoming cuts](campaign54_cuts.md) · [Least accepted level](campaign54_levels.md) · [Protocol](fiftyfive/incoming_protocol.md) · [Tree and verification](fiftyfive/inbank.py) · [Evidence](../artifacts/campaign55/inbank.json)

## A checkpoint can disappear and return at the next byte

Take all 57,344 incoming questions. Start at 1 through 4,096. After $n=1,\ldots,14$ shortcuts return the minimum positive predecessor arriving at that **same terminal integer** $y$ with the same ordinary deadline $n+s$. The fixed offset residue $r$ satisfies
$$2^ny=3^s x+B,\qquad B\equiv r\bmod 3^s.$$
There are 6,103 distinct keys $(n,s,r)$. Strip the last bit, retaining legal zero and one predecessors of the key under [the LIV rules](fiftyfour/_pages.py). End at $s=0$ with one leaf for the forced zeros. Count every entered node including an empty subtree. For each accepting name the offset is reconstructed from the shorter offset $B'$ by $B=B'$ for a zero and $B=3B'+2^{n-1}$ for a one. The largest $B$ gives the minimum. The replay verifies it by first occurrence in ascending start order for each actual $(y,n,n+s)$.

One indexed record is allowed per key. A **route** stores an initial segment of the winning choices at forks with two generated children. A forced step costs a visit but no bit. After consuming the disclosed choices search the entire remaining subtree. At each fork the alternative was eliminated by a prior whole-tree comparison. A **literal** stores the largest offset at width $\operatorname{bitlen}(3^n)$, giving one visit on lookup. Construction of either costs a full tree of $v$ visits once per key. If $q$ ordered queries cost $u$ visits each after construction, the saving is
$$q(v-u)-v.$$
Trees for distinct roots receive no credit for common subproblems. The verifier memoizes totals while charging multiplicity. These prices are for a trusted install. Independently verifying optimality on each lookup would remove the benefit.

Charge four bits each for $n,s$, 23 for $r$ and four for route length or zero for a literal. Round header and payload jointly to whole bytes **per record**, add one terminating byte with $n=0$, and keep the LIV 512 active bits. A key can be located by a linear scan of the public record format. The main tariff compares node visits and installation to the prior page tariff, excluding transfer time, scans, design and common forward and witness walks. The archive reports selected sizes and payload-plus-header bits of actual hits separately. A sequential lookup without a directory may additionally read up to the total stored length **per query**, including misses.

Process one root at a time. At each byte allowance the optimum either omits the root or selects one positive-gain record and adds its gain to the optimum before that root at the reduced allowance. This proves optimality over the stated menus. For reconstruction take omission first, literal next, then shorter routes at ties. A second recursion up to 40 record bytes adds counts on ties, intersects mandatory keys and unions possible keys. Thus a key mandatory at the smaller allowance but absent even from the next union has **no** nested optimal extension. The following examples count only record bytes, before the one-byte terminator and active reserve.

| Menu | Bytes | Saving before and after | Mandatory key removed |
|---|---:|---:|---|
| Literal | 5 to 6 | 4,091 to 4,595 | $(3,1,1)$ |
| Both | 36 to 37 | 36,891 to 36,931 | $(14,5,179)$ |
| Both | 37 to 38 | 36,931 to 37,121 | $(14,5,158)$ |
| Both | 38 to 39 | 37,121 to 37,161 | $(14,5,179)$ |

All these optimal banks are unique. In particular the first dropped mixed key **returns** at 38. Counts here concern positive-gain records with nonpositive records excluded, as specified by the menu.

## Actual deadlines versus a filtered workload

For a separate stress test hold every bank fixed. Use starts 4,097 through 8,192 at the same deadlines, retaining just terminal integers above 4,096. This gives 20,321 questions on 2,756 keys. The minimum checks include smaller starts outside the filter. No retained question had a predecessor below 4,097. This particular cutoff is a diagnostic chosen for this extension. The protocol fixed the price comparison and nonnesting test. It did not preregister this cutoff.

For comparison regenerate all six broad-page prices using the LIV winners with and without their 112-bit selection charge. Broad pages index the whole residue space for selected $(n,s)$, with one build unit per enumerated offset word. The table uses **paid** page selection. Each filtered bill includes building the indicated frozen bank anew. If the original installation persists use only the visit column of the evidence. Both populations can be labelled by one forward sweep per start. For the filtered one this costs 57,344 shortcuts, 57,344 threshold tests and one extra ordinary tick per odd departure. This common selection step precedes every method.

| Total bits | Original, mixed roots | Original, pages | Filtered, mixed roots | Filtered, routes alone | Filtered, pages |
|---:|---:|---:|---:|---:|---:|
| 512 | 2,217,629 | 2,217,629 | 417,769 | 417,769 | 417,769 |
| 1,024 | 2,158,849 | 1,213,911 | 420,078 | 420,437 | 292,097 |
| 8,192 | 1,765,644 | 504,254 | 410,908 | 429,757 | 189,479 |
| 65,536 | 874,932 | 214,406 | 412,359 | 476,946 | 99,399 |

At 1,024 bits every mixed record misses on the new population. At 65,536 just 16 requests use a route out of 14,057 hits. The marked root need not recur even when its descendant pages do. This reverses the [tree-chart transfer test](campaign54_trees.md) by preserving a broad table alongside a specialized checkpoint. It also identifies a difference from [chronological interruptions](fiftyfive/incoming_protocol.md). Here visits at a wrong root can be useless on every request after filtering. A checkpoint inside one known forward run still has a legal continuation. In the archive each bank's price fields are build, visits, hits, hits using a route, hit bits and total. Data samples store zero for a literal and a leading-one binary code for route bits.

## Pricing the actual least successful level

A different query uses the [paired residual test](campaign54_levels.md) for a marked isolated-zero word $W$ of length $m$ and weight $s$ starting with 01. The positive paths at levels $2i,2i+1$ succeed or fail together. Use the exact integer recurrence to test $2i$ and use the even representative. For every candidate count residual **advances**, including work before failure. The cheap initial inequality, interval tests, power table and final physical verification are separate. The program reproduces the least and all-paired advance counts on the 13 original examples and compares the new seed with the direct integer walks.

Write $N=\lfloor s/2\rfloor+1$ and $b=\operatorname{bitlen}(N)$. A trusted index for the least success alone takes $b$ bits to name the first successful pair, with room for an empty answer. Building it by ordered search costs the least-search column. A hit can reproduce its residual path in $m$ advances. The original shortcut and ordinary deadlines of this verification example are $11+3j+m$ and $16+5j+m+s$ at actual least level $j$. Rechecking the entire positive comparison would cost both named physical walks. A later accepted level changes the minimum as in [the height calculation](campaign55_deadline.md).

Now ask once for the first successful pair at or above **every** threshold $q=0,\ldots,N-1$. This models restricted searches. Only the unrestricted least success certifies the original minimum. For consecutive successful pair indices $a-1,g$ (use $a=0$ at the start), a checkpoint $(a,g)$ answers all queries $a\le q\le g$. Include terminal sentinel $g=N$ for a final failure range. Pay $2b$ bits per checkpoint and build the full success list once by scanning all pairs. Require successful answers to replay the named hit. Without an applicable record search upward from $q$. Within a gap the savings are the sum of residual advances of the skipped failed candidates, each failed candidate $i$ charged $i-a+1$ times. Intervals are disjoint, so the largest positive savings first give exact nested optima for this menu.

| Seed 1,024 | Least level | Blind least | Whole build | All thresholds blind | Four records, visits after build | All useful records, visits after build |
|---|---:|---:|---:|---:|---:|---:|
| LIII | 554 | 176,510 | 815,808 | 75,644,426 | 2,004,756 | 1,163,484 |
| LV | 760 | 309,401 | 709,119 | 114,394,773 | 1,681,822 | 1,087,560 |

Here $b=10$ in each case. The four records take 80 bits. Ten and nine useful gap records respectively cost 200 and 180 bits. For LV the single record $(0,380)$ alone saves 91,053,690 advances on the threshold workload. These are aggregate search counts on named predecessor candidates. A single least query would never pay for the full scan. In the archived threshold rows the fields are seed, $m,s,j$, blind least cost, $b$, hit replay, full build, $N$, budgets and leading gains. The comparison explains why a disjoint list of checkpoints can permit nested purchases even when a variable-size collection of marked predecessor trees cannot.

Run `python -B -m composition.campaign55 inbank` and `python -B -m unittest test_composition55_inbank`.
