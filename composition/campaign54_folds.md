# Restoring two origins and moving the omission

[Fixed tables](campaign53_decisions.md#five-suffix-steps-defeat-every-single-redirection) · [Transition trials](fiftyfour/redirect.py) · [Cuts and replays](../artifacts/campaign54/redirect.json) · [Origin classification](fiftyfour/fibrecost.py) · [All 512 deletion tests](../artifacts/campaign54/fibrecost.json)

The two-origin obstruction at 248 states has **exact transition price two** with free initializers. On all 512 origins the cost is infinite at 248, even for an arbitrary replacement table. The [249-state theorem of XXXIX](campaign39_proofs.md#a-fixed-machine-with-a-variable-initializer) already implies this global impossibility. Here we determine exactly which origin can be sacrificed instead and when a real state is saved.

A state must answer in all 25 contexts, by a single static answer per context for all arrivals. An origin is one of 512 nine-bit masks. The two positive insertions 2 and 256 come in either order with a shared starting state, then arbitrary further bit insertions. The decoder also applies at the start and between the first two steps. The six old tables merge the pairs $(133,141),(133,165),(140,141),(140,172),(164,165),(164,172)$. Write $(a,b)$ for one pair. LIII's two-origin core is **$(0,b)$**, distinct from the merged pair. The old deletion and destination test was replayed in full. At suffix length four it allows two unchanged starts per table. At five it excludes every single redirection even with free starts for just the core.

## Deleting paths

Count a hit when one of the chosen state and letter entries occurs on the history. Remove every path on first encountering such an entry, but keep the earlier observations. A hitting set must leave no surviving group with empty intersection. This tests the whole intersection even after all pairs pass.

* With the original starts on all 512 origins, the minimum is **two**. Precisely four pairs work per table. Choose one of the two arcs of the initial order $(2,256)$ from the merged state, and one of the two arcs of the other order. For example on the first table use one of $(235,1),(79,8)$ and one of $(235,8),(176,1)$, with zero-based bit indices.
* With initializers free the minimum is **one**. Put $b$ at state zero and delete $(0,1)$, keeping all other starts. Every physical state remains used, but only 127 completed state and mask pairs remain. The machine is missing legal words. Zero deletions are impossible by the global bound below.

For completeness find a conflict with one explicit path per arriving value by closing the graph on pairs of state and value. Any hitting set must meet that path union. After each possible first hit repeat the construction. A further surviving conflict forces the second hit into its own union. Exhaust these pairs and independently replay all successful cuts. This suffices at unbounded suffix length by finiteness of the product graph. Prefix visits count for answers but only completed prefixes launch free suffixes.

## Which absent input saves a state?

Group origins by $z=x\lor258$, giving 128 fibres of four. Distinct fibres cannot share an initial state. On the 8,128 pairs of $z$ values, the shortest separating additional suffix has length 0, 1, 2 or 3 in respectively 5,908, 2,094, 121 and 5 cases. Use both prescribed letters first. These tests are on the actual answer masks.

Within one fibre write the labels in order $z-258,z-256,z-2,z$. Enumerate the fifteen nonempty subsets. Initialize a subset together only when it has a common answer vector now, after adding 2, and after adding 256. Here all additions are bitwise unions. For the lower bound minimize the number of such groups covering that fibre by subset recursion. The counts of fibres needing 1, 2, 3 and 4 groups are 65, 28, 12 and 23. Their sum weighted by group size is 249. The [archived table](../artifacts/campaign39/fold.json) realizes the lower bound and is replayed through closure.

Deleting an origin can save at most one group. There are **128** candidates by initial grouping alone. At equality every host must now carry some remaining initial label. If the absent origin has one prescribed bit it still arrives from the first label after that insertion. Its host must therefore answer on it immediately and after the opposite letter. That host must carry a label of the same fibre since the opposite letter followed by a separating suffix is legal for both. If the absent origin has both prescribed bits it occurs after both insertions, so both next-letter tests apply. Include these additional requirements on one group in the reduced fibre and repeat the recursion. All 93 candidates with at least one prescribed bit fail. This lower test even grants an extra host for the arriving value at price one if necessary.

The remaining **35** are exactly $z-258$ in the three- and four-group fibres. Each is a singleton with no incoming edge in the 249-state construction. Remove any $s$ of these states and their origins. No edge needs redirection. The initial bound is still $249-s$, and it is sharp. In particular removing all 35 leaves 477 origins on 214 states, every one used with all 128 completed masks represented.

## Actual redirections

For each table and each of the 35 eligible omissions, keep every other origin except for the following possible change to $b$.

* Omitting $b$ needs no edit.
* Omitting $a$ leaves $b$ at its old start. Replace that start's two first-letter transitions by the [original private signature](../artifacts/campaign45/menus.json) of $b$.
* Otherwise the omitted singleton frees a host. Start $b$ there and install its two original first-letter transitions. Every other initializer stays put.

In all 210 trials there are 511 origins and all 248 states are occupied. The collector finds 128 completed state and mask pairs, 511 distinct stored arrivals and no empty answer. In the 204 trials keeping $b$, reverting either change also fails the depth-five two-origin check. For example omit 93 in the first table. Move 141 to state 54 and change its destinations on 2 and 256 from 55 and 163 to 83 and 180. The same two changes serve the two-origin core alone. Its restricted reach leaves 117 states unused.

To keep the full population add a new host with those two destinations, initialized only at $b$. The remaining seven columns can be copied from state zero since they are unused at this host. All 512 origins and 249 states then pass closure in each table. This is the distinction between meeting every contradictory path and supplying its replacement.
