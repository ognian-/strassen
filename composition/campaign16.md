# Campaign XVI · Subset costs and exact completions

19 December 2026 · [Campaign XV](campaign15.md) · [Mathematical results](campaign16_math.md) · [Driver](campaign16.py) · [Evidence](../artifacts/campaign16) · [Tests](../test_composition16.py)

**At seven copies, a proper subset of the directions can determine the cost of retaining their records.** For a 25–11 split the largest group alone suggests two wire states. Its 24 dependent directions force three. The new calculation gives the exact answer for every partition through twelve copies, two finite-length regimes at all copy counts and the limiting rate at every allowance slope.

| Line | Outcome |
|---|---|
| A · Compiler | The 511 partial-output price curves survive joint input synthesis. All 41 full programs stay at 66 additions |
| B · Transport | On 576 proper overlap subgraphs, 3,711 frames and 48 collapses close the tested classes |
| C · Matrix rank | Another 55,009 fourteen-slot windows excluded. The thirteen hosts have 223,886 open windows |
| D · Walsh | 56 remains sharp with one early mixed gate and one-step corrections |
| E · Execution | The best nonconstant probe rule from XV loses to fixed intervals on fresh data. Two new yield windows checked |
| [F · Digits](campaign16_math.md#f-adding-any-one-observation-base) | Both witnesses have identical arrival levels for every single added base |
| [G · Directions](campaign16_math.md#g-direction-records) | 14,112 parameter and allowance comparisons. A seven-copy counterexample and exact asymptotic rates |
| [G · RDIC](campaign16_math.md#g-the-missing-rdic-functionals) | Two fixed identities cover all 144 base-53 misses. One new generator suffices with the old library |
| [H · Fox H](campaign16_math.md#h-a-projective-search-for-rational-fox-h-collisions) | 2,042 rational roots excluded by principal minors. Two observation orders suffice on integer profiles through 32 |
| [I · Inclusion–exclusion](campaign16_math.md#i-few-restricted-union-queries) | At one query per panel the shared graph uses 251 tests against 1,456 for the sparse signed sum |

## A. Rebuilding the hybrid inputs together

[Search](sixteen/compiler.py) · [Envelope](../artifacts/campaign16/compiler.json) · [Full programs](../artifacts/campaign16/full.json) · [Hybrid circuits](../artifacts/campaign16/hybrid.json)

Take the [41 hosts and 97 dot bases from XV](campaign15.md#a-a-hybrid-partial-output-compiler). For every nonempty output core keep its live products and the cost of its rebuilt output stage from XIV. A requested entry outside the core uses a length-three dot in any of the 97 bases. Charge two output additions. Products of a dot matching a core product up to sign are free. Different dots cannot share a product because at least one of the two input supports is disjoint.

The two input stages are rebuilt from the union of all their requested forms. Each stage permits the signed subforms of the core and **every ternary form supported in a single input row or column**, including new three-letter forms. Permit overlapping additions and cancellation. The [finite alphabet solver](six/overlap.py) searches parent choices and checks acyclicity. All nine input letters are available. The added unit outputs in the solver keep the transpose check valid without charging any gates.

Per dot and then per collection of dots, keep the most reusable products at each set of extra nonunit input demands. Discard a plan if a subset saves at least as many products. The alphabet for a given core is unchanged by removing such demands. An ordinary dot uses no extra preparations, so a change of basis saving no product can be discarded. For product count $p$ and XV envelope $V(c)$, improvement requires the additions to be strictly below
$$
 \sup_{c\ge0}\big(V(c)-pc\big).
$$
Evaluate the finite breakpoints and the final slope, using exact fractions. A lower bound charges one addition per distinct nonunit input request, plus the fixed output costs. Only the surviving plans require joint synthesis.

| Step | Count |
|---|---:|
| Retained plans | 5,755,400 |
| Survive addition bound | 8,827 |
| Among these, need a new triple | 2,421 |
| Distinct input optimizations | 316 |
| Strict changes to the price curves | 0 |

All 511 curves agree exactly with XV for every nonnegative product price. The [emitter](sixteen/hybrid.py) rebuilds the 59 shared programs on those curves, and also tries all 97 bases on mask 503 with core 375 on host index 1. Each program is tested on all 81 pairs of matrix units. For instance basis 79 adds two pair demands and two triple demands. They take four extra input gates together. This gives $22c+57$, above the $21c+53$ of the best shared plan for that request.

For full output, add all signed pairs and triples among the nine coordinates on **each** stage, including across rows and columns. The third stage uses the transpose construction. The 41 hosts reduce to 76 distinct stage problems. The solver visits 196 branch states beyond the initial circuit construction. All full programs cost 23 products and 66 additions. These are results for the stated hosts, linear alphabets and output rules. Other product decompositions, arbitrary longer intermediates and joint changes to the output stage remain possible.

## B. Deleting overlap edges

[Survey](sixteen/transport.py) · [Graph masks, sections and replay seeds](../artifacts/campaign16/transport.json)

Start with the nine original lifts of Campaign X. Retain connected equal-dimension graphs with a cycle. On up to five vertices take every proper subset of the induced edges. Also take the full vertex set with any one edge removed. Only instances 107 and 364 have qualifying graphs. In each, 270 have five vertices and 18 have nine. This sampling leaves larger multi-edge deletions open.

For each graph take all local section classes under the [incident-span reduction](thirteen/transport.py). In the direct sum identify the overlap vectors and the marked local witnesses. Failure of any fibre to inject is a certified collapse for the class. Otherwise search for a common binary projection preserving the reading. Each success is inverted on every fibre and all overlap maps are checked. The archive stores original edge masks and original option indices, with zero for collapse and a positive seed for a verified projection. A negative code would be undecided.

| Lift | Graphs | Graphs with local sections | Frames | Collapses | Undecided |
|---|---:|---:|---:|---:|---:|
| 107 | 288 | 203 | 1,674 | 8 | 0 |
| 364 | 288 | 202 | 2,037 | 40 | 0 |

All injective classes in this panel have compatible frames. The [abstract field obstruction of XIV](campaign14.md#an-injective-quotient-without-compatible-frames) has yet to appear in these original lifts.

## C. Completing point and line supports

[Extension test](sixteen/matrix.cpp) · [Population join](sixteen/matrix.py) · [Exclusions](../artifacts/campaign16/matrix.json)

Keep [XV's projected slice test](campaign15.md#c-charging-actual-rank-one-points). When the projected dimension stays nine, a successful twelve-product span has three quotient coordinates. Its productive labels, those carrying differences beyond the internal product span, must together with the internal products span at least five dimensions in the slice space $W$. XV decided planes with three independent productive labels, but passed any point or line that could already reach five with fewer independent labels.

Choose a productive label on such a point or line and let $x$ be one actual product above it. Every successful extension plane containing the label spans $W+\langle x\rangle$, even if it originally used a different representative. Thus one **ten-dimensional** test decides all completions through that label at once. There are only two quotient coordinates left. This includes completions using only single products on new labels.

Use the [two-dimensional extension solver](nine/windows.cpp). Internally it counts the span of rank-one points and groups rank-two differences by the quotient label of their factors. At most three nonzero classes can occur. Their differences must supply every missing dimension except possibly one, for which a representative from the third class must complete a sum from the other two. If the internal span is already of codimension one, a point outside it of rank at most three suffices. The sum of its at most three products and a basis of the internal span fits the budget.

A successful ten-dimensional test passes the projection. A failed one eliminates that label from every successful plane. Delete it and repeat while any short support can reach five. Finally return to XV's independent-triple search on the surviving labels. The original catalogue cap of 21 and bypass for internal rank at least three remain conservative. The projection is a necessary test for the original substitution. Passing it leaves the substitution question open.

The survey visits 39,195,213 directions, builds 32,746,103 catalogues and passes 3,663,635 on the size cap. Of 3,298,142 short-support cases, 11,547 pass the ten-dimensional check and 3,286,595 are excluded. There are 113,975 point selections and 3,402,529 line selections, since several failures may occur on one direction. The triple search sees 1,164,216,653 candidate planes meeting the difference threshold and begins 1,171,639,440 shift searches. These counts concern projected directions and their extensions.

| Stage | Rank nine open | Rank eight open | Total open | Cumulative exclusions |
|---|---:|---:|---:|---:|
| Through XV | 255,877 | 23,018 | 278,895 | 10,344,575 |
| Through XVI | 200,868 | 23,018 | **223,886** | **10,399,584** |

This excludes 55,009 more windows across all thirteen hosts, bringing coverage to 97.89% of 10,623,470. The rank-eight panel is unchanged. For example Laderman loses 5,684 windows and retains 17,100 rank-nine cases.

An independent check generates twelve-product examples in seven-by-seven binary coordinates, then breaks a singleton representative in half of them. It compares deletion against running the [direct extension test](eight/planes.cpp) on **every** productive label, with no pruning by leading gains. Assertions require both passing and failing cases for each kind of short support.

## D. One early gate mixing the two input halves

[Enumerator](sixteen/walsh.cpp) · [Circuit replay](sixteen/walsh.py) · [Statistics and witness](../artifacts/campaign16/walsh.json)

Use the 242 raw schedules and all 350,457 suffix boundaries from XII. In addition to ordinary crossings permit an early mixed value
$$
 g=u(X)+v(Y)
$$
with signed values from the two raw producers. Each boundary value $w(X)\pm w(Y)$ may be computed directly or by one signed sum of $g$ with a pure raw value. A matched early value can supply its ordinary crossing directly. It then requires both raw forms and cannot help a different name. The unmatched case costs one additional gate. Suffixes can differ. The sixteen final restorations remain explicit and uncharged.

**Projection test.** Assign the plus suffix to the left producer and the minus suffix to the right, or reverse this assignment. Charge each suffix its tail and crossings and its assigned producer's live raw gates. If $g$ allows a form to be missing on the left it must be $v$ up to sign, since the right half of the mixed value remains untouched. The other requested left forms must be available. The missing value can be synthesized from $u$ and the raw correction by one signed addition. The same argument holds on the right with $u$ missing.

The enumeration unions the exact raw dependency masks for the other requests and both parents of this possible correction. It even allows a value present in the schedule to be omitted from the live gates. The minimum projected score before paying for $g$ is 27, against 28 for ordinary supply, over 258,725,774 parent checks. Thus an improvement requires exactly 55 and both projected scores equal to 27 **under both assignments**.

Consequently $u,v$ must both occur at both boundaries. Each producer must supply the corrections for both signs, hence both $u+v$ and $u-v$ up to signs, in addition to its own mixed parent. Check these requirements for a single boundary on both producers. Any 55 solution would give a sum at most 55 for that boundary, since all its raw requirements are covered by the original pair of live producers. This necessary check has 1,342,114 one-sided entries and 116,389 paired choices. Its minimum including $g$ is 63. The archived 63-gate example realizes this more restrictive case and uses $g$ four times. **The overall optimum stays 56** by the ordinary construction. A second mixed parent or a chain of mixed corrections lies outside the proof.

## E. Outcome-dependent probe intervals

[Training and evaluation](sixteen/execution.py) · [Batch records](../artifacts/campaign16/execution.json) · [Forward yields](../artifacts/campaign16/primes.json)

On XV's twelve streams fit all 25 policies with one interval after rejecting the learned order and one after accepting it. Both gaps range from one through five. Start at batch zero. Pay for both orders on each four-input probe, then use the selected order until the next probe. The best training choice, $(5,5)$, costs 427,727 nodes. The best genuinely outcome-dependent choice, $(4,5)$, costs 428,911. Freeze them for seeds 16001 through 16012. Change times are 17, 6, 12, 8, 11, 15, 7, 10, 14, 9, 16 and 13 batches. Each stream has 16 training inputs and 24 batches of 64. Every computed decision is checked against the direct constraints.

| Policy | Fresh nodes |
|---|---:|
| First batch only | 450,823 |
| Every batch | 486,763 |
| Every four | 439,614 |
| Every five | 440,296 |
| Every six | 429,320 |
| Every twelve | 438,271 |
| XV schedule | 438,140 |
| Four after rejection, five after acceptance | 440,704 |

The nonconstant choice loses 408 nodes to the fixed five. Six has the best observed total but exceeds the fitted delay cap. These comparisons concern charged nodes on the stated streams. Machine timings are separate.

### Prime-yield checks

Freeze the union shortlist at start 688. Refresh each of the other methods on two new 32-input windows, keeping a budget of sixteen constants. Independently confirm all hits by segmented sieving.

| Degree | Start | Frozen | Single | Pair | Union | Spectral |
|---:|---:|---:|---:|---:|---:|---:|
| 4 | 720 | 88 | 97 | 97 | 96 | 26 |
| 4 | 752 | 80 | 89 | 70 | 90 | 14 |
| 5 | 720 | 92 | 93 | 92 | 92 | 56 |
| 5 | 752 | 73 | 71 | 64 | 64 | 46 |

Refreshed union wins twice, ties once and loses once against frozen. On this panel the refreshed single method has the highest aggregate yield.

## Reproduction

All 14 result files reproduced byte for byte. All 18 new tests and 154 regression tests passed.

The programs read the checked-in controls from previous campaigns. Use Python 3.11 or later and a C++17 compiler supporting 128-bit integers. Run from the repository root. The full matrix survey and forward prime checks can take several minutes. Results and machine-dependent timings are archived separately.

```sh
d=$(mktemp -d)
for p in compiler full hybrid transport matrix walsh execution primes digits rdic union fox wires rates
do
  python -B -m composition.campaign16 "$p" --inputs "$d" \
    --seconds "$d/$p-seconds.json" > "$d/$p.json" || exit 1
  cmp "$d/$p.json" "artifacts/campaign16/$p.json" || exit 1
done
python -B -m unittest -v test_composition16 test_composition15 test_composition14 \
  test_wire_powers test_composition13 test_label_pilot test_composition12 \
  test_composition11 test_rdic_fox_pilot test_composition10 test_composition9 \
  test_digit_pilot test_composition8 test_composition7 test_parsimony test_composition6
```

For an individual repeated partition the [record calculator](sixteen/wires.py) returns a pair of certified bounds. Equal endpoints are an exact cost. In the remaining intermediate regime the optional `enumerate_layers=True` runs a search exponential in the copy count.

```python
from itertools import product
from composition.sixteen.wires import record_bounds

grid = set(product(range(1, 7), repeat=2))
group = {p for p in grid if p[0] <= 4} | {(5, 1)}
assert record_bounds([group, grid - group], 7, 7) == (3, 3)
```

## Next experiments

1. Settle the remaining intermediate allowances beyond twelve copies for nonuniform direction groups. Test whether a union of several coloop layers can force a larger price than either endpoint. Extend to different partitions in different copies.
2. Seek a global rational obstruction or a split point beyond the five-mode height bound. A split candidate would still require positive factors.
3. On the matrix search, index the costly ten-dimensional tests by the extended space and attack the remaining catalogue and internal-rank bypasses. On the compiler, test joint resynthesis of the output stage as well as inputs, with an explicit charge for reused sums.
4. Survey larger multi-edge deletions on the lift examples, and allow a second early mixed Walsh gate. Fit the maximum validation delay on more than one earlier panel, then freeze it for new streams and continue the forward yield checks.
5. Seek direct base-58 identities and a rule for choosing new library generators from a chart. Test pairs of added observation bases on the two digit witnesses. Compare union evaluation including construction and storage when queries arrive one panel at a time.
