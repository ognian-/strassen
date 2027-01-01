# LXI · Which alternatives have to fit at once?

[Discovery commitments](sixtyone/calibrations.md) · [Earlier campaign](campaign60_calibrations.md) · [Scope](campaign61_plan.md)

In some services the geometry determines a small list sufficient for every optimum, even before the customer announces the job. In others an ordinary change of label or a missing date decides which constraints coexist. A fixed price, a dimension count or a list of individually feasible moves can conceal that change.

## Obtain the rule from the observations

* On the [Fox square](campaign61_calibrationsfox.md), two decisive contacts and an implication test on the full square force the four ordinary readings $4,12,18,29$. They work throughout the two-gain quadrant in both protection orders. On the repair trees, 10,355 of the 349,489 trees in the second population still pay for hidden addresses even after the fault depth is disclosed.
* For [continuous clocks](campaign61_calibrationsphase.md), the first twenty columns identify nine critical jobs among 134. Only their largest allowed separation matters. When the [bank can withdraw a booking](campaign61_calibrationsphase.md#one-of-two-bank-bookings-can-fail), the later date sets the worst bill. A common book realizing both separate optima can still fail, even at zero old total regret. The last **first** failure on total-only prices occurs at 62 jobs.
* With [two requested flips](campaign61_calibrationsjets.md) there is one hidden parity rule on every one of fourteen successful installations. For three whole permutations, the necessary and sufficient condition changes from pairwise disjointness to an empty triple intersection when the single revocation is renewable. The resulting scores are 141 and 255. Under [nonuniform tariffs](campaign61_calibrationsrights.md) an optimal repair design can give up 47 old rights because the competing design losing two must retire a right the large redesign keeps.
* In the [independent polynomial chart](campaign61_calibrationschart.md), centering and the first slope force a quadratic alternative at quarter order. Two graded orderings of the cubic graph still miss 27 local changes of replacement price. The next constraint has to come from the supplied lower terms. Local formal models do not implement the readings.

## Keep the timing and arithmetic fixed

* On the [three-read obstruction](campaign61_calibrationsorbit.md), the actual lists admit a signed transposition of occupied positions. Following the required changes rules out a common nine-write sender. For the [adaptive reader](campaign61_calibrationsreader.md), the asymmetric fourth branch attains $2h/5+\sqrt{8h}/5+O(\log h)$ with the full late-check charge. The lower coefficient is sharp for that model.
* On the [golden product](campaign61_calibrationswords.md), four histories restore the full odd price six. At every smaller saturated space the binary obstruction alone fails to force six. Meanwhile [two conjugate copies](campaign61_calibrationsconjugates.md) now give eleven rational outputs with one known side, up from eight. The answer depends on the cross readings of an actual five-cycle. The unrestricted rational maximum with that side known remains between eleven and thirty.
* On [consecutive flags](campaign61_calibrationsflags.md), keeping the first polarity gives the 1,879 deadline and dropping it restores 1,884. On [ordered Pascal traffic](campaign61_calibrationspascal.md#a-prefix-seen-on-the-same-calls-or-independently), seeing the first transition never pays one bit in the stationary-suffix benchmark. It can pay on the held traffic. With 1,024 transitions the two-witness paid forecast beats the five-witness forecast on aggregate, and by 4,065 their order reverses.
* On [physical lengths](campaign61_calibrationspascal.md), full byte and sweep optimization gives a second region where five entries win strictly. Two services of three simultaneous dates can share one spare at the price of two dedicated spares on the entire load curve, if the middle dates have a fixed nonzero offset. With independently hidden middle dates the owner can always be chosen before disclosure.

## Transfers to test next

Derive the hidden obligations before buying a removal. The nine critical jobs on the clock and the two contacts on the Fox square suggest first testing just the two extreme booking dates on the bank, at 62 jobs with the peak reinstated. In reverse remove a forcing root on the repair trees and test whether a previously adequate date now loses the optimum. Keep the exact early and late policies.

The missed simultaneous use of the spare and the parity of two flips give opposite predictions for a larger service. With three simultaneous dates and two services, first charge an additional inherited setting at both ends. Test whether any permutation of middle dates can still avoid simultaneous need. In reverse test the three permutations under an adversary specifying the middle pair before purchase. Retain the independently hidden dates and renewable ban as controls. For the arithmetic test, lift the binary five-term answers at proper subspaces to odd integral answers before pricing the unknown diagonal on the conjugate pair.

## Reproduction

From the repository root with the usual dependencies and a C++20 compiler, run the following in a fresh directory for each replay. The scripts use the older committed data identified in their chapters. The file `calibrations.py` only provides JSON input and output.

```bash
out=$(mktemp -d)
for suffix in jets rights phase clock flags chart faces loss orbit reader words conjugates dual order weight
do
  python -B -m "composition.sixtyone.calibrations$suffix" --out "$out/calibrations$suffix.json"
  cmp "$out/calibrations$suffix.json" "artifacts/campaign61/calibrations$suffix.json"
done
python -B -m unittest discover -p 'test_composition61_calibrations*.py'
```
