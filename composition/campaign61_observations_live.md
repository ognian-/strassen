# Any number of independent local gates still has degree four

[Experiments](campaign61_observations.md) · [Local and shared-list forecasts](sixtyone/observations.md#joint-access-at-different-addresses) · [Verifier](sixtyone/observations_live.py) · [Two-gate receipts and cones](../artifacts/campaign61/observations_live.json)

In the three-credit installation use independently enabled live gates at distinct addresses. A live gate sees its actual incoming packet list and, when enabled, either skips or selects a legal connected flip by a fixed rule on that list. Ordinary offer axes require the unchanged original list when active. All settings of all axes must execute. Use the same deterministic colouring, reach graph and paid overlap as in [LX](campaign60_observations_live.md).

**The sharp degree is four even with arbitrarily many such live gates.** In particular no pair of these local gates can realize a fifth contrast. An enabled controller can change a future list. In this experiment it can only send *new* behaviour beyond the fixed-offer model to terminal splits.

### The eight long cones

Use the [LVI scope diagram](campaign56_jointread.md#upper-certificate) with input support $d$ and descendant count $c$ including self. Every nonterminal with $d>0$ has $d\le3$. For $c=2$ only a sink follows it. The entire outstanding case consists of eight rows with $(d,s,c)=(1,2,4)$ among the 35,805 local split records. All are in the same source component with names 10854,11319,11754. Reconstruct the local graph at all eight markings. Every such split has state $(5461,1,5460,5121)$ with tag 10854 if selected and pooled tag otherwise. Its three destinations, each with the same tag, are
$$
     (4369,1,4368,4097),\quad(1285,1,1284,1025),\quad(85,1,84,1).
$$
**All three are terminal.** The stored certificate also names the eight input offers and three gate offers at each marking. These input offers form just one axis. The replay uses the recorded graph inspection and compares the totals against the old complete census. To repeat the separate cold calculation including rebuilding the catalogue, use
`python -B -c 'from composition.sixtyone.observations_live import cold; cold()'`.
The cold reconstruction was done once, with the direct graph and scope routine. The paired panel runs reuse its eight receipts.

### Why there is no cascade

Replace every live gate at a nonterminal site of positive support by skip, and every live gate at a nonterminal site of zero support by its script on the original list. A sink has no legal proper flip and charges zero, by the [terminal proof](campaign60_observations_live.md#what-a-sink-can-do).

These replacements give an ordinary legal cube. In topological order every nonterminal incoming list is the actual one. The positive-support replacements can affect only terminal successors. A zero-support list in the resulting ordinary diagram is the original one, so its replacement agrees whenever reached. Any active ordinary contract is therefore legal by the original hypothesis. This induction needs support only at *legal prefixes*, where the diagram computes the real list. Every charge of a sink stays zero even if its list changes.

The replacement cube has degree at most three by [LIV](campaign54_patchclosure.md). To restore positive-support live gates add the individual local cost differences. Each is a function of its own enable and at most three ordinary axes. None needs another such enable. The sum has degree at most four, with no mixed term between two positive-support enables. LIV applies also to the zero-support gates which choose skip, by dropping the unused variables.

### Two enabled sites with their own lists

Use the exact [LV controllers](campaign55_contingent.md) at offers 862 and 984 in separate experiments. For the other gate use the later disjoint suffix at 878,888 or 1050,1062 respectively, with its two paid scripts and skip. The stored offer pairs in the archive specify the physical choice. Keep width 44,931, the same billed execution on the eight earlier settings, and both settings of the first enable. The suffix has one fixed incoming list by disjointness. The earlier gate sees eight lists. Group by these observations before choosing scripts.

With either original paid suffix or skip, the earlier fourth contrast stays at magnitude one and the fifth vanishes. Thus equality holds even in a two-site example with both gates active. If both lists are available to the later gate, the maximum contrast between its enable and the first three ordinary controls becomes four times the spread of its three script prices. Indeed send the parity of the first list index, identified by its setting. Use the high price on odd settings, low on even. The first enable is absent from both observed lists. Disclosure of that enable as well would change the experiment. No change of the later choice with the earlier setting is legal in the independent tariff.

### Return to the price of retaining a list

Separately run two independent copies using the two different LV instruments, six ordinary edits and two independent enables. Retain the full menu at the later site. Under the local rules the total is still degree four. Giving the later gate **one bit from the earlier list** gives degree seven. Send parity of the first three edits. The later gate knows its own three from its own list. Among all scripts and skip choose the largest bill on even total parity and the smallest on odd. The coefficient on the six edits and its own enable is then
$$
                 4\sum_{j=0}^7 (\max B_j-\min B_j),
$$
with $B_j$ the physical bill menu on the later copy at its setting $j$. For each of its eight lists exactly four histories of each parity attain the independent extrema. This proves sharpness for this coefficient even with both entire lists available. The program evaluates all 256 settings in both orders. The seventh contrast is a result for a communicated bit between two copies. It illustrates the same distinction as [sharing a polynomial purchase](campaign61_observations_digits.md). In one direction the later list can replace three disclosed settings. In the other, these gates show when even preserving a single parity of an earlier list raises the degree charged to a subsequent decision.
