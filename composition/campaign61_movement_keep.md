# The price of retaining a marked continuation

[Movement](campaign61_movement.md) · [Predictions](sixtyone/movement.md) · [Code](sixtyone/movement_keep.py) · [Measurements](../artifacts/campaign61/movement_keep.json) · [Independent replay](../test_composition61_movement_keep.py)

On the [four marked 202-crossing knots](campaign60_movement_phase.md), keeping one suffix installed changes both the best price and the role of feedback. At 13, with a fresh hidden gain on every exposure, the best fixed reading count under damage can require **ten installed crossings**. Retain the same geometric path but allow appending more crossings once. The price falls to **six**. Feedback needs only **four**. On the [eight-link apparatus](campaign59_jacobi.md#the-held-out-eight-link-return) at 17, even the *order* of the two allowed inputs changes the optimum under errors.

Throughout this chapter let $e$ be the number of arbitrary wrong answers, $r$ the number of flagged erasures and $d=2e+r+1$. The controller can force precisely the binary information of exponent zero. In fact every nonzero exponent can be independently rescaled to one. Upper bounds use only the bit. Lower bounds choose that rescaling before simulating errors. Require the exact reported residue or strict disk radius below $\sin(\pi/p)$ at unit amplitude. A bounded number of gain changes gives another problem. At four changes, [the adaptive depth nineteen](campaign61_movement_nineteen.md) uses the extra information on the *unmodified* knots.

## At 13 a missing partition costs four crossings

A fixed list on four objects needs pair distance $d$. At most four pairs are separated per binary query, so the optimum is at least $N=\lceil3d/2\rceil$. With the three balanced partitions $P,Q,R$ take each of $P,Q$ exactly $\lceil d/2\rceil$ times and $R$ exactly $\lfloor d/2\rfloor$ times. Every pair differs in two partition types. If $R$ is missing, its four cross pairs need at least $4d$ total hits. Every remaining test hits at most two of them, including any singleton. Thus two available balanced partitions cost **exactly $2d$**. With only the four singletons the price is $4\lceil d/2\rceil-[d\text{ odd}]$ by sorting their repetition counts and bounding the two smallest.

Keep the [original crossing convention](campaign60_movement_phase.md#the-return-from-17). Lowercase letters are positive, capitals negative. Each suffix is common to all four histories. Direction $j<13$ means $(j,1)$, direction 13 means $(1,0)$. Encoded as a bit mask on the four words, the zero set is as follows.

| Suffix | Direction | Mask | Partition |
|---|---:|---:|---|
| AAAA | 3 | 6 | $P$ |
| AAAA | 5 | 3 | $Q$ |
| AbbA | 11 | 5 | $R$ |
| AAAABB | 9 | 10 | $R$ |
| bbbAAAAbbb | 3, 1, 9 | 6, 12, 10 | $P,Q,R$ |

All exposures keep knot closure and regularity. Directions can change freely on an installed word. Initially the suffix is empty. Installing a fresh word costs its written length once. In the extension variant only the appended letters are paid. Closure and regularity are required at every *exposure*.

| Physical permission | Least crossings to attain $N$, $d≥2$ |
|---|---:|
| Single installed suffix | 10 |
| One full replacement allowed | 8 |
| One irreversible extension allowed | 6 |

Here is a finite lower certificate for every length. Track the suffix matrix modulo 26. This retains both the endpoint action modulo two and eigenline testing modulo thirteen. Odd product trace is exactly the three-cycle test since the two elements of order three in $\mathrm{SL}_2(\mathbb F_2)$ are precisely the odd-trace elements. Exclude trace two modulo thirteen on any of the four products. For product $(a,b;c,f)$, the exponent vanishes exactly when

$$
 c u^2+(f-a)uv-bv^2=0\pmod {13}.
$$

Breadth first traversal on both generators and their inverses closes at 13,104 states. Exactly 1,578 survive the tests. They have 72 different menus after erasing constants and identifying complementary cuts. The first menu with any balanced cut and the first with two both occur at four letters. The first with all three occurs at ten. Thus achieving $N$ for $d≥2$ needs ten crossings at once, or two separately paid balanced installations, or a balanced installation and at least two more crossings by parity. The table gives matching words. For $d=1$ all three prices reduce to four.

**The latest extension** from AAAA to AAAABB is also priced. At most $2N+2t$ hits are possible on the four cross pairs of $R$ if only the last $t$ readings can access $R$. Hence $t≥2d-N=\lfloor d/2\rfloor$, attained by the displayed counts. This time a missing direction fixes the last admissible replacement date.

### One installation under feedback

Two balanced cuts suffice at all lie budgets. Ask $P$ until a side has been reported $e+1$ times. If there were $k$ opposite replies the two survivors have at most $e-k$ lies left. Use $Q$ for at most $2(e-k)+1$ more probes. Repeat flagged questions. Total depth is at most $3e+2+r$. Restricting to three candidates gives the [matching majority lower bound](campaign60_movement_phase.md#exact-payment-with-an-independently-installed-suffix-each-time). Using only singletons requires $4e+3+r$ by the same four-candidate count. A single aa installation provides all four such tests. With no balanced test below four crossings this gives a sharp two-point tradeoff. Extra switches are unnecessary. This corrects the prediction that some lie budgets would still force a second installation under feedback.

## At 17 the first input must sometimes come first

Let $j$ be the unknown offset of the zero on input one, called $A$. Call the other input $B$. Evaluate all 32 rows at both travel senses and all cuts. Their zero supports reduce to

$$
 F_j:\ \{A_j\},\qquad R_{j,\pm}:\ \{A_j,B_{j\pm1}\},
 \qquad j\in\mathbb Z/8.
$$

There are 24 distinct binary profiles. The two travel senses in $F_j$ coincide forever in this experiment. If the gain is actually supplied, $A_{j+1}$ distinguishes them by 8 versus 10. Thus a synchronized nonzero reference used after identification has a concrete residual task. With both senses hidden, a missing calibration is a genuine obstruction even with no statistical noise. At 17 [four concealed changes](campaign60_movement_phase.md#exactly-when-switching-is-as-bad-as-free-rescaling) already force the same prices for the clean *individual* label and locator tasks. No such saturation assertion is used for joint service or damage.

| Task | Fixed | Feedback |
|---|---:|---:|
| Location $j$ | $4d+3[d\text{ odd}]$ | $8e+7+r$ |
| Label $F$ or $R$ | $8d$ | $8e+8+r$ |
| Both | $12d+3[d\text{ odd}]$ | $8e+9+r$ |
| Both with only $B$ then $A$ allowed | Same fixed | $16e+15+r$ |
| Label with $B$ alone | $8d$ | $9e+8+r$ |

Fixed lists require the ordinary eight singleton distances on $F_j$ for location. Comparing $F_j$ with each of $R_{j,\pm}$ forces $d$ copies of **every** $B$ column for the label. Together these counts suffice, even distinguishing the two reverse senses. For feedback erase the first $r$ to get the lower bounds and repeat a flagged query to attain the same charge. Below omit erasures.

### Balancing the location credits

Keep a positive token count $x_i$ for each possible location, initially $e+1$. Give it one token less whenever an $A$ reading contradicts that location, deleting it at zero. Query a location with greatest count. A negative answer removes one token, a positive removes $k-1$ when $k$ locations are live. The sum of tokens proves an upper of $8e+7$ for location. Against the forward family every $B$ response can be made negative for free. While multiple locations remain an adversary answers negatively to $A$, removing just one token. With two locations and counts $x,y$ it can force another $x+y-1$ questions by keeping both live until the last. This proves sharpness.

For both tasks the forward adversary forces at least two additional $B$ probes. On its final forward history the neighboring reverse alternatives can each incur exactly the same lies on $A$. Both neighboring $B$ sites must be inspected. For an upper bound, once location $j$ alone survives with $x$ tokens, resolve $F_j,R_{j,-},R_{j,+}$ by singleton tests on the latter two. At most $3x-1$ more readings suffice by the same token accounting. The total is bounded by

$$
 8(e+1)+2x-1-\sum_{\text{positive }A}(k-2).
$$

Before the first deletion every positive reading saves six. A negative on a greatest count never increases the spread above the larger of one and its previous value. A positive increases it by at most one. If the first deletion comes from a negative, all counts were one. Otherwise, through the deletion let there have been $h$ positives. The new spread **including zero** is at most $h+1$, so $x≤h+1$ as well. These savings pay for $2x-2$. The total is at most $8e+9$, even identifying the reverse sense when present. This algorithm changes input at most once.

For just the label, run $e$ balanced rounds on $A$ as long as all answers are negative. If they all are, all locations have exhausted their lies. Inspect all eight $B$ sites once. If a positive comes first, there was a positive before or at the first deletion. Its saving makes the preceding bound strict. Conversely, on an all-negative history with counts of probes $a_i,b_i$, if the total is smaller than $8(e+1)$ there is some $i$ with $a_i+b_{i+1}≤e$. Both $F_i$ and $R_{i,+}$ can explain that same history. This proves the matching lower.

### When the switch itself is expensive

Using only $B$, count negatives at each site until $e+1$, stopping early at $e+1$ positives in total. Work through one site at a time. This costs at most $9e+8$. For a lower bound answer negatively until all but one site have at least $e+1$ negatives and the last site has $e$. This takes at least $8e+7$ replies. Now answer truthfully for a reverse word whose second zero is at that last site. Another $e$ replies can still fit a forward word.

If required to use $B$ before $A$ for both tasks, on the all-negative $B$ prefix **any** surviving reverse history can still mimic a forward word at the same $j$ on all future $A$ probes. One cannot switch until spending at least $8(e+1)$ there. Then a forward location still costs $8e+7$. Conversely use the same sequential $B$ rule. If all sites are excluded, every observed positive has spent a lie. Debit those before finding the forward location. If $e+1$ positives arrived, only the current $B$ site can be the second zero. Every earlier site was eliminated and every possible site must account for at least one positive. Distinguish the two neighboring locations by at most $2e+1$ probes on $A$. The latter branch costs at most $11e+9$, establishing the stated worst cost.

For the label, allow either input at first, and one replacement for $τ≥0$. Then the optimal total is exactly

$$
 8e+8+r+\min(τ,e).
$$

Starting on $A$ needs the replacement, since every location is common to both labels. Starting on $B$ cannot improve on staying there. Until the label is known, at least one reverse word and the forward word of its location remain, with identical future $A$ answers. Both prices are attained. Thus a price bit $τ≤e$ suffices **before** the first choice. If $τ$ could be anywhere in $[0,L]$ and the bit arrives after that choice, minimum worst additive regret is $\min(e,\max(0,L-e))$. This holds even with immediate full price disclosure after that choice, under deterministic scripts. This sharp first-choice deadline contrasts with [the twenty-fourth reply](campaign61_movement_tariff.md).

### What the controls retain

The no-change four-lie obstruction at 13 retains **both** starting orders $(4,11)$ and $(11,4)$, with 803 stored states on each [old test](campaign60_movement_phase.md#why-the-fourth-lie-is-different). The two gain-17 locator bounds here include all cuts, signs and senses. The separate [signed meridian control](campaign60_movement_phase.md#gated-commutators-and-the-sign-that-survives) keeps opposite ordered readings on 48 assignments. Exchanging by $YX$ changes all 48 ordered signatures but none of the unordered ones, while the commutator changes both. Fourth powers erase even these distinctions. The elementary braid relation on the generators is distinct from composition of their squares. The computation checks the physical incidence identities, all fixed distances through four lies and two erasures, and the balance recursion through twelve lies. Tests play the actual 32 histories with one arbitrary lie. These are marked, framed measurements. No invariance under arbitrary presentation change is inferred.

The useful return to a calibrated receiver is to price **when** to spend its reference. Here the locator reduces uncertainty before one switch. At the final forward ambiguity a single calibrated offset suffices, yet arbitrarily many independent uncalibrated readings on any offsets still fail. In reverse, if one reference can be erased before a label decision, compare a second protected pilot with buying the six-crossing extension once at 13. Retain the acquisition order and allow erasure of the pilot itself.
