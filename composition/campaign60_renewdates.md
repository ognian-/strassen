# LX · Hiding the date order restores the fifth price

[Transfer from LIX](campaign59_sharedlengths.md) · [Earlier Pascal edits](campaign60_calibrationspascal.md) · [Reoptimization](sixty/renewdates.py) · [All frontiers](../artifacts/campaign60/renewdates.json) · [Physical replay](sixty/renewphysical.py) · [105 rebuilt files and settings](../artifacts/campaign60/renewphysical.json) · [Tests](../test_composition60_renew.py)

A five-load choice on three service dates saves bytes but loses to some other choice at every linear fee, **for every known order**. Hide that order until installation and the five-load choice wins strictly at every fee between 74 and 82 bytes. One additional place to remember a dormant setting removes the entire interval.

## Same records, three dates

Use the [twelve original files and 1,326 length pairs](campaign59_sharedlengths.md#what-is-frozen) with the pinned final records and physical layout unaltered. Serve each mode $0,1,2$ on its own date. A date reads its files at orders $29,41,53,65$. One installed assignment fixes a pair for each file before serving any date. Different files of a date can use different pairs, but only $C$ distinct pairs can be active on that date. Let $A_i$ be this set on mode $i$ and $k=|\bigcup A_i|$ be the global stock.

By default, keeping a setting during an unused date is prohibited. A start of any run of consecutive active dates costs one load, even if a different setting is used in between within one date. At three dates the order enters only through the middle mode $m$. If the others are $i,j$, the exact charge is
\[
           L_m=k+|(A_i\cap A_j)\setminus A_m|.
\]
For a hidden order demand a common assignment meeting the cap for every $m$. Charge its largest possible $L_m$ when offering a linear load fee. With the middle disclosed before installation each assignment may be optimized for it. Disclosure of an already used order cannot help with the first installation.

The duty to pay for reacquisition depends on the permitted memory. In the **spare** control retain up to $C-|A_m|$ dormant endpoint settings at the middle date. The **plus one** control allows one additional dormant setting, keeping the same capacity on active pairs. If $s$ dormant positions are permitted replace $L_m$ by $\max(k,L_m-s)$. Endpoints and the actual middle are known when carrying out these actions. In particular late discovery of the order permits adaptation of register contents, with the original file assignment fixed.

## The reversal

Take $C=3$ with no inactive use. Vary only the load cap. The stock cap here is unrestricted. A load cap already bounds the stock.

| Context at installation | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Middle 0 | 633288 | 633172 | 633100 | 633024 | 632976 | 632956 | 632952 |
| Middle 1 | 633288 | 633172 | 633100 | 633024 | 632976 | 632956 | 632952 |
| Middle 2 | 633288 | 633184 | 633116 | 633036 | 632976 | 632972 | 632952 |
| Hidden | 633288 | 633288 | 633124 | 633088 | 632976 | 632976 | 632952 |
| Hidden, plus one | 633288 | 633172 | 633104 | 633024 | 632976 | 632956 | 632952 |

The first two caps in all five rows give 634404 and 633544 bytes. A cap of nine already permits every active use. Allowing spare registers alone leaves the first four rows unchanged.

Write $F_j$ for the least file bytes under cap $j$. For any fee $f\ge0$, compare $F_j+jf$ over these columns including one and two. A repeated byte price can use the earlier cap. Any strict decrease at $j$ needs exactly $j$ loads. To win at five against four and six when the middle is 0 or 1 requires $76\le f\le72$, impossible. With middle 2 this becomes $80\le f\le68$. The obstruction to supporting the fifth entry in the earlier stock experiment therefore transfers to every known order even after charging starts and restricting each date. Hidden order changes both neighbours. Against **all** rivals the sharp interval is
\[
           74\ \le f\le\ 82 .
\]
Seven gives the lower endpoint and three the upper. At $f=78$ the winning bill is 633514 bytes, eight below both competitors. At the higher cap of six the corresponding bounds are $112\le f\le36$. The unsupported strict improvement is still present, now one column later. With a dormant place the fifth comparison becomes $80\le f\le68$ again.

### Why the order changes the answer

Use pair indices starting at zero in the [ordered grid](../artifacts/campaign59/sharedlengths.json). Here are two actual purchases. Each tuple lists the four files of that mode in increasing order.

| Assignment | Mode 0 | Mode 1 | Mode 2 | Loads by middle 0,1,2 |
|---|---|---|---|---|
| 633100 | 18,18,128,327 | 18,18,128,327 | 18,77,77,692 | 5,5,7 |
| 633124 | 18,18,130,687 | 18,18,143,687 | 18,77,77,687 | 5,5,5 |

The first has two labels that return across an idle mode 2. In the second the two repeated labels 18 and 687 serve all dates, and each other label serves one. The second winner is therefore feasible in every order. At four loads one optimal common plan simply repeats 18,18,77,687 on each date. A separate [lower test](../test_composition60_renew.py) checks this price by excluding every cheaper four-part partition meeting the three-active cap with each part supported either on one date or on all three. Omitting that cap gives a false claim. Four active pairs do allow a common bill of 633176 at four loads. The three-stock floor already rules out a cheaper assignment with fewer labels. At five loads with only four installed pairs the best common bill under the three-active cap drops to 633172. Thus preinstalled labels and paid restarts cannot generally be substituted at equal numerical budgets.

### Returning to byte identities and actual movement

The label pairs in the displayed plans are
\[
\begin{array}{c|rrrrrrrr}
  &18&77&128&130&143&327&687&692\\ \hline
 a&128&192&231&231&231&341&576&576\\
 b&707&1100&1152&1184&1987&1816&1816&3034 .
\end{array}
\]
Count changes of each of the two literal fields between successive files, with no initial charge. For both displayed plans, all six date orders cost 16 field changes in increasing file order on each date. A field count alone would miss the extra two loads. Now sweep the middle date in decreasing order, still increasing on the other two. In the first plan, date orders 012 and 102 cost 12 and the remaining four cost 14. Even 012 and 210, with identical load count, now differ. Reversing the *whole* sequence always preserves the count. The second plan costs 12 in all six modified orders. The canonical opening plus sweep counts are 787660 and 787394 words, respectively. In this example the 24 extra bytes save 266 words. No sweep charge was used in fitting either plan.

For each of 45 exhibited assignments on the frontiers the archive supplies the ordered lists of entries into service and individual field changes. The checker recomputes all 105 distinct assigned file and length-pair combinations with the [original interval solver](fiftynine/_sharedlengths.cpp), reconstructs each packed image, charges the full file and opening, decodes all records with the [physical reader](fiftyfour/_pascalstates.py), and checks every recovered coordinate and schedule bit. These are attained counts on selected witnesses. Other tied choices in a byte cell can have different secondary costs.

## An information price at every cap

Use every stock cap and load cap from 1 through 12 independently. The sender knows the middle mode before commitment. The decoder wants its own best bytes for that mode, under both caps. Count the number of messages necessary, with no free timing. Test the optimum with one assignment shared by an entire subset $S$ of the three middle modes. That subset is admissible exactly when its optimum equals the separate optimum of **each** member. Partition the three modes into as few admissible blocks as possible. This test permits all possible ties in the file assignments.

| Active cap | Dormant policy | One message | Two | Three | Largest excess of a common plan over the worst separate price |
|---:|---|---:|---:|---:|---:|
| 1 | none or spare | 133 | 11 | 0 | 156 |
| 2 | none or spare | 116 | 28 | 0 | 68 |
| 3 | none or spare | 114 | 30 | 0 | 104 |
| 4 | none | 102 | 37 | 5 | 16 |
| 4 | spare | 125 | 19 | 0 | 0 |
| 1 | plus one | 144 | 0 | 0 | 0 |
| 2 | plus one | 135 | 9 | 0 | 0 |
| 3 | plus one | 136 | 8 | 0 | 0 |
| 4 | plus one | 144 | 0 | 0 | 0 |

At $C=3$ and both caps four, the common price 633288 exceeds the worst known-middle price by 104 and one bit separates middle 2 from the others. At $C=4$, both caps eight, no dormant use, the three separate optima are **632920, 632928, 632924**. Three different bills force three messages, even though a single assignment already meets the worst bill of 632928. This is the same distinction between worst-case service and individually optimal service that drives the [first-seat disclosure](campaign60_observations_dates.md#1-two-messages-one-game).

## Exact reduction

For each nonempty subset of files $S$ compute the cheapest common setting over the 1,326 grid rows, discarding infeasible cells. Call the result $G(S)$. A part $S$ contributes one to stock, its three incidence indicators to activity and a vector of three starts. Each start count is one plus the indicator that the part meets precisely the two endpoint modes. The seven counts are additive over labelled parts.

On each remaining mask, try every part containing the least file and recurse on its complement. At every vector keep a least total of the $G(S)$ and a realizing split. Different parts may choose the same pair. **Merging them cannot increase any capped resource.** The active-date set is the union. The number of runs in the union is at most the sum of the numbers of runs, separately for every order. For dormant use the price $\max(k,L_m-s)$ is nondecreasing in stock, starts and middle activity. Splitting any physical assignment by its actual pair identities proves one direction of the minimum. Conversely any partition under the caps realizes a legal assignment after merging. Hence retaining only one least-price partition per vector loses no capped optimum. Equalities requiring an exact number of different labels regardless of their use would need a different argument.

The recursion visits 2,049 masks and 1,017,464 transitions with 1,308 distinct complete vectors before merging. Filtering by simultaneous componentwise dominance and file bytes leaves 337 representative rows. Project them to each active cap, each dormant policy and each nonempty subset of middle modes. For every stock and load cap retain the cheapest admissible row. The [archive](../artifacts/campaign60/renewdates.json) stores strict frontier cells. Taking all cells at or below both bounds recovers every requested price.

A next check is to expose the middle only after the first mode has emitted its first file. The physical principle to test in reverse is whether an already paid header can force two plans with different stock counts to continue with the same pair. The present model fixes all pairs before writing and keeps the date's files together.
