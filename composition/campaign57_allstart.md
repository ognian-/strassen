# Paying early saves exactly one edit on 31,881,600 starts

[Prediction](fiftyseven/readcuts.md) · [LVI four-step panel](campaign56_crosscuts.md) · [Last starts](campaign56_lastcuts.md) · [Paired diagrams](fiftyseven/_allstart.cpp) · [Classifier](fiftyseven/allstart.py) · [Prices and compressed index](../artifacts/campaign57/allstart.json) · [Independent replay](../test_composition57_allstart.py)

On program 7, capacity 12, draw 0, allow reserve three **on each side independently**, require a nested pair of optimal schedules at the end and use serial interval edits. The comparison strategy does only zero-excess preparation followed by the four-edit crossing. We now know both exact prices for every one of the 523,560,960 starts in the two opposite classes.

| Start population | Size | Fewer edits with early payment | Still cost 14 | Example LVI last start now costs |
|---|---:|---:|---:|---:|
| 0 | 295,925,760 | 16,329,600 | 4,992 | 14 |
| 1 | 227,635,200 | 15,552,000 | 1,536 | 13 |

**The saving is always zero or one.** Each population has exactly 175,104 starts at which the first difference is five edits against six. Savings occur for every new distance from 5 through 13. Only 6,528 starts still cost fourteen. The archive gives each joint count by the two prices and a direct lookup on the original masks.

## Why the population calculation is exact

Use the LVI full side languages of optimal schedules and schedules within reserve. Reverse from the nested optimal pairs. Because the reserves are separate, reordering a script by side preserves the sequence of intermediate prices on each side and the final schedules. There is no nesting constraint in the middle. Edits are reversible.

Choose an order of the sides. Write $A_i$ for the pairs after up to $i$ reversed edits on the first schedule, with the other one unchanged. Start with all nested optimal pairs. Restrict $A_i$ to an optimum on the first side, obtaining $K_i$. Set
\[
          B_i=K_i\cup \operatorname{step}_2(B_{i-1}),\qquad B_{-1}=\varnothing.
\]
The step admits a stay or one interval edit within reserve. Induction on the number of second-side edits shows that $B_i$ permits exactly the total budget $i$ or less with the first side already optimal. Project onto the two specified opposite groups of optimal starts. Call the resulting languages $D_i$. To price the comparison strategy begin at $P_4=D_4$ and add a single edit on either side at zero excess at each step, keeping the permitted start groups. The [LVI group calculation](campaign56_crosscuts.md) independently gives every $|P_i|$. They agree. Every $P_i$ is contained in $D_i$ and both reach the entire populations by 14.

The diagrams read paired masks at each date. One edit changes two bits over a contiguous interval. While active, the same removed and inserted bits must recur at each date. Once an equal mask follows a change no further difference is possible. Merging coincident branches by set union keeps the result deterministic, so summing the counts of children counts words. The two projection orders agree on every count $|D_i\cap P_j|$ and on the first word of each nonempty $D_i\setminus P_i$. Finite differences on both indices give the archived joint prices. The [test](../test_composition57_allstart.py) recomputes all intersections from the final index.

## What happens at five

In each direction the archived first improvement is attained entirely on side 12. The two traces of excess, including the initial value, are
\[
       (0,3,2,3,3,0),\qquad(0,3,3,2,3,0).
\]
The opposite schedule stays at its optimum. The second application of [the individual shortest search](fiftysix/lastcuts.py) checks all splits of length below five and the first successful split at five, including legal endpoints and prices. The comparison strategy first reaches both starts at six.

## Using the index

The index contains 3,955 internal states plus empty and accepting terminals. Masks in one pair are in 12, 13 order. For example, from the repository root

```python
from composition.fiftyseven.allstart import classifier
from composition.fortyseven.common import past

data = past(57, "allstart")
lookup = classifier(data["table"])
word = data["populations"][1]["early"][0]
assert lookup(word) == (1, 5, 6)
```

The three entries give population, exact freely paid price and exact preparation price. The table covers the declared two populations only. This is a fixed instance with independent reserves. The [six-edit split](campaign57_groups.md) uses a different program and price rule.
