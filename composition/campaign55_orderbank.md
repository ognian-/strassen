# Campaign LV · An instruction to run again

[Forecast](fiftyfive/interlock.md) · [LIV orders and cut proofs](campaign54_memory.md) · [Boundary version](campaign55_reeval.md) · [Planner](fiftyfive/orderbank.py) · [Installed plans and selectors](../artifacts/campaign55/orderbank.json) · [Independent replay](../test_composition55_orderbank.py)

The order minimizing the worst edited large input need not minimize the worst edited small input. Even the **best individual robust price** may be unattainable by one schedule for that fixture when two schedules can compete after seeing the edit. The distinction survives allowing one extra arithmetic instruction.

## Population and prices

For the fixed fifteen- and sixteen-coordinate quadratic programs use the two original supplied near-settings, and the original or one legal signed unit edit of any of the 25 nonparameter inputs. This gives 44 cases on the large fixture and 42 on the small. Read and verify all fourteen signed observations. The auxiliary values follow the same program in every case. Pay one sign and at least one magnitude bit per live integer. A new result is charged before dead operands retire. Leaves load once. Keep all signed outputs to the end and, separately, require all installed auxiliaries too.

For each graph take the printed order, all the [individual](fiftyfour/_livecuts.json) and all the [joint](fiftyfour/_jointcuts.json) LIV attaining orders for either retention policy, removing identical orders. Each graph has twelve choices. Optionally install one repeat of one arithmetic gate anywhere after one previous use, with all earlier instructions in their original relative order. The first evaluation serves all users before the repeat, and the second serves later users or retention. Input-dependent choice from a pair costs one **external** selection bit per call. The sender knows the edited setting and has the public price table. A public rule informed of just the large/small fixture is a separate control. Costs tabulate live arithmetic bits. They exclude selector computation, program storage, the price table and transport of input data. The archive gives full permutations, repeated gate and insertion index, and the exact list of cases sent to the second order.

| Coordinates | Keep auxiliaries | Plans including repeats | One ordinary order | One order with a possible repeat |
| ---: | :---: | ---: | --- | --- |
| 15 | no | 6,017 | (3706,104), (3726,96), (4072,90) | (3698,96), (4072,90) |
| 16 | no | 5,062 | (3706,104), (3726,96), (4818,92), (5001,90) | (3506,119), (3698,96), (4818,90) |
| 15 | yes | 17,168 | (5545,167), (5945,165) | (4810,165), (5210,163), (5545,157), (5935,155) |
| 16 | yes | 16,443 | (5416,171), (5772,169), (6147,167) | (4681,169), (5037,167), (5416,161), (5762,159), (6137,157) |

Each pair records maximum bits over large and small edits respectively. The ordinary original optima without retention were 2,595 and 78 on each graph. The original individually optimal permutations are included. Their unedited guarantees do not survive the new requests.

| Coordinates | Keep | Fixture-only pair, allowing repeat | Full selector, ordinary orders | Full selector, possible repeat |
| ---: | :---: | --- | --- | --- |
| 15 | no | (3698,90) | (3706,90) | **(3697,90)** |
| 16 | no | (3506,90) | (3706,90) | (3506,90) |
| 15 | yes | (4810,155) | (5545,159) | (4810,155), (5545,152) |
| 16 | yes | (4681,157) | (5416,167), (5582,163) | (4681,157), (5762,156) |

For a fixture-only decision the independent coordinate minima in the first table can always be paired. With full disclosure the sender first takes the cheaper schedule at each edited input, then faces a maximum over the fixture. The extra one-bit peak improvement at fifteen without retention is just matched by the cost if a selector bit must occupy arithmetic memory throughout. At sixteen without retention one repeat and selection save 200 bits on the large input while preserving 90 on the small. Gate 87 from the [tree experiment](campaign55_reeval.md) returns as the second program's repeat in this last case, with gate 26 in the first. The shared label is a real program instruction. The measured savings differ because a chronological repeat requires keeping both operands alive.

## Why these are exact within the installation family

For each gate list its consumer dates including a final pseudo-use for any retained value. A repeat is determined by the cut between successive uses and a new instruction there. Consecutive identical operand ports have one live value. If no earlier user consumes the original or no later use consumes the repeat, dropping a dead evaluation and, if necessary, retaining the already prescribed value requires care for a fixed order. Here both evaluations are explicitly required to serve users. A vacuous repeat is outside the installation family.

For a repeat before position $j$ and preceding last use $i$, remove the result from old frontiers $i+1,\ldots,j-1$. Extend each operand through the repeat when needed, including its creation date in computing the original end of its life. The new frontier itself is the original pre-instruction live set plus missing operands. The result is already included because a user remains. At $j$ equal to the old length use the pinned set as this frontier. The optimizer enumerates all these choices, drops any profile weakly exceeded in quality on every edited input, and checks all unordered pairs of survivors including equal offers. Dominance survives taking a pointwise minimum with any partner. For every reported plan the verifier builds a separate instruction vertex, rewires later consumers and pins and reruns the original live-set algorithm. Tests reconstruct liveness from every future use.

**Bounds outside the family.** Forget any one repeated evaluation by keeping its first value alive for free forever and deleting the repeated instruction. Every physical plan gives such an ordinary order with weakly smaller charge. A repeat with fewer than two users is unnecessary for unrestricted orders, since a dead first evaluation can be omitted. For each possible free gate, rerun the original impossible cut list with the corresponding weight zero. These cut disjunctions concern ordering alone, so the minimum among the new cut values bounds every order. The checker uses the edited case with strongest ordinary bound in each fixture and takes the weakest resulting bound over gates. Also charge the actual final pinned values of each case. Thus even a case-dependent selector with one repeat has lower bounds (2797,78), (2797,79) without retention and (4664,140), (4306,144) with retention, in order of increasing coordinate count. The preceding tables supply upper bounds. The installed-family minima leave gaps for arbitrary permutations. A useful next test would force an identical first prefix before the selector is available, a stricter timing rule than either endpoint here.

In the archive, results list one and two ordinary offers then one and two offers allowing a repeat. Each record gives the number of nondominated full vectors and a frontier. Plan triples encode order index, gate ($-1$ for none) and zero-based insertion position. The last two numbers of a frontier row are the prices on the unedited inputs.
