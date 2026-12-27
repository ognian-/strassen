# LIV · Paying for the centre hint

## Before pricing

This is the [digit and circuit transfer](campaign54_compression.md#which-connections-are-already-testable-in-both-directions) on the [32 public spiral labels](campaign54_shells.md#one-centre-bit-three-different-optima). Keep all 20,356 normalized hints and the simultaneous exact alphabets $8,16,11,11,10$. The centre and radius are reliable at the decoder. Only the sensor's read port on the five centre digits can fail. The forward sender knows the destination, radius and reported hint. Use all 992 ordered nonrepeat calls, equally weighted. The independent restart sends the destination's five-bit index directly. Include the hidden-centre colouring with no hint as a control.

Use the [digit tariff](campaign54_sensor.md#when-does-computing-beat-looking-up). One static bit costs one and a reserved raw sensor read, nonlinear product or one table access costs $1/32$, repeated at $0,1/64,1/16,1/8$. Compare full and support-indexed direct tables, product circuits with free affine wiring, and hardwired decision trees. Include a folded table when complementing every inspected bit preserves the result. Take a five-bit support mask unless every site is used. Compute depth and stored-node frontiers with reliable or one transient wrong read per call. For a persistent bad digit test both returning an exact hint and permitting either book provided the destination remains decodable. Compare a shared public bit with paid transmission and with a separately protected bit. I predict that the pilot's uniquely shallow reliable rule remains uniquely shallow after rereading and that a persistent fault defeats even the relaxed book condition.

For the maintenance comparison, use reliable sensors first. Pay the encoder and decoder tables at their physical padded widths and charge one write per row on installation. Reserve one lookup at each end. Compare cold installation with preinstalled transport books. A separate fault trial erases the common hint after computation on one call, reported to both parties. Use an independent five-bit restart on that call. Charge the lost acquisition. Compare lifetimes with and without that loss. Test reuse over a full sweep in centre-major order and destination-major order, with exactly one cached bit, public run boundaries, and paid writes and reads. I expect at least one reversal after charging the first installation and a further delay at the first erasure. No fit to files or assumption of an online cache for unannounced repeats.

## A single reader wins six separate minima

A nonconstant exact hint cannot survive a permanently wrong input digit chosen by the adversary. **A single transient wrong answer instead costs seven reads in the worst case.** This is a minimum on the same board, over all 20,356 feasible hints and all adaptive bit-reading trees. The unique optimum up to output complement is the same rule as in the reliable pilot. In low-to-high bits of the zero-based centre its output is $1-c_3$ when $c_4=1,c_2=0$, and $c_0$ otherwise.

| Channel | Number of functions by minimum depth | Least internal nodes | Minimum truthful reads over 32 centres |
| --- | --- | ---: | ---: |
| Reliable | 3 on 1, 4 on 901, 5 on 19,454 | 5 | 80 |
| One transient error | 7 on 1, 8 on 10, 9 on 4,777, 10 on 3,430, 11 on 12,138 | 35 | 152 |

Each of the three columns has the same unique minimizing function in each row. The [witness trees](../artifacts/campaign54/centerprice.json) attain all three together. The protected winner uses four reads on 16 centres, five on eight and six on eight without a fault. A worst single fault at each centre adds exactly one read there. Thus for that tree on a truthful sweep with one instance of each centre, the first transient fault raises actual reads from 152 to at most 153. Provisioning seven reads on every call is a different price.

The [enumeration](fiftyfour/centerprice.py) reruns the [geometric colouring search](liv_pilot/shells.cpp) with simultaneous alphabet limits, fixing the output on centre 0 to zero. Index $f$ by the integer with bit $x$ equal to its output on centre $x$. To reproduce a depth lower bound use the [shared transcript graph](fiftyfour/centerprice.cpp) on these 32 inputs. As in the digit experiment, $A$ consists of inputs still entitled to the error and $B$ of those that spent it. For reported digit class $M$ the child is
$$
 (A\cap M,\ (B\cap M)\cup(A\setminus M)).
$$
Initially all inputs belong to $A$ for a transient fault or to $B$ for reliable reading. Stop when $A\cup B$ is monochromatic. Skip a query constant on that union, since a truthful reply changes nothing. Otherwise each branch strictly reduces $2|A|+|B|$. The reliable graph visits 243 states. Together they visit 3,368. Trying every remaining question gives longest possible informative paths of five and eleven respectively. At each depth cap minimize one plus child sizes, and independently the truthful population plus the two child path sums. Truthful population is $|A|$ in the transient problem and $|B|$ with reliable reads. A nonmonochromatic leaf at cap zero is infeasible.

### Even a flexible decoder cannot rescue a persistent error

Suppose a noiseless reading on centre $x$ would give $f(x)$, but the sensor may be fed any $y$ in an allowed set $B(x)$ containing $x$. Permit either output at $x$ provided the destination remains decodable under the reported book. The criterion for this relaxation is exact for any such channel.

Define $l(x)=\min_{y\in B(x)}f(y)$ and $u(x)=\max_{y\in B(x)}f(y)$. **Both $l$ and $u$ must be successful noiseless hints, and that suffices.** Necessity follows by choosing the extremal responses. For sufficiency use the zero book of $l$ and the one book of $u$. These cover every centre that can request the corresponding book. Repeated reads at a persistently wrong digit cannot distinguish a corrupted input from the other truthful input on this full cube.

For $B(x)=\{x,x\oplus 2^j\}$ the [complete test](fiftyfour/centerprice.py) finds success **only when $f$ already ignores $j$**. There is one such function at $j=1$ and one at $j=3$, and none at the other three positions. Consequently no sensor works when the failed digit can be any one of the five. This holds even with compatible book choices and unrestricted sensor computation. Falling back to the unhinted larger alphabet remains legal. The result concerns a wrong digit copied consistently, with its identity unannounced at runtime.

## How many products are really needed?

Charge binary products with free affine operations over the two-element field. Across the 20,356 functions the exact census is

| Products | 0 | 1 | 2 | 3 | 4 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Successful hints with this minimum | 0 | 1 | 34 | 4,724 | 15,597 |

The unique one-product hint is $P_{11}\oplus(P_6 P_{26})$ where $P_i$ denotes parity on the selected input bits. Its reliable tree needs four reads and 15 decisions, the protected tree nine reads and 143 decisions. The two hints depending on just four physical digits require two and three products respectively. Setting unused inputs to zero in a circuit shows the same product minima hold at minimum support.

The [gate checker](fiftyfour/_centergates.cpp) treats a Boolean function as a table on the 32 sites. Remove its affine output by zeroing the value at zero and the five coordinate vectors, leaving a dense 26-bit index. For a product of two affine expressions, terms involving their constants give only linear combinations of already available signals and a constant. These can be substituted in every later use. Hence each input to a product may be taken linear in the raw digits and previous products.

Enumerate through three products, processing operands in order. A dependent raw linear form is a combination of the basis already chosen. For an independent raw form extend that basis by one new coordinate. **In either case** add any subset of the previous products to the operand. This enumerates representatives because the resulting independent forms extend to a basis of the five input coordinates. Try all products' output combinations modulo the free raw affine term. Close each tier under flipping digit zero, adding digit one to zero, swapping zero and one and rotating the five digits. Conjugation gives all coordinate swaps and elementary additions, sufficient by elimination. Input translations also preserve the cost. The closure operates on affine-output classes since composition preserves affinity.

Through costs 0, 1, 2 and 3 the numbers of reachable classes are 1, 156, 28,304 and 12,180,800. For the upper bound at four the checker supplies 26 explicit four-product programs and takes the same closure, attaining all $2^{26}$ possible classes. Each pair of masks in a program selects operands among the five inputs followed by already computed products, and the ninth mask specifies the output. The programs are sufficient witnesses, with no minimality claimed for the size of that witness list. [Separate tests](../test_composition54_centerprice.py) exhaust costs through two by enumerating the actual forms without changing the input basis.

## First pay for the sensor

The original digit tariff treats the two transport books as already present. Pay static bits plus $H$ times the reserved cost on one call over lifetime $H$. For a direct table or product circuit first acquire its whole $k$-digit projection. One transient error requires $2k+1$ reads in the worst case. On a truthful transcript every digit needs two reads to rule out one lie on another input. A contradiction at the last second read needs another question. Read twice until disagreement, then a third time there and once thereafter. The sensor fault concerns raw acquisition. Computation, stored entries, paths and comparisons are trusted.

A circuit with $k$ inputs and $g$ products takes $2kg+g(g-1)+(k+g+1)$ coefficient bits plus a five-bit support mask if $k<5$. For a binary tree with $m$ internal nodes pay $2m+1$ flags, three bits per question and one per leaf, or $6m+2$ total. Trees are hardwired with this description charged. Table access costs one operation. Affine logic, diagnosis, routing and tree traversal apart from raw digit reads are unpriced.

| Implementation | Static bits | Reliable operations | Transient operations |
| --- | ---: | ---: | ---: |
| Full direct table | 32 | 6 | 12 |
| Four-digit table including support | 21 | 5 | 10 |
| One-product circuit | 17 | 6 | 12 |
| Two-product circuit on the fast rule | 30 | 6 | 11 |
| Fast tree | 32 or 212 | 3 | 7 |

These rows suffice for the exact envelope under the stated conventions. Larger supports or more products at fixed support cannot lower cost. The fastest tree also minimizes size, and every five-position direct table costs the same. No successful hint preserves its value when every supported bit is complemented, so the digit experiment's ordinary half table is unavailable.

At $1/32$ per operation the [sensor envelope](fiftyfour/_centertariff.py) is as follows. Ties belong to both intervals.

| Channel | One product | Four-digit table | Tree |
| --- | --- | --- | --- |
| Reliable | 1–128 | 128–176 | 176 onward |
| One transient error | 1–64 | 64–2,037 | 2,038 onward |

An exploratory refinement after inspecting complement behaviour changes the first interval. Exactly two tables **reverse** their value on complement, masks 2461356726 and 3913985384. Set the low digit to zero by complementing all digits when necessary and undo that complement on the output. Under this separately specified convention the first 16 entries plus free XOR suffice. These 16-bit tables replace the one-product circuit through 160 reliable or 80 transient calls, tying the four-digit table at that endpoint. This extra wiring convention is separated in the archive and omitted from the original maintenance comparison.

## What changes on the actual calls?

There are 190, 266, 260, 194 and 82 calls at the five radii respectively. For each installation the [replay](fiftyfour/_centertariff.py) checks encoding and inversion on every allowed call. Use a fixed-width word per radius. The known destination can instead be routed directly in five bits on an independent call, without using state, an encoder book or a decoding operation. Destination availability and final output are common. A repeated label is already public at zero radius and excluded throughout.

| Transport | Widths | Bits sent on 992 calls | Static bits | Installation writes |
| --- | --- | ---: | ---: | ---: |
| Independent five-bit restart | 5,5,5,5,5 | 4,960 | 0 | 0 |
| Radius with hidden centre | 4,5,5,4,4 | 4,494 | 18,624 | 3,744 |
| Exact hint received | 3,4,4,4,4 | 3,778 | 12,736 | 2,624 |

For widths $w_i$ and $b$ possible hints, store $32b$ forward words at each width, addressed by hint and destination. The inverse takes the known centre and a $w_i$-bit word. It has $32\sum_i2^{w_i}$ entries of five bits since the nominal hint is a function of centre. This deployment uses exact hints and a separate announced fallback. A flexible decoder accepting two books at a centre would need a different layout. Unused rows are padded, with $-1$ in the encoder evidence denoting a don't-care entry. Write each row once. Both book layouts charge one lookup at each end. The sensor is installed separately, including one write per direct table entry, even with preinstalled transport. All tables remain live for $H$ calls. The books and support masks are paid offline assets. No previous destination or hidden centre is carried between independent calls.

For each history let the acquisition cost include any transmission attempt. The common bit is either free to both endpoints or sent once at price one. A separately protected one-bit channel needs two uses against one announced erasure or three against one unknown substitution by the distance bound and repetition. These alternatives are separate from a raw read fault. The first loss experiment instead forces one announced unavailable hint after computation on a call selected independently of the inputs. The sender and receiver share the fault flag and skip both transport lookups. The extra charge in expectation at the reference tariff is
$$
 5-\frac{3778}{992}-\frac{2}{32}=\frac{35}{31}.
$$
The lost acquisition remains charged. On a specified radius-one call the extra is instead $2-2/32$.

### Integer lifetimes

At $1/32$ per operation the first optimal **shared** hint occurs as follows. Before that lifetime the independent restart wins on a cold machine and the hidden-centre book wins if both transport choices are preinstalled.

| Sensor | Preinstalled | Preinstalled with one loss | Cold | Cold with one loss |
| --- | ---: | ---: | ---: | ---: |
| Reliable | 32 | 34 | 12,413 | 12,414 |
| Transient protected | 50 | 53 | 14,315 | 14,316 |

For example the cold reliable tree costs $12850+3933H/992$ before loss. The hidden table costs $18741+4556H/992$. A much shorter transmitted word loses the entire first sweep against the independent $5H$. The first erasure moves the eventual crossover by one call. If the hint must be paid once per independent call, no hinted policy wins against the two controls at this tariff. On a cold machine the hidden-centre book first replaces the restart at 46,018 calls. With transient protection even free sharing fails to win at $1/8$ per operation. The archive intersects every pair of affine cost lines over positive integer lifetimes, keeping ties, for all five operation prices.

### Reuse changes the circuit choice

In a second experiment run all 992 calls once. Reserve one additional bit throughout for a shared latch. A public run boundary indicates when to reacquire. On a run of length at least two write the first successful hint once, and read it on each subsequent call. There is no stored centre or paid comparison for discovering repeats. Public boundaries supply the validity signal, and lookup addresses and operations within a call use wires. Thus retained mutable state peaks at one bit. This is a controlled comparison with a scheduled latch, independent of the case where every destination is restarted. The new one-loss test always erases the first acquisition.

Let $R$ be the number of constant-centre runs and $L$ the number of runs of length at least two. The latch incurs $992-R$ reads and $L$ writes. All sensor-dependent charges reduce to static cost, installation writes and **$R$ acquisitions**. A paid hint is billed once per acquisition. With a first loss, if the first run continues reacquire once and reduce hits by one. A run initially of length two then needs no write. If the first run is a singleton the failed acquisition needs no replacement there. The latch costs apart from acquisitions are common to all sensor choices.

Every $32\le R\le992$ occurs on this very same multiset. List $R$ run labels cycling through the centres. Give each run one call and append the remaining calls at that centre to its final run. The [tests](../test_composition54_centerprice.py) verify every such transfer. Among hinted implementations with the latch, an intact reliable sensor chooses one product through $R=144$, the four-digit table for $144\le R\le168$ and the tree from 168. Under transient protection it chooses one product through 72 and the four-digit table from 72. At the shared endpoints both choices attain the minimum. The changed breakpoints include the table's first sixteen writes.

For centre-major order $R=L=32$. The reliable winning hinted bill with the latch is 16,713 cold with a shared bit or 16,745 with transmission. In destination-major order $R=992$ and $L=0$. No hit occurs. Dropping the latch saves its one static bit and the reliable tree wins among hinted deployments at 16,783 or 17,775. With the latch retained in centre-major order, erasing the first hint changes 32 acquisitions to 33 and 960 hits to 959. The one-product bill becomes $534883/32$ shared or $535939/32$ paid. Every first-sweep deployment here still loses to 4,960 independent bits.

## Reproduction and limits

Run `PYTHONPATH=. python -B -m composition.campaign54 centerprice` and `python -B -m unittest test_composition54_centerprice`. Each row of `profiles` gives the normalized hint mask, support mask, product count and two flat lists for reliable and transient reads. Each triple is depth cap, minimum decisions, minimum truthful read sum. A new cap appears only when at least one minimum improves. `sensor` records rate, reversal-table permission and lifetime intervals. `lifetime` records rate, cold flag, hint fee, first loss and intervals. Each interval gives first and last integer lifetime, implementation, intercept and slope. `sweeps` records implementation, destination-major flag, latch, first loss, acquisitions, hits, latch writes, delivered hints, forward bits, recurring operations, static bits, setup writes, common and paid totals.

The geometric list problem supplies a complete family of public decisions for testing the digit fault model. Conversely the two extremal selectors reduce the relaxed geometric fault test to two ordinary geometric feasibility checks. The circuit comparison then shows that even preserving **every call and every radius** can change the best implementation by changing order alone. Next give the endpoints different information about run boundaries and price the decision to retain a bit when the next centre is undisclosed. Check the same test on the digit selectors, where legitimate don't-care receipts complicate the persistent-fault comparison.

The tariff is conditional on the specified layouts. It does not minimize over arbitrary compressed inverse tables, variable-length names, instruction caching, prediction across runs or online discovery of equality. It prices retained state and reserved operations, without measuring transient gate-level storage, training, compilation, physical faults in the books or file compression. The persistent result rules out the simultaneous exact alphabets under the stated port model. Other alphabet budgets remain open.
