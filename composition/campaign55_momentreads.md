# LV · A decision on one word can cost as much to read as the word

[Fixed physical switches](campaign54_sender.md) · [Predeclared comparison](fiftyfive/observer_protocol.md) · [Pole tariff](campaign54_polebits.md) · [Exact trees](fiftyfive/momentreads.py) · [Archive](../artifacts/campaign55/momentreads.json) · [Independent tiny trees](../test_composition55_momentreads.py)

The sender has an eleven-bit scheduled word $W$ from the twenty six-bit messages of weight three. Any two positions can go missing at delivery. The receiver knows the nine remaining bits. Use **A** = 01133454430 with pairs $(0,3),(1,2),(4,5)$ and **B** = 01022313324 with $(0,1),(2,3),(4,5)$. For the signed matching trade $z$ take the three prior weights $2,2+z,2-z$, normalized by forty. All have full support and the same pair marginals. A uses the [three literal books at period 20](../artifacts/campaign54/shortclasses.json). B uses the common four ternary digits, period 81, with a proper long-tail colouring at each selected short class. The checker verifies every possible receipt on both schedules. The three symbols denote prefix words 0, 10, 11.

**Which book** and **which symbol in that book** are different questions. With a known shift away from the neutral law, one public bit can announce the sign for a batch. Without the shift promise, two fixed bits suffice for three regimes. Even observing $W$ exactly cannot announce its prior without error. The same word can occur under either sign and the required symbols can differ. The announced sign lets the sender use the matching book, with mean supplement $58/40$ on A or $60/40$ on B. The midpoint optima are $60/40$ and $64/40$. These rates come from LIV. The fixed neutral B book used here costs $61/40$ or $67/40$ on the two shifted laws. Its **average** over signs gives the midpoint. The next comparison prices the computation of these particular symbols.

## Buying digits instead of whole moments

Use the adaptive tariff from the pole experiment. Subtract the public minimum on the twenty words and divide by the least power of two strictly exceeding the span. Buy the binary digits of each display in order from the high end. Every digit costs one, including implied digits and later visits to the same register. The tree is public. Readings are noiseless here. A literal reread of the same bit costs one and adds no information. Protection of a receipt sensor is a separate task.

The moment menu is fixed across all three priors. The first eight registers T are $\binom Wj\bmod3$ at $j=1,3,5,9,27,81,243,729$. This includes the [first population witness of order five](campaign54_sender.md#the-first-visible-moment-fails-as-an-individual-encoder) on B. Add five integer readings $\binom Wj$ at orders 1 through 5, then the positional readings $F^{[j]}(1)$ at orders 0 through 5, for the unsigned control. Here $F(2)=W$ with the binary coefficients of the scheduled word. Finally add $F^{[j]}(-1)$ at the same orders to complete the 25 registers. Signed display bounds, including negative minima, are in the archive.

For each task minimize worst bill, then prior-weighted sum of path lengths, then the number of question nodes. Rank means reconstruct $W$. Joint means report the tuple of symbols for all three books, allowing the prior to be announced later. Both use neutral weights. The last columns refer to the full menu.

| Schedule and task | Direct fixed bits | T fixed / adaptive | Unsigned fixed / adaptive | Full fixed / adaptive | Mean × 40 | Tree bits |
| --- | ---: | --- | --- | --- | ---: | ---: |
| A rank | 5 | 8 / 5 | 6 / 5 | 6 / 5 | 176 | 234 |
| A neutral | 2 | 7 / 5 | 6 / 4 | 5 / 4 | 126 | 75 |
| A positive | 2 | 7 / 5 | 5 / 4 | 5 / 4 | 137 | 93 |
| A negative | 2 | 7 / 5 | 4 / 4 | 4 / 4 | 124 | 66 |
| A joint | 3 | 7 / 5 | 6 / 5 | 6 / 5 | 156 | 134 |
| B rank | 5 | 7 / 5 | 6 / 5 | 6 / 5 | 176 | 234 |
| B neutral | 2 | 7 / 5 | 5 / 4 | 5 / 4 | 130 | 75 |
| B positive | 2 | 6 / 4 | 5 / 4 | 5 / 4 | 131 | 84 |
| B negative | 2 | 6 / 4 | 5 / 4 | 5 / 4 | 139 | 93 |
| B joint | 4 | 7 / 5 | 6 / 5 | 6 / 5 | 160 | 170 |

The joint tasks have eight and ten possible values. They take exactly as many adaptive worst-case bits as rank on every menu. Announcing the prior before reading buys one bit on the full menu, exactly the price of a single-word sign message. With an announced batch of many words, the one bit is paid once. A single whole T register can use two bits. On the full menu the saving is smaller than that unit as forecast, although the fixed A negative case saves two. For rank, the 20-leaf information bound gives five worst bits and the optimal uniform binary tree gives $12\cdot4+8\cdot5=88$ in total, attained on the full menu.

The signed reading $F^{[1]}(-1)$ alone distinguishes the neutral A symbols at five bits over its range $[-14,9]$. It supplies the root of the faster four-bit tree. Removing the negative evaluation raises the best fixed bill to six and the minimum adaptive weighted sum at depth four to 156. On B the first question for the neutral book is T at order one. One branch immediately buys **another** bit of the same register. Changing pricing to one payment per distinct instrument would miss that cost.

## Exact minimization and checks

* A fixed plan must separate every pair with different requested labels. For each register prefix form the mask of separated pairs at price equal to the prefix length. At a given total budget choose one outstanding pair and try every affordable mask covering it. Memoize on outstanding pairs and remaining budget. Paying for two prefixes of one register is dominated by keeping the longer alone. The least feasible budget therefore also gives an actual plan.
* An adaptive state consists of the surviving words, depths already paid on each instrument and remaining worst budget. A monochromatic state stops. A branch needing more labels than the binary leaf bound fails immediately. Try each register through its **first varying** unpaid bit. Any constant prefix required for that split is charged in full. An optimal tree can defer other implied purchases until a split on their own instrument. This cannot increase worst depth or weighted cost. If deferral duplicated such a purchase on both children, storage could increase. In that case the purchase may be hoisted back. The reported storage uses the minimizing tree within this deferred form. For every archived winner all displayed jumps have length one on the full menu, so no deferral is needed to run it. Combine the two subproblems and minimize the weighted sum and then size within the form. Run increasing budgets up to the feasible fixed plan.
* A tree with $m$ paid question nodes has $m+1$ answer slots, padding forced steps with arbitrary replies on unreachable branches. Use one flag per vertex, $\lceil\log_2 r\rceil$ bits per register choice from $r$ registers and $t$ bits per terminal answer as in the direct column. The size is $(2+\lceil\log_2 r\rceil+t)m+1+t$. This assumes public scales and answer legends. A literal two-bit indexed table for one book takes 40 bits with the source index available. A tree can cost more to install than the table. No claim is made of optimum program length across encodings.
* Archive entries give label count, [best single, fixed price, purchased list, adaptive depth, weighted sum, question nodes, tree], all twenty path lengths and tree bits. Purchases are [digits, zero-based register]. Tree nodes are [register, paid run, left, right], leaves are indices in sorted label order. Each policy is replayed on all twenty words. Tests compare against individual-bit recursion with no run compression.

The pole experiment contributes an operational test of a population moment on a single record. The return test for a spectral family is to keep the **decision** and the **time of its announcement** separate, compare an early binary choice to a late pair of answers and charge the fitted program. The difference between direct and paid joint prices here rules out predicting that gap just by counting labels.
