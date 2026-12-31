# The last time a measurement still buys the right action

[Campaign LX](campaign60_plan.md) · [Predictions, including the misses](sixty/choices.md) · [Earlier prices](campaign59_choices.md)

On word 538 an observation at the halfway point of a physically closed return sees **the same stock in every case**. A single bit three steps in or seven steps in tells which repair will work. At step seven that bit needs an address. Drop the address and a different test at step six succeeds. The exact dates apply to all 34 shortest exterior-imbalance returns at the three paid anchors with the serial guard.

This illustrates a distinction across the ten investigations. The set of useful times can have holes. There may be enough information to name a cheapest price without being able to choose a legal action at that price. Even when the optimum changes by only one unit, a sender able to **select** which of two prices occurs can sometimes transmit a bit. A recipient auditing a price fixed by someone else has to acquire that same bit.

## What moved between the experiments?

* **One interior look.** [The signed repayment on 538](campaign60_choicesstock.md) can be read after the halfway point and before physical closure. At another repeated stock a zero-price payment first separates the two missing debts at price eight. The more expensive entrance releases the next call for less. [The square on 506](campaign60_choicesgates.md) has two useful physical dates at the same fixed-call count. Hiding which date was used preserves the central choice, yet destroys an endpoint distinction. The quote selected by the sender lowers a private message count on boards 24 and 27 from 16 to 9 before opening and to 13 just after. Retaining the two names of an inserted 538 payment requires 11 bits before a stock read, and a free quote of the common total price fails. On 539 deleting a pair of individually dispensable intermediate successes raises the actual bill from six to nine visits. This motivates testing deletion of two readings on the square, then returning the resulting expiry rule to the family of 538 corrections.
* **A price or an instruction.** In [the six-write calendar](campaign60_choicescomparisons.md) the two optimal endpoint prices combine by a Boolean OR. Carrying these ORs back to the operation still leaves up to one choice per two ordinary dates. A word fragmented into separate contests can require more of those choices than one long run. Requiring the actual supplementary dates exposes even a permutation of the triple names. Conversely on [the ten release triples](campaign60_choicesdispatch.md) adding real intervening edits always loses on sum but can admit peak 26 at arbitrarily long finite lookahead. Both tests suggest sending only the next *required* date, then charging its interactions with later choices.
* **A label for the whole family.** On [the job fork](campaign60_choicesgates.md#which-individually-safe-bills-are-jointly-safe) arbitrary repetitions preserve endpoints exactly when one of two maps works on **every** bill. Two failures suffice to disprove that condition. [The punctured five-rim hub](campaign60_choiceswheel.md) supports both a chordless cycle and five answer sets whose every four intersect. The latter requires testing the whole family even in the absence of a pairwise conflict. The signed deadline on 538 exhibits a third pattern, with a single essential triple. A return test is to allow larger forks, hold the deadlines fixed and look for the first failure where every two bills still share a map.
* **The honest history and the possible alternatives.** At [both comparison installations](campaign60_choicescomparisons.md) even giving away all continuations after the lie has certainly been used still forces at least four scattered early changes on a path if 16 is to work. At [the Walsh services](campaign60_choiceswalsh.md) a hard honest path can keep all three possible outsiders alive while other clients retain a lie. Conditioning the next service on these *sets* gives an exact price even with arbitrarily many renewal opportunities. Try interrupting the Walsh refresh list by one raw question. Conversely require the comparison gate to handle an undisclosed replacement among the surviving clients.
* **Which coordinates travel.** [Staggered rotations](campaign60_choicesrot.md) synchronize different blocks with one fee history. Any sufficiently large set of distinct powers works within a calibrated block, yet an input transposition before taking moments can break one of those records even after the swap is disclosed. [The sixteen-leaf test](campaign60_choicesangles.md) loses its fourth-clade distinction on the starting 76 cases when whole descendant sets disappear. Exactly four of 3,584 sides can regain it in the transferred test. Disjoint clades also fail to guarantee transferable savings on the paired tapes. Next ask whether paying for one unchanged anchor restores the angular choice. In the reverse direction, damage all moments using one affected input rather than deleting an independent output.
* **When the supplier sees a signal.** [The real-price comparison](campaign60_choiceschiral.md) finds a first duel with gap ten, beyond the previous eight. Every higher order attains its old ray bound. [An ordered Heisenberg current](campaign60_choicescurrent.md) supplies the choice through two parity readings even after an unknown lost order. A second hit on the same pole can instead identify the conflicting sections exactly. At an actual activation gate this changes 524 to 536. The next transfer is to charge separately for restoring that one damaged section and for distinguishing the remaining ordered trees after its loss.

## Reproduction

From the repository root with the usual campaign environment and a C++20 compiler, run a module by itself or use this serial loop. The comparison suite reads earlier saved installations and the paid stock programs. The JSON files retain path witnesses, price profiles, certificates and stopping records. The largest graphs have explicit resource cutoffs.

```sh
out=$(mktemp -d)
for panel in angles boxes bound calendar compiler cones current damage debt dispatch edits exception linked mix rot stock stops walsh wheel
do
    python -B -m "composition.sixty.choices$panel" --out "$out/choices$panel.json"
    cmp "$out/choices$panel.json" "artifacts/campaign60/choices$panel.json"
done
python -B -m unittest -q test_composition60_choices test_composition60_choicescalendar test_composition60_choicesproofs
```

[Direct experiments](../test_composition60_choices.py) · [Full six-write operation check](../test_composition60_choicescalendar.py) · [Price and proof checks](../test_composition60_choicesproofs.py)

## Research omissions and constraints

### Policy restrictions

None of these ten assignments required a restricted investigation. The stock experiments concern the supplied signed tensor programs.

### Interrupted investigations

The first anonymous two-obligation projection on 538 stopped at 4,000,001 records without excluding 64. Restoring visible column constraints completed the disjoint-support exclusion. Both the 630-label and unrestricted-operand trials permitting overlaps stopped at the 2,200,000-vertex cap. The joint price tests at six extra units and at 61 stopped mid-layer. The price-59 test completed. Separate tests raised the conditional floors at two entrances to 35 and 37. The third equal-stock entrance stopped in layer seven after 40,000 visits. A stopped trial says nothing against a witness in the unexamined remainder. Carry forward the overlap test and the unrestricted target 63.

### Mathematical obstacles

* The unrestricted 538 comparison remains 33–65. Conditioned bounds at the fifth call do not settle it. The one-term and two-label serial hypotheses differ.
* The early change exclusion leaves redesign at 16 open. At six writes the two supplemental message counts are exact on their families, with no global supplemental maximum yet. The two-map criterion is for the stated three-job fork. The whole-cycle obstruction concerns a single puncture. The dispatch sum and peak do not determine the minimum length at prescribed peak and horizon.
* The continuous dimension proof covers isolate-free edge graphs and the stated concave capacity class. General three-way loss families and compressed moment failures on larger staggered blocks remain open. The fourth-clade comparison resolves the 102 exceptional sides on the supplied data. Generalization beyond those populations remains open.
* A fresh error at every service or forced switches to distinct outsiders change the Walsh game. The two-flag price uses the order-three continuation. The current and supplier experiment is a concrete coupling, with no claim about arbitrary chiral factorization laws.

### Technical limitations

The heavy calculations used limited workers and thermal holds. Short exploratory tests included a raw Walsh pilot that took several seconds. The stock graph drivers compile older entry points under another name, which can cause a warning about a missing final return. Those entry points are never called. Exact real-price subdivisions replaced an inconclusive direct terminal feasibility query. No statistical uncertainty interval is inferred from the angular split.

### Scope deviations

* The paired angular transfer uses complete historical observations on held charts, since the latest fresh draws had only the first-clade tape. It keeps both orientations and both macro choices of a permutation together. Obtain new paired measurements next.
* The deadline channel on 506 uses a separate copy of the square to transmit a bit. Its physical quote and the receiving board's opening are charged separately. The experiment does not realize the board by the signed script.
* Extending the three- and four-date Walsh tests to all lengths, the one-read loss on 538 to reflected times and actual payments, the five-cycle to longer rims and the calendar price to instructions adds questions beyond the inherited plan. In the next campaign return each transfer to the earlier physical calibration before increasing its scope.
