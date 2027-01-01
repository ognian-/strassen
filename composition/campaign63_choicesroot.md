# Every negative root rules out sixteen on the second shape

[Prediction](campaign63_choicesforecast.md) · [Unrestricted test](sixtythree/choicesroot.py) · [Counts per root](../artifacts/campaign63/choicesroot.json) · [Earlier experiment on the same negative prefixes](sixtythree/choicesdepth.py) · [Prefix counts](../artifacts/campaign63/choicesdepth.json) · [Tests](../test_composition63_choices.py)

**The exposed width-two price on $(3,3,2)$ is exactly 17.** As in [LXI](campaign61_choicesfour.md) add the common two-bit header tariff separately. Six early replacements fail, as do unlimited changes to the interrogation. This closes the second 16–17 interval. On $(4,2,2)$ the [fifth replacement](campaign62_choicesfive.md) genuinely attains 16.

## A necessary game that forgets the spent deadlines

Retain every equality probe on the eight physical positions, the 280 actual clients and their full sets of acceptable decisions. Each such equality is a binary question. The six diagonals dominate all other choices by containment of accepting clients, checked on the actual lists by [the instance calculation](fiftysix/_datescope.py). Each of the six has a singleton obligation.

After a truthful interrogation any payload length must still tolerate a one-bit flip in the header. Two different truthful lengths would need disjoint radius-one neighborhoods on two bits. Thus all truthful histories require the same length, even when their decision sets overlap. Six distinct forced actions require protected words at distance three, independently of the interrogation. A length of five could fit at most $\lfloor 32/6\rfloor=5$ by disjoint balls, so length at least six is required. A bill of sixteen therefore allows at most **ten truthful questions**. Keep this deadline and immediately accept any situation no longer reachable without error. This gives away every spent-only continuation and all its costs.

At a node write $X$ for all possible clients and $U$ for the still truthful ones. An answer side $Y$ replaces them by
\[
             ((X\cap Y)\cup U,\ U\cap Y).
\]
Stop successfully if $U$ is empty or $X$ has a common permitted action. Otherwise try every question and require success on **both** replies. A question constant on $X$ may be skipped since its truthful continuation preserves both sets. With $t>0$ truthful questions left a necessary bound is at most $2^{t-1}$ distinct singleton obligations within $U$. Immediately before the final question both answers keep every then-truthful client possible. At least one answer is truthful, so its decision is common to all these clients. Pruning the last level therefore gives an ordinary depth-$t-1$ tree on $U$.

## Twenty-eight last questions in one pass

Number question bits from zero. For each permitted action $a$ common to $U$, let $B_a$ be the clients in $X$ rejecting it. An answer zero guarantees that action precisely at questions on which all of $B_a$ answer one. Mark those question bits by ANDing their words. Mark the answer-one options by ANDing the complementary words. Union each mask over actions. Also mark a reply when it spends the lie for every remaining client, by applying the corresponding AND to $U$ itself. Intersect the two masks to obtain all successful last questions. This handles clients with multiple possible outputs without committing prematurely. One level earlier each proposed question is tested on its two successor masks.

Before this reduction, a direct exploratory search with full spent subtrees on the old root was stopped after about 21 CPU seconds. A smaller masked [trial](../artifacts/campaign63/choicesdepth.json) ruled out **every** intervention after the old first two negative answers, improving the old fixed-prefix cutoff from five to two, but hit 2.4 million calls on the first alone. All such interruptions are superseded for the lower bound by the following completed test.

Sort the multiset of replies encountered so far. The two populations are determined exactly by it. A client's distance from those replies is the number of discrepancies on the queried positions, counting repetitions, independent of order. Distances zero and at most one give $U,X$. Consequently a shared failure cache across all first questions is sound. Each symbol $2j+b+1$ fits in six bits. Store the complete sorted key and use a direct address table with $2^{25}$ slots. A collision replaces a previous entry only after a failed test, with **exact key equality** required for a hit. Try the larger truthful child first. The recursion still permits different questions at every history.

For every first question the negative child has $|X|=280,|U|=210$. **All 28 fail** with nine truthful questions remaining. The exhaustive test used 30,797,283 visits, below the 55 million guard. In particular there is no need to test any positive root to conclude failure. At seventeen, the earlier [3,413-node tree](../artifacts/campaign58/choicesprefix.json) has six protected bits and three spent bits. The tests replay it and the successful sixteen tree on the other shape against every single error and stopping boundary.

## The transfer

The failed first replies depend on a calibrated population of true possibilities. Their **multiset**, including each repeated equality, suffices to share a failure certificate across different histories. A budget for retaining the installed tree would additionally depend on the old node reached. Returning this quotient to [posted names](campaign63_choicescal.md), multiplicities also suffice for the three names at the measured tariffs. Merely retaining the set there can cost a quarter unit. Conversely, try a future query in which the fee for a second use of an equality is charged separately. The same multiset still computes the credit, while a purported merge using $X,U$ alone needs to reconstruct those multiplicities or supply a counterexample.
