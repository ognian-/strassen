# The first trusted read can exhaust the time budget

[Overview](campaign60_rightsets.md) · [Prediction](sixty/rightsets.md) · [Calculation](sixty/rightsets_windows.py) · [Last stock search](sixty/rightsets_silence.cpp) · [Every question and injury](../artifacts/campaign60/rightsets_windows.json) · [Checks](../test_composition60_rightsets_windows.py)

## Three starts, only one at seven calls

Use the [144 actual Boolean windows](campaign56_beforerate.md) on sixteen alternatives, the [same damage rules](campaign59_spiralrights.md#installing-a-transient-fault-reader) and **one trusted first read**. Charge installed questions by catalogue index, including the first. Each attempted question on the same path needs a fresh physical support. Other branches can use different indices on the same support. Silence is announced, a wrong bit is ordinary, and an adversary may save its fault. Here are the minimum installations. The precommitted column fixes the *identity* of the second test, allowing the two prior answers for all further processing.

| First | Silence in five calls | Silence in six, precommitted | Wrong answer in seven | Wrong answer in eight, precommitted |
|---|---:|---:|---:|---:|
| 51 | 9 | 8 | Impossible | 11 |
| 78 | 9 | 7 | 11 | 11 |
| 79 | 10 | 8 | Impossible | 11 |

An unannounced choice between a wrong answer and silence gives the wrong-answer columns. Any inversion strategy can treat silence as the bit zero. This uses at most one disagreement and all subsequent bits are honest. Conversely a strategy handling both has to handle inversion alone. The records also implement a separate silence response.

Only 51, 78 and 79 among all 144 have balanced initial masks. The two early deadlines force this. Under silence at least one branch of an unbalanced first test needs nine answers in four calls, impossible after erasing the next bit. Under inversion suppose an initial branch has $m\ge 9$ alternatives. The second test has a reply keeping at least $j=\lceil m/2\rceil$ of them without an error. For this reply the five remaining tests must accommodate at least $6j+m-j\ge34$ ordinary transcripts, exceeding 32. The later columns compare the **same three** initial choices. At five calls for silence and seven for inversion the next question must split either eight-element side evenly. Following silence at a later date leaves only two ordinary bits on the larger side in the first case. With inversion, if $j$ remain compatible without a past error after the second read, there are $j(1+5)+8-j$ required transcripts at five remaining bits. Both replies therefore require $j=4$. For each of the three starts the two lists of balancing indices are disjoint. Hence precommitting the next test at these deadlines is impossible even with every test installed. **One further call suffices for all three starts.** With 51 or 79 the original inversion deadline fails even after disclosing the first answer before choosing the second.

### A lower bound on installed tests without a deadline

Each pair on the same side needs at least two separating questions under silence or three under inversion. Otherwise adaptive use can be given identical replies on both histories. Silence the unique separating question, or spend at most one lie on each candidate in successive disagreements. For each triple under inversion, a binary question distinguishes either two pairs or none. Three required differences on each pair therefore need at least five nonconstant questions on the triple. Silence at depth five additionally needs **two** balanced questions per side because the first after the trusted call may itself be erased.

The [integer certificates](../artifacts/campaign60/rightsets_windows.json) assign nonnegative weights to pairs, triples and balance obligations. A triple earns its weight only once on a nonconstant test. The paid demands divided by the maximum earned per subsequent question give the following bounds before rounding up.

| First | Silence with balance | Silence without balance | Wrong bit |
|---|---:|---:|---:|
|51|180/26|78/12|117/12|
|78|40/6|292/50|348/38|
|79|68/10|26/4|39/4|

Each ratio is verified with integers at every physical candidate. In the last two columns the resulting six or seven and ten **subsequent** reads suffice at the relaxed deadlines with fixed second test. These are also optimal installation sizes without any deadline. The paid date can remove a need for hardware.

### The silent shortfall

For the unrelaxed silent deadline the weighted test first requires seven subsequent reads at every start. Enumerate stocks at this bound, retaining both copies of each pair and balance obligation. Choose an unmet obligation with the fewest supporting candidates, preferring those with two copies still due. Branch on the first supporting question of the completion, removing earlier supporting indices to avoid duplicates. Charge its deficit below the certificate cap plus the weight of each already exhausted obligation that it redundantly pays. This charge cannot exceed the remaining gap between total available and required weight. If every remaining slot needs the same obligation, restrict those slots to its supporting indices.

The three lists have sizes 1, 61 and 3. **All fail the adaptive test.** At 79 there is still no qualifying bank of eight subsequent questions. The extended search also permits completing a stock after every coverage demand has been met. For 79, the exhaustive eight-question pass visits 1,131,983 nodes and finds 20,542 fully covered stocks. None succeeds. The nine-question continuation $35,67,131,12,29,43,70,93,127$ does. The order here describes a stock. The archive gives the actual adaptive replies. Every winning installation is replayed with physical supports, including all clean calls. The old bank $78,15,61,4,32,7,127,132$ works in six under silence but fails in five and still admits pairs of distance less than three for inversion.

### Exact continuation test

Let $C$ be the set consistent with no error and $D$ the set already needing one, $n$ calls remaining. Stop at a singleton. For a test with ordinary reply side $A$, replace the two sets by

\[
 C'=C\cap A,\qquad
 D'=(D\cap A)\cup(C\setminus A)
\]

in inversion mode, dropping the second term for silence alone. The declared silence successor is $(\varnothing,C)$. Remove all indices with the used support. A test succeeds exactly when each reachable child succeeds. Reject any state with $|C|(1+n)+|D|>2^n$ under inversion by padding stopped transcripts to length $n$ on the ordinary binary channels. Before a silence and with $n>0$ use $|C|\le 2^{n-1}$ by spending the silence at the next question. Afterward apply ordinary capacity. The eight-test search in the C++ routine uses the equivalent silent recursion with one live set and a flag recording whether the loss occurred, and the bound of $2^{n-1}$ before the loss. On this channel a constant test can always be skipped. For the inversion impossibilities the recursion is given **every** available catalogue index. The test only forbids supports already consumed on that very path.

The [execution comparison](campaign60_rightsets_service.md) supplies the reverse test. Test the same weighted triple obstruction with a persistent physical fault. In the other direction take one of the nine protected cuts out of the trusted installation and require its question to be chosen before the first answer, auditing the complete reply classes. Moving the fault date can change which errors share one transcript without changing a single clean answer.
