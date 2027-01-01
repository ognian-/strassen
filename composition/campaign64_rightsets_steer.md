# A decoder fixed before both punctures

[Prediction](campaign64_rightsets_predictions.md) · [Earlier sender and actuator](campaign63_rightsets_signal.md) · [Commands and quote clocks](sixtyfour/rightsets_steer.py) · [Physical tests](../artifacts/campaign64/rightsets_steer.json)

Keep the 110 punctures and all original advice words. The sender receives the puncture locations and the possibly corrupted receipt. The actuator receives only the command, and in the first column below also the restoration destination. It must choose an eligible paid donor. The same damaged-word table is installed before every puncture choice.

| Command damage | Destination disclosed | Destination hidden |
|---|---:|---:|
| Clean |2|3|
| One announced erasure |3|4|
| One unknown substitution |5|6|

These are exact command lengths in bits. Both damaged-command rows hold with independent advice and command faults and with only one fault shared between them. Earlier persistent consultations and fees stay fixed. The previous address-dependent tables gave a price of two or three on substitution at a disclosed destination. A price of five is now necessary even though the sender still knows both locations.

## A four-name obstruction

For each accepted receipt make a forbidden set from the two punctures and all compulsory consultation dates, meaning every still-possible advice index except the last. Over the actual receipts **every triple of the eleven possible donors** is contained in some forbidden set, even restricting to receipts that are themselves sent words. But exactly 37 four-name sets have a usable donor in every case, 60 if only sent receipts are required. The producer counts these using the actual stored words and replays every chosen donor. The clean-receipt obstruction is why sharing the fault does not improve the worst case.

Thus each destination needs four possible output names. This proves the clean bounds and the erasure bounds by considering a specified erased position. For substitution use the binary cube of received commands. For one destination retain all centers ever sent under **clean advice**. Their radius-one balls form a family whose transversal number is at least four. Otherwise the donor labels at three meeting vertices could be forbidden together. At that clean receipt the entire ball of the chosen transmission would have to be safe.

In four positions the radius-one balls about a dominating set of four words cover all possible centers. There are 40 such four-sets, and every pair of vertices lies in one, checked by inspecting all four-subsets of the sixteen words. With eleven names some two vertices share a name on a one-destination table. Any unused entry can first be given an arbitrary label. Extend this pair to a dominating four-set. At most three labels would meet every ball, impossible. Shorter commands can be padded, so five positions are necessary.

In five positions the two destinations need disjoint unions of balls. The smaller union has at most sixteen vertices. The ledger checks the following finite lemma. Any nonempty family of radius-one balls in the five-cube with union size at most sixteen can be met by three vertices. Translate one center to zero and adjoin centers in increasing order, stopping when the union exceeds sixteen. For each family choose a vertex of the zero ball and try each pair of other vertices as a meeting set. This exhausts the possibilities by monotonicity of the union. Hence five positions cannot serve both destinations.

For attainment select a universal four-name set. Encode the index in two bits, appending one destination bit if hidden. For a known erasure add a parity bit. For substitution append three parity bits by XOR of columns 3, 5 and, if needed, 6 for the one bits in this message. A single information difference adds two parity differences. Two add at least one since the columns are distinct. This gives distance three, and all corruptions are checked directly. The [four paid warning choices](campaign64_issued.md) permit this same short table. The reverse prediction was that shared command damage might make one table smaller. The clean-advice triple obstruction refutes it.

## Which compulsory quotes can a permanent seven protect?

[Quote partition lower bound](campaign63_rightsets_signal.md#no-quote-partition-can-reduce-eight-to-seven)

Use all 144 schedules including denied validations, the first gross faces of eight on actual promises or nine on the posted ceiling, collateral four and the original edits and quiet resumes. Give each schedule four separate tests for a constant final quote $h\in\{1,2,3,6\}$. A protected case retains compulsory purchase when affordable. A waiver allows declining that final purchase before repayment. Declining a protected purchase is never a successful release.

**Exactly 504 of the 576 tests can be protected simultaneously.** There is only one possible exclusion set at that optimum. At the third paid validation, the 72 edited tapes have balance $e=-1$ before including the face. The other 72 have $e=1$. At $e=-1$ quote three forces a final payment and leaves a required grant $4+3-(-1)=8$. The LXIII obstruction at all later paid validations, rechecked from the raw tape, prevents any later release there at seven. This also excludes waiting with full future disclosure. Waive precisely these 72 cases. A single conditional instruction, triggered by $e=-1$ and the quoted three, suffices. Declining that purchase leaves a grant of one. If waivers must be unconditional across tapes, losing the entire quote-three class instead protects only 432.

At face eight the third validation works on every other case, without needing to know the fee before announcing the release. At posted nine and quiet balance one, quote six now forces a purchase costing nine in grants. Waiting once lets all four quotes through. Thus only the observed balance and face are needed to select the date. The replay stores both the earliest attainable date after quote disclosure and the grants with the release date selected before fee disclosure. Under constant unit tariffs, the first face is two and all 144 grants are zero. The controls retain the original arithmetic of the tape throughout. In particular with face eight the quiet six is not affordable, so this otherwise expensive quote can cost zero.

The result translates the donor obstruction to timed actions. At the actuator no fixed three-name stock survives all clean histories. At validation one exposure, a quote on the edited balance, already fails even with complete information. Removing that one *condition* restores feasibility while leaving the other appearances of the same symbol untouched. Back in the actuator experiment, limiting damage to a clean receipt instead of all receipts changes the number of surviving stocks but does not restore three names.
