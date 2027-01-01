# Two dates for a quoted price and a paid next move

[Forecast](sixtyone/choices.md) · [The old two-route experiment](campaign60_choicesgates.md) · [Code](sixtyone/choicesquotes.py) · [All labelled responses, plans and prices](../artifacts/campaign61/choicesquotes.json)

On the $10\to00\to01$ and $10\to11\to01$ routes through the two signed orders of word 506, **either interior date can be omitted separately but the two cannot be omitted together** when the receiver needs to use the incoming bit and the deadline permits both. Imposing the first actual board opening between the dates separates these two single deletions. The distinction can be sharpened further by choosing one of the four physical scripts directly. In the largest experiment two purchase records available together cost five private slots, whereas reading them successively requires eight.

## Fixed and chosen orders

The checker retimes and validates the signed ledger of all four scripts at each of the nine spans, holding to the 31-place guard. At completed counts 57 and 85 the two swap flags $a,b$ appear in inventory. At those dates fixed progress is five. The single debt is 2672185 at flag zero and 3276857 at flag one. Elsewhere the full holdings agree. The two next occurrences, requiring no inference of a global script from its final bill, are

| Flags | Following 57 | Following 85 | Bill |
|---|---:|---:|---|
|00|97|121|$p$|
|01|97|116|$p+1$|
|10|92|121|$p+1$|
|11|92|116|$p+1$|

The nine base prices are $163,163,160,159,159,146,146,141,139$. Restricting the observation to 00 versus 11 gives two identical bits. If the sender already controls this route, reading the two flags is redundant for price. For a submitted, independent order with no deadline until both readings could have arrived, either one suffices to audit the route. Losing both doubles the complete private alphabet. But for the actual successor of 57 the later record cannot help.

Now allow all four submitted scripts, retaining both successors as outputs. The two readings are independent. If at most one is erased and the date of the survivor is given, sending their XOR permits recovery by the end, and one extra bit is necessary. For an immediate act at 57, if that reading is missing then **that first bit itself** must already be known. A one-bit code fixed before the erasure cannot also tolerate loss at 85. Its first duty would force its two classes to be exactly the two values of $a$. Hence four messages are necessary for the two successive acts with an unknown erasure, even though two suffice at the end. Three would leave one pair of indistinguishable histories, which must differ in at least one of the two flags and can be tested by erasing the corresponding date. If only a single reading survives and its time is never disclosed, even an end audit needs three messages. Both mixed orders may show either value, with 00 and 11 the only pair with disjoint possible responses. All of these counts concern audit, with an independent submitted demand, and no free access to the script text.

## A staged choice with a private priority

Couple a **selected** script to [each of the 28 boards](campaign60_choicesgates.md#can-one-paid-bit-release-the-same-first-batch) as a separate channel. The receiver needs the private priority's answer tuple on a deadline cell and one actual opening serving all its deadlines. The cell is selected before priority, the exact deadline follows opening. Every submitted tuple has a real batch history. The scripts do not perform those merges. Hold scratch before freeing inputs, mandatory continuation and the occurred and live questions fixed.

For each eligible deadline cell let $m$ count the tuple restrictions. Join two if they admit some common opening over the entire cell. Let $\nu$ be a maximum matching and $p'=m-\nu$. The old late-bit price $p'$ counts the fewest pairs and singles needed if the opening must be taken before a lone bit arrives. The new **staged** price, with 57 before opening and 85 before the second action, is
\[
                        \left\lceil p'/2\right\rceil.
\]
At a given private slot and fixed first bit at most two restrictions can be named. Both must share an opening. Thus all the slot halves together form a cover by pairs and singles. Assign each restriction to just one half and remove redundant entries to obtain a matching. Conversely pack a maximum matching and the resulting singles two groups per slot. Each half takes its specified common opening. The second bit then chooses a real continuation at the disclosed deadline. With both bits before opening the price is instead $\lceil m/4\rceil$. With loss of either bit the only possible pairs must differ in **both** coordinates, and they must share an opening because the first bit could be lost. Using 00 and 11 attains $p'$.

For any minimum slot assignment each occupied slot can use 00 once at most. It can always be assigned exactly once, by exchanging its two first-bit branches and the choices inside a branch. Thus $s$ slots among $m$ restrictions require $m-s$ high quotes to demonstrate each answer once, with separate physical runs. First minimize slot count over the 255 possible cells and disjoint partitions, then minimize this high count. The checker reads the LX priority populations, validates the assignments against all stored physical paths on each labelled board and retains matching certificates, individual continuations and the exact slot totals by cell.

| Boards | Width | No reading | Only 57 | Only 85 or tolerate either loss | Both early | Staged |
|---|---:|---:|---:|---:|---:|---:|
|25 ordinary|all|6|3|6|3|3|
|24 and 27|1|15|8|11|4|6|
|24 and 27|2 or more|16|9|13|5|8|
|28|1|5|3|5|2|3|
|28|2 or more|7|4|7|3|4|

For example on 24 at width two, the minimizing cells are $04,15,23,67$. The staged instruction needs eight high quotes, compared to eleven if both observations are early and three under one erasure. On the last physical script these three totals are $16\cdot139+8=2232$, $2235$ and $2227$ respectively. No frequency model is assumed. The extra surcharge pays for a smaller private alphabet only when the high route is legal.

## A return to 538

For a single shortest imbalance at each paid anchor, require two inspections with either one allowed to be lost. On all 34 actual [signed returns](campaign60_choicesstock.md#measuring-a-repayment-once), each single inspection must already work. Exactly the six pairs drawn from times $3,4,6,7$ qualify. Each can be implemented by the corresponding single-address bit at either known surviving time. Last possible first inspection is therefore six. Removing the time labels again matters. Reversing the loop reflects the tested stock and exchanges the required correction. Thus buying the two **reflected** alternatives at four and six, with just an unnamed survivor, loses this decision, whereas 00 and 11 on 506 still give disjoint unnamed responses.
