# LIX · A noisy decision between the 24 receivers reduces to avoiding one of six names

[Forecast](fiftynine/together.md#beyond-the-first-two-loss-installation) · [Knot decisions](campaign59_tappairs.md) · [Choice of stocks](campaign59_sendstock.md) · [Calculation](fiftynine/sixmessages.py) · [Receipt](../artifacts/campaign59/sixmessages.json)

Before any product is read, send one binary message choosing a 148-tap installation for the knot calendar after at most two taps fail. Require a single installed choice for each received word, with the same word available to the decoder. Count at most $f$ substitutions and $e$ erasures together. There is no feedback.

**The exact minimum is $2f+e$ in the following cases and $2f+e+1$ in all others.**

| False symbols $f$ | Erasures allowing the shorter message |
|---|---|
| 0 | none |
| 1 | 0 through 8 |
| 2 | 0 through 4 |
| 3 or more | 0 through 3 |

In particular the [five-bin controller](campaign59_sendstock.md) pays five bits with one substitution and two erasures, and here four suffice. Both decisions need a single clean bit.

## Two certificates turn hardware back into a message problem

Number the 24 choices by listing each of the three [solutions](campaign59_tappairs.md) in order, and within each listing its eight unit translates. The six [damage laws](../artifacts/campaign59/diagnosis.json) numbered $12,13,16,26,30,34$ contain a conflicting pair, possibly a loop, in every one of the 24 graphs. The receipt gives one per graph. Therefore the six sent words for these laws cannot all give rise to any one received word.

Conversely, the following cover **all edges including loops** in the respective graphs.

| Choice | Laws in a vertex cover |
|---:|---|
| 0 | 12, 23, 29, 32 |
| 1 | 10, 21, 26, 33 |
| 6 | 11, 13, 14, 35 |
| 7 | 17, 18, 28, 30 |
| 17 | 8, 9, 16, 31 |
| 22 | 1, 22, 34, 36 |

The covers are disjoint. If we have any six words with no common corrupted output, assign one to each cover. Send the word of the cover containing the true law, or any of the six if none contains it. At reception use a choice whose word could not have been sent. All possible laws lie outside its cover, so the calendar is correct for every pair of histories. Thus a physical pair constraint on 37 cases has exactly the same message price as the requirement that six words have no common corrupted output.

## Upper bounds

Any two choices with disjoint covers permit repetition in $2f+e+1$ bits. To save one bit when $f>0$, index the six words by rows. Use sign columns of length six with three negative entries and the last sign positive. Identify a column by the binary mask of the negative entries, least significant bit first. After erasing exactly $e$ columns, a common received word would sign the remaining columns to give nonnegative row sums. Each column sums to zero, so all six row sums must vanish. With fewer erasures the decoder may discard arbitrary additional positions.

* For $e\le3$ take the first $e+2$ of $7,11,13,14,19$ once each, then repeat the first another $2f-2$ times. The five columns are independent, with first five rows of determinant 16. After any $e$ erasures some type still occurs oddly. Its coefficient in the signed sum cannot vanish.
* For $f=1$ take $e+2$ distinct columns from the ten. No two can cancel.
* For $f=2,e=4$ take $7,11,13,14,19,28,7,7$. The receipt checks every four survivors against all sixteen signings.


## Lower bounds for every length

Here the six words are arbitrary. A column and its negative are interchangeable, so take the last entry positive. Say a set of positions can be balanced if, by choosing received bits on those positions, every row has at least as many agreements as disagreements. Two columns can be balanced exactly when some two-bit pattern is missing across the six senders. Choose the complement of that pattern. Consequently, after removing balanceable pairs until none remains, the surviving columns are distinct, and on each pair of them all four patterns occur. With masks $a,b$ the tests are nonempty $a\cap b,a\setminus b,b\setminus a$. The last row supplies the fourth pattern.

Enumerate these remaining sets by adding larger masks passing all earlier comparisons. In order of size zero through ten their counts are
\[
 1,32,195,605,780,543,300,135,45,10,1 .
\]
There are no larger sets. [Testing signs](fiftynine/sixmessages.py) on these small sets gives the following local conclusions.

1. At odd size, every set admits all row sums at least $-1$.
2. Every set of size at least seven has a balanceable four-subset. Among size-six sets, each of the fifteen without such a subset is itself balanceable.
3. The unique size-ten set has a balanceable six-subset.

Combining disjoint balanceable subsets preserves balance. By the odd test, after erasing $e$ positions from length $2f+e-1$ with $f>0$ one can always reach a common output with at most $f$ substitutions in each word. Any shorter scheme could be padded. With $f=0$ it suffices to erase everything at length $e$.

Now try $2f+e$. To disprove a design it suffices to choose $2f$ columns admitting balance. Any further erasures can be spent in advance.


* When $f=1,e\ge9$, any eleven columns contain a balanceable pair.
* When $f=2,e\ge5$, start with nine columns. Either take two disjoint balanceable pairs or apply the four-subset test to the at least seven columns left after all pairs have been removed.
* For $f\ge3,e\ge4$ reduce first to $e=4$. At length ten remove disjoint balanceable pairs until none remains or three have been found. Three give six positions. After zero removals use conclusion 3, after one use conclusion 2 on the remaining eight and add the removed pair. After two use conclusion 2 on the remaining six. Either they suffice themselves or a four-subset works together with one removed pair. For every larger even length remove one balanceable pair and apply induction. This leaves exactly four erasures.

Together the upper and lower bounds settle all budgets. The local sign enumeration never grows with the length. The same proof applies to any collection of decision graphs with six pairwise disjoint vertex covers of available graphs and a six-element set of laws inducing an edge in every graph. A new measurement geometry can therefore predict the entire price curve by checking two finite certificates. Conversely a proposed cheaper physical calendar must break at least one lower-bound hypothesis, for instance by allowing a new choice with no conflict on the six laws above. Changing just the names of the damaged probes cannot help.
