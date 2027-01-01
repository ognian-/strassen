# Four arbitrary changes still miss the truthful limit

[Question](sixtyone/choices.md) · [Code](sixtyone/choicesfour.py) · [Capped run](../artifacts/campaign61/choicesfour.json) · [Final branch](sixtyone/choiceslast.cpp) · [Its check](../artifacts/campaign61/choiceslast.json)

At bill 16 exclusive of the common header tariff, keep exposed width two, the installed tree and answer addresses in [the two address games](campaign60_choicescomparisons.md#a-compulsory-fourth-early-change). The honest deadlines are 9 and 10 on shapes $(4,2,2)$ and $(3,3,2)$. **Every successful installation would have to change at least five earlier questions on some path.** Even allowing four scattered replacements before two completely free final levels, every negative first reply fails for every first question. This strengthens the earlier compulsory four. It leaves 16–17 for unrestricted redesign.

Here are the exact relaxations. At a node $X$ contains the possible clients, $U\subseteq X$ those who could be honest. For a side $Y$ the successor is
\[
                 ((X\cap Y)\cup U,U\cap Y).
\]
Stop whenever any action works on all of $X$, using each client's complete acceptable set. Also accept every spent-only population immediately, even when it would miss its deadline. At more than two remaining levels accept any old leaf. Otherwise try all 28 questions, each retaining the old child addresses, and require both new sides to succeed. Deduct a replacement on **each** child exactly when the question differs at the current address. At two remaining levels choose questions freely, still requiring a solution on both sides. With one level left an action has to work on all of $U$ since both successors retain those clients and at least one successor has an honest client. Thus with two levels left three actions individually forced by honest clients already imply failure. Apply both cuts and check actual accepting actions on every final side still containing an honest client.

The [same recursion](sixty/choicesedits.cpp) with the added credit gives

| Shape | First questions fully tested | Visits | Calls at two remaining | Successful negative sides |
|---|---:|---:|---:|---:|
| $(4,2,2)$ | 28 | 31,752,303 | 19,572,089 | 0 |
| $(3,3,2)$ | 27 | 80,000,001 | 43,939,915 | 0 |
| $(3,3,2)$, last negative alone | 1 | 1,422,762 | 705,130 | 0 |

The second row hit the visit cap. The [separate run](sixtyone/choiceslast.py) addresses the last negative directly, with 210 honest clients and three edits left after replacing the root by question 27. It completed under its own ten-million limit. No missing positive side is needed for this exclusion. On the first shape **all** the positive sides now pass this relaxation. A tally of individual successes hides the obstruction at the opposite reply.

All ten [feasible earlier trees](../artifacts/campaign58/choicesprefix.json) pass the actual codebook replay again, including spent deadlines. On the first shape three attain 17 and four attain 18, on the second three attain 17. A fifth edit would require a separate calculation. A stronger next test is to allow every replacement in a short prefix, price the required simultaneous repairs below it, and compare the result with a policy that may discard its installed addresses entirely. Return the first shared failing prefix to the [bill extension problem](campaign61_choicesboxes.md) as a candidate single path of incompatible obligations, retaining each game's own legality tests.
