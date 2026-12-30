# Mixed-width preview and the cost of isolated nonzero bytes

[Forecast](fiftyseven/zeroruns.md) · [Input model](campaign54_lagproof.md#contract) · [Earlier rates](campaign56_ticking.md#width-control) · [Alignment](fiftyseven/zerofour.py) · [Native recurrence](fiftyseven/_runprice.cpp) · [Variable run lengths](fiftyseven/_runupper.hpp) · [Evidence](../artifacts/campaign57/zerofour.json) · [Checks](../test_composition57_zerofour.py)

Let $R_d(n)$ be minimum worst online body excess with fixed known length $n$, fixed predictor (line or square), $d$ extra visible bytes and no revisions. The comparator knows the same full word. Either party may use any affordable records of widths one, two or four with tags `0`, `10` and `11`. Affordability here means all bytes of the record are already visible. At $d=0$ the online encoder therefore uses singletons. At $d=1$ it may also use pairs. Each action commits immediately and irrevocably. Widths and actions can change at every record. The [finite-state argument](campaign56_ticking.md#even-mixed-widths-and-free-pending-changes-have-rational-rates) gives a limiting $R_d(n)/n$ for each chart.

**A one-byte preview reverses which chart has the smaller worst-case excess.** With no preview the line wins by at least $13/88$ bits per byte. With one byte of preview the square wins by at least $3/40$. These strict comparisons for unrestricted streams follow from disjoint intervals. The individual limits within the intervals remain open.

| Predictor | No preview | One extra byte |
|---|---:|---:|
| Line | $[201/28,29/4]$ | $[147/40,37/10]$ |
| Square | $[651/88,15/2]$ | $[27/8,18/5]$ |

Consequently one extra byte of preview is worth at least $13/88+3/40=49/220$ more per byte on the square than on the line. This ranks **excess against the same chart's own offline comparator**. It makes no claim about which raw encoding is shorter on a given file.

The [conditional change bound](campaign57_pending.md#3-what-one-change-can-be-worth-conditionally) preserves both rankings with any sublinear number of free pending changes. With fee $p$ and asymptotic upper change density $\rho$, the same strict comparisons hold whenever $\rho(11-p)_+<3/40$, even if the revised games lack limits. With arbitrarily many free changes the line still cannot lose at zero preview in the limiting comparison. The first lower bound below for the square then meets the no-change upper bound for the line.

## A restriction on the lengths of records alone

Use blocks $(0,0,0,v_q)$ where $q$ is a predicted label and $v_q$ its value. Update the predictor as if that label had been used. On a cycle of these predictions the offline encoder pays exactly five per four-byte block if started on that cycle. No record can cost less than $5/4$ per byte, so this is optimal. A different incoming state costs at most six extra across the entire word by the usual same-label replay.

Now give the online side the **whole future** gratis but retain the width restriction. Start it in any state of its choice. The old lower bounds from counting zeros were $23/4,9/4$ at delays zero and one. Exact shortest paths with the restricted widths sharpen these lower bounds, in bits per byte.

| Predictor | Width one only | Widths one and two |
|---|---:|---:|
| Line | $57/8$ | $7/2$ |
| Square | $29/4$ | $53/16$ |

For each chart enumerate the prediction cycles on all states reachable by ordinary label updates. There is one cycle of length sixteen on the line and six of length four on the square. For example the second square bound uses the cycle $8,9,8,7$, giving 53 extra bits every 16 bytes. For each cycle carry the last two rows of minimum costs indexed by end state, and the previous input byte. On each new byte append a singleton to the most recent row or a pair to the preceding row when permitted. Minimize at each resulting state. Normalize **both** rows by subtracting the minimum of the newer row. Agreement of complete normalized rows and the last byte after one or more full periods proves repetition with the recorded increment. This accounts for a pair crossing a block boundary. A bounded remainder does not affect the rate.

These four lower bounds continue to hold under **unlimited and free pending changes**, because a change in the mixed grammar can only split a width in the physical parse. See [the bit-level argument](campaign57_pending.md#3-what-one-change-can-be-worth-conditionally). This conclusion concerns actual flushes at every completed byte. A buffer holding multiple completed bytes permits a different experiment.

## Hidden comparator states strengthen all four bounds

Drop the free information. On a lower-bound language of concatenated pieces $(0,0,0,x)$ make the comparator **weaker** by requiring exactly one width-four record per piece. It may still pay for any of the ten actions. The adversary is free to change $x$ on each piece. Now even the decision on which route to take through the zeros has a price. The right to buy a pair across the cut belongs to the online encoder. The legality of such a pair is independent of the preceding labels.

| Chart | Preview | Small alphabet | Revealed | Hidden | Hidden without crossing | Enlarged, hidden with crossing allowed |
|---|---:|---|---:|---:|---:|---:|
| Line | 0 | 7,11,13,17,19,23 | $287/40$ | $287/40$ | same | $201/28$ |
| Square | 0 | 3,5,7,11,23,4,8 | $59/8$ | $133/18$ | same | $651/88$ |
| Line | 1 | 7,11,13,17,19,23 | $147/40$ | $147/40$ | $147/40$ | $147/40$ |
| Square | 1 | 17,19,23 | $27/8$ | $27/8$ | $27/8$ | $27/8$ |

The enlarged alphabet includes every value from zero through 38. The previous restriction to a particular square alphabet misses a real obstruction even at zero preview. In particular $651/88-133/18=7/792$. Revealing the rival changes the smaller square game by $133/18-59/8=1/72$. The four final entries are lower bounds on unrestricted streams. They are exact limiting prices for these restricted problems. All subsequent searches keep the predictor states hidden.

### The vector recurrence

The [input generator](fiftyseven/_runio.py) uses the actual predictor rules. There are 16 states on the line and 24 on the square. Let $A(i,j)$ be the successor from state $i$ after action $j$. For any allowable word of width $w$ with big-endian value $x$ and prediction $q$, the literal costs $\min(w,2)+1+8w$. A positive label costs
\[
   \min(w,2)+6-3[j=q]+2\operatorname{bitlength}(|x-v_j|).
\]
Use the minimum bill by start and end state as a matrix. Successive records compose by min-plus multiplication. Alternatives merge by entrywise minima when the data for the choice are known.

For each online start state keep a set of vectors. A vector gives simultaneous upper allowances on worst excess against **all** comparator start states. Keep only the entrywise minimal rows. The number reported from the ordinary starting state is the minimum over its vectors at the coordinate for the ordinary comparator start. Two different uses of minimum must stay separate.

* Choosing an online action adds its cost to each coordinate of a possible successor vector. Alternatives contribute a union, with dominated vectors deleted. If the starting comparator state is disclosed at every piece, collapse each such set to a coordinatewise minimum instead. This extra disclosure is a control.
* A choice of the next byte belongs to the adversary. Requiring two families of allowances together uses every coordinatewise maximum of one vector from each family. Delete dominated rows again. This is intersection of the upward-closed sets. Every choice made **after** disclosure can be conditional on it.

For a comparator matrix $C$ on the whole piece, pull the continuation vector $v$ back to
\[
        b\ \mapsto\ \max_s\{v_s-C_{bs}\}.
\]
The comparator picks its own transition and has unrestricted knowledge of the rest of the stream. The maximization for each $b$ is independent. A uniform decision for every $b$ is required of the encoder. Neither the comparator's chosen state nor its record becomes an encoder observation.

For preview one, at the end of the piece retain whether the last zero was still pending when $x$ became known. If so, finish by a pair $0x$ or by two singletons. Otherwise only $x$ remains. In either case one can elect to pair $x$ with the first zero of the next piece, consuming that zero early. Prepend the other zeros **before** choosing $x$ by advancing a two-state counter. On seeing a new zero with one pending, either emit the old zero alone or emit both together. Without one pending the new zero waits. The initial counter takes account of whether the preceding piece already used the first zero. For preview zero every zero is a forced singleton in width and no counter is needed. The last true piece can be treated separately. The all-zero terminal allowance even permits an extra zero on that last crossing, a relaxation for a lower bound. Keeping an extra final byte in the source, or settling the final record with a literal, changes the bound by at most a constant.

An additive constant on a whole bank of vectors commutes with every step. Subtract the current scalar value each time and compare the entire sorted bank with every preceding bank. The enlarged trials use terminal data obtained by first iterating 31 steps on the smaller alphabet. This alters any answer on the enlarged alphabet by just a bounded term. Indeed that fixed terminal bank has nonempty finite rows everywhere and lies between two uniform scalar banks. The operator preserves this order and additive shifts. Consequently a match after $p$ steps and $b$ bits gives exact rate $b/(4p)$. The final periods and gains are as follows.

| Chart | Preview | Repeated layers after initialization | Gain |
|---|---:|---|---:|
| Line | 0 | 19 and 33 | 402 |
| Square | 0 | 22 and 44 | 651 |
| Line | 1 | 3 and 13 | 147 |
| Square | 1 | 10 and 12 | 27 |

On the second row there are 2,519 retained vectors in each of the two matching layers and a maximum of 5,035 over the reported steps. Equality of just those counts would be insufficient. The native comparison tests the complete vectors. The archive records steps and matching indices. The scalar prices in the warmed rows are relative to the chosen terminal data.

## A message about the hidden starting state

For a single small-alphabet piece at preview zero, let an adviser see the rival's **prediction alone** before the online encoder commits the first zero. The adviser may send one of $b$ different messages. The fourth byte is still adversarial. Compare the worst excess at each prediction to the least worst excess obtainable if that prediction were public. The maximum difference over predictions is the regret in this experiment.

| Initial online state | One message | Two | Three |
|---|---:|---:|---:|
| Line $(1,2)$ | 2 | 1 | 0 |
| Square $(2,1)$ | 1 | 0 | 0 |

These are prices in body bits for the specified one-piece experiment. On the line all undominated policies have allowance vectors, ordered by predictions $1,\ldots,9$,
\[
\begin{array}{rrrrrrrrr}
26&26&26&29&29&29&29&29&29\\
27&27&27&27&30&30&30&30&30\\
27&27&27&30&27&30&30&30&30 .
\end{array}
\]
On the square they are
\[
\begin{array}{rrrrrrrrr}
27&27&30&30&30&27&27&27&30\\
27&29&29&29&29&26&26&26&29 .
\end{array}
\]
To reproduce them, minimize the cost $p_s$ to reach each state $s$ on the first three zeros. Compute $p_s+\max_x(c_s(x,1)-c_q(x,4))$ for each prediction $q$, where each $c$ is the cheapest single record at the indicated width. Delete dominated rows. Every message can select one surviving row, and a menu of rows permits the adviser to choose the best in each column. Thus subtracting the full column minima from the column minima for a menu, then taking the largest difference and minimizing over menus, is exact. On the line the last two rows alone yield regret one. Columns 1, 4 and 5 each require a different row at zero regret.

This gives a reverse test for [information retained by an installation](campaign56_menugame.md). Message costs follow a cover by compatible decisions **at the disclosure date**. Three private columns on the line still leave the smaller-alphabet asymptotic price unchanged under repeated disclosure. The square has a cheaper one-piece disclosure problem in this test, yet a positive asymptotic price for hiding the comparator. A local cover cannot predict repeated charges until the transitions returning to the same decision have been checked. The [pending phase experiment](campaign57_pending.md) exhibits the same issue on real bit prefixes. Replay in an installation would additionally require that the same purchased actions stay available after each transition.

### Can pair inequalities describe the whole budget region?

The [fixed-unit lattice example](lvii_pilot/gln/stable.md#6-the-exact-cost-of-choosing-the-lattice-before-the-question) gives 36 sharp pair inequalities for budgets against a specified baseline. Test the same idea here. Give prediction $i$ a nonnegative integer allowance $d_i$ above its informed optimum. A single policy must fit all nine allowances.

On the square subtract the column minima. The two remaining rows ask either for one at every index $3,\ldots,9$, or for two at index 2. Thus the exact test consists of seven inequalities
\[
                         d_2+2d_j\ge2,\qquad 3\le j\le9 .
\]
Each is necessary even with the others imposed. Set $d_2=d_j=0$ and all other allowances to one.

On the line put $x=\min_{i\ne4,5}d_i$, $y=d_4$, $z=d_5$. The three rows require at least one of the vectors $(0,2,2),(1,0,3),(1,3,0)$ entrywise. Four pair tests still suffice. They are
\[
 \begin{array}{ll}
 x\ge1\ \lor\ y\ge2, & x\ge1\ \lor\ z\ge2,\\
 y\ge2\ \lor\ z\ge3, & z\ge2\ \lor\ y\ge3 .
 \end{array}
\]
Indeed a deficit below two on either special column forces the other to reach three and $x$ to reach one. But no intersection of linear half-spaces on the original budgets is exact, even restricted to integer points. With the seven other allowances fixed at one, $(y,z)=(1,2)$ fails although it lies one third of the way from $(0,3)$ to $(3,0)$, both feasible. Thus checking pairs and representing their compatibility by linear inequalities are distinct assertions. In reverse, testing intermediate integer budgets between successful lattice classes can expose exactly what would be lost by extrapolating the fixed-unit description to other charts.

## From isolated ends to arbitrary streams

### Simple controls

With no preview choose a cheapest available singleton each time. With one byte of preview always pair a zero with the following byte if available, otherwise send a singleton. Use a cheapest action at the chosen width. The resulting unrestricted upper bounds are eight and $15/4$ bits per byte.

For the proof split the data according to **the rival's** records. In the second algorithm let an unpaired zero at a cut carry a charge of eleven. Bill the encoder's output made on the record plus outgoing charge minus incoming charge. The charges telescope. A final unpaired zero can always be sent for at most ten. A pair of zeros costs at most twelve by using label 1. Any pair costs at most nineteen. A single byte costs at most ten.

For each rival width $w=1,2,4$ and each of the 256 possible last bytes, `caps` tests zero higher bytes directly. It uses the worst prediction for each actor's online charge and the best for the rival. For all other words, replace each positive byte in the word with 1 to lower-bound the rival bill. Its value is still at least 256 and every action cost is nondecreasing there. The zero pattern alone gives the encoder control above. The two maxima of four times the charged excess minus $32w$ or $15w$ are zero.

### A stronger comparator that can stop at every nonzero byte

For an upper bound restrict the encoder to stop at every positive byte, so it never buys a pair starting on one. Let $t$ count zeros since the preceding positive byte, or from the beginning. A piece $0^t x$ now has arbitrary length, with $1\le x\le255$. To allow the rival to stop at the same cuts **at no extra cost**, add three fictitious options.

* A singleton can preserve the state at price $17/2$ or replace it by any state at price 9.
* The three bytes $00x$ can preserve the state for
  \[
     \min(34,5+2\operatorname{bitlength}(256x-23))-9 .
  \]

To check every crossing, a real pair whose first byte is positive costs at least 19. The fictitious singletons with an arbitrary final state cost at most $17/2+9$. A real quadruple containing a positive byte in one of the first two positions costs at least 35. Three unchanged singletons and a final arbitrary update cost $69/2$. For a quadruple $00xy$ with $x>0$, the fictitious triple and one final update together cost at most the true price, by the displayed formula. All remaining records already stop at every positive byte they contain. Replacing the crossing records preserves their end states and can only strengthen the rival.

For $x\ge55$ allow the rival to pay as at 55 while charging each encoder action as at 255. This is safe because the labels have value at most 23. The action used on the actual byte keeps its label and adjusts the correction to the actual data. Testing the 55 resulting endpoint classes therefore gives an upper bound on the entire alphabet.

### Two checks of a recurrent inequality

Charge a candidate $\lambda$ per source byte against the encoder's excess. Multiply all prices by a common denominator. With this adjustment seek a finite upper bound independent of stream length. There are two separate loops to verify.

1. For the rival take matrices $P_t$ of minimum costs over all parses of $t$ zeros, from every start to every end state. Use the true records of widths one, two and four and the extra singleton options. The recurrence appends one record. When four successive matrices agree with four earlier matrices up to the same added cost $g$, with infinite entries unchanged, the recurrence repeats indefinitely with period $p$. Ending at a positive byte uses just the four most recent $P$ matrices, so its rival costs inherit exactly the same shift. The separate `physical_zero` calculation runs the period test also with every fictitious action removed.
2. Given a bank of continuation allowances, compute all allowances just before a positive endpoint by requiring all 55 classes. At each position the next revelation could instead be another zero. Require the previous choice rule on a zero, with the possible pending-zero flag, simultaneously with the endpoint allowances. The encoder has no advance knowledge of $t$. Across one extra zero period the end charges shift by $-g-p\lambda$ in common units. Initially accept just endpoints within one period. Then try another backward pass of that period, feeding back the previous allowances with this shift. Accept only if every allowance in the previous bank is dominated by one in the new bank for the **same** online state and flag. That inequality allows the same construction at the next period, and so on by induction for every finite $t$. Prepend the earlier zeros with the same rule, and begin the piece with no pending byte.

This produces one step backwards over an arbitrary piece. Start with a zero bank and repeat these steps. Let $U_k$ be the resulting bank after $k$ pieces, including all scalar offsets removed during normalization. Require a second inclusion. For some $j<k$, every allowance in $U_j$ must be dominated by one in $U_k$, state by state. This yields a strategy without knowing how many pieces remain. From $U_j$ take a dominating rule at $U_k$, follow its successor in $U_{k-1}$, and so on back to $U_j$. Each rule pays at most its allowance minus the allowance assigned to its successor, for every rival transition. The intermediate terms cancel. The bounded set of allowances bounds both endpoints independently of where the word ends.

This also controls a stream ending on zeros. Append a fixed fictitious nonzero byte. The real rival can append a literal costing ten. The encoder drops a last singleton for the fictitious byte or replaces a last pair spanning that byte by a literal zero costing ten. The real source length is public so this correction takes no extra preview. These bounded costs disappear in the rate. Both loops use full vectors and integral comparisons. A limit on steps or rows cannot certify a price.


The resulting covers on the line use the full rows. For the square at zero preview the search retains an actual strategy attaining each coordinate minimum, breaking ties by total allowance and then lexicographic order. It adds more surviving strategies in that order until at least five remain if available. Starting at ten preceding zeros, it can replace the endpoint search by a single uniform bound. Take the smallest possible rival price across its start and end states. At each online successor take the least maximum coordinate among its actual strategies. Minimize over the possible online transitions and maximize over endpoint classes. This gives a valid common allowance. Both simplifications can lose strategies, so failure after these operations is inconclusive.

| Chart | Preview | Certified upper bound | Reused piece layers $j,k$ | Rival zero period, gain in bits |
|---|---:|---:|---:|---:|
| Line | 0 | $29/4$ | 1,4 | 16,41 |
| Line | 1 | $37/10$ | 1,15 | 16,41 |
| Square | 0 | $15/2$ | 2,6 | 16,40 |

The zero loop reaches containment in two passes in each recorded step. Reproduction checks the inclusions directly. The archive retains the offsets, sizes, pass counts, and layer indices. The following simpler argument for the last upper bound makes the source of the square's advantage explicit.

## Why the square benefits from preview

**Policy.** Treat a run as $0^t x$ with positive $x$. Pair consecutive zeros from its start. Emit label **1** on the first $00$, **2** on the second, and repeat these two labels in order. At the endpoint encode $x$ alone or the pair $0x$ if a zero is pending. Use a cheapest action, preferring positive even labels in ties, then the least action index with 0 for literal. At $x\ge87$ use the literal. These choices require only the next byte. Termination uses the same bounded correction as before.

Two facts about the square do the work. Whenever the rival uses the predicted label its new prediction has the opposite parity. And using label 1 leaves the online centre at 1, from which **every even label** moves to a state with prediction 1. In particular every quartet of zeros ends at $(2,1)$. The first quartet costs at most 24, every further quartet at most 21.

Use a slight variation of the fictitious singletons above. An arbitrary update still costs nine. An unchanged state costs eight on a positive byte and nine on a zero. A crossing quadruple with a positive byte in one of the first two positions can now be replaced at cost at most $8+9+9+9=35$. All other crossing estimates still apply, including the fictitious $00x$. Define the following potential for the encoder state $a$ and the rival state $b$, writing $q$ for prediction.
\[
 V(a,b)=
 \begin{cases}
 0 & q(b)\text{ even},\\
 -3/5 & q(b)\text{ odd and }q(a)=1,\\
  3/5 & q(b)\text{ odd and }q(a)\ne1 .
 \end{cases}
\]
The policy never has to know $b$. With $a',b'$ the two states at the end of the piece, we claim that on every such piece
\[
  \text{encoder bill}-\text{rival bill}
  \le \frac{18}{5}(t+1)+V(a,b)-V(a',b').
\]

**Short check.** For $0\le t\le4$ enumerate the 24 online starts and the 87 endpoint classes. For a fixed parity of the initial rival prediction start all corresponding rival states at zero cost. Compute the cheapest bill to each final parity by appending all legal rival records and the three extra options. The independent test works backwards from the required final parity. The uniform charge from 87 onwards is legitimate because every rival action is nondecreasing there while the endpoint uses a literal. The table gives the **largest signed violation**, multiplying both sides by five. It includes a test reversing the two labels on the zero pairs while keeping the potential fixed.

| Pair order | $t=0$ | 1 | 2 | 3 | 4 |
|---|---:|---:|---:|---:|---:|
| 1 then 2 | 0 | −18 | −9 | 0 | 0 |
| 2 then 1 | 0 | −18 | −9 | 6 | 0 |

For example, at $t=3$ a predicted four-byte rival record can gain three bits against the corresponding pair at the endpoint. The preceding zero pair costs at most twelve, leaving a possible excess of 15 against $4(18/5)=14.4$. If the rival's prediction is odd, either the potential supplies the missing $3/5$ or prediction 1 has already saved three bits on the first pair. If it is even and the endpoint fails to save a single bit, the even label is among the cheapest choices and wins the tie. It restores prediction 1 exactly when the rival prediction becomes odd. Reversing the two labels can destroy this repair. The positive entry in the control rules out **this inequality** for that policy. It does not determine the policy's limiting price.

**Long runs.** Write $t=4k+r$, $0\le r<4$. Let $f(x)$ be the minimum cost of a singleton over all rival states including fictitious options, and $h(x)$ the minimum true cost of a pair $0x$. A pure prefix of $4j+s$ zeros costs at least $9j+B_s$ where $B=(0,8,9,17)$. Indeed one, two and four zeros cost at least eight, nine and nine respectively. Replacing two singles by a pair and two pairs by a quadruple in this scalar relaxation gives the stated minimum. Removing the rival's last record now yields
\[
     \text{rival bill}\ge 9k+
       \begin{cases}
       f(x)&r=0,\\
       \min(h(x),8+f(x))&r=1,\\
       12&r=2,\\
       h(x)&r=3.
       \end{cases}
\]
For this calculation the possible last records use zero, one, two or three zeros. Their prices are at least $f(x),h(x),12,h(x)$ respectively, since a true four-byte record costs at least as much as the pair on that same low value. Also $4\le f(x)\le8$, $5\le h(x)\le19$, and $h(x)\ge f(x)+1$. These scalar inequalities give the four rows even when the last record reaches into the preceding quartet.

For $k\ge1$ the first $k$ quartets cost at most $21k+3$. The next pair of zeros when present costs nine. The endpoint singleton costs at most $f(x)+3$, and the endpoint pair at most $\min(h(x),8+f(x))+3$. For the latter, if $f(x)<8$ the same label works at pair width for a surcharge of at most four, while at $f(x)=8$ the literal costs nineteen. The four resulting upper bounds on excess are
\[
      12k+6,\quad 12k+6,\quad 12k+10,\quad 12k+15 .
\]
Each is at most $(18/5)(t+1)-6/5$ for $t\ge5$. Since $6/5$ is the full range of $V$, this proves the inequality on all remaining pieces. Summing proves the unrestricted rate at most $18/5$ with no dependence on the number of pieces. In particular, refusing pairs starting on a nonzero byte already suffices to reverse the chart ranking.


## Terminal control and open questions

For an all-zero stream, give the encoder the schedule in advance but retain its width limit. The rates below are full body costs, before subtracting the rival. The parentheses give the first matched earlier layer, period and gain of the four-matrix test on **physical** records.

| Predictor | Width one | Through width two | Full grammar |
|---|---:|---:|---:|
| Line | $37/4$ (24,4,37) | $41/8$ (24,8,41) | $41/16$ (44,16,41) |
| Square | $9$ (17,4,36) | $5$ (24,8,40) | $5/2$ (44,16,40) |

In particular the square has smaller excess on this single family at **both** previews. All zeros would give the wrong unrestricted ranking at zero preview. Nor can that family alone explain the one-byte reversal. The calibrated prediction cycles favor the line without preview and favor the square with one byte, as the full-game bounds then prove. They still miss the cost of deciding when the source can vary its path.

The extrema proved above do not give all four exact unrestricted slopes. The one-byte upper strategies all refuse pairs starting on a nonzero byte. The smaller aligned lower problems do not settle whether that restriction can ever increase the asymptotic price. Next compare a longer lower game that lets the adversary vary the number of zeros with an upper strategy allowed to cross at selected positive endpoints. On the square a particularly small test is whether paying attention to the incoming prediction in addition to the phase of the alternating pair labels improves $18/5$. In the reverse direction, compare menus of predictor actions with the [simultaneous budget test](#can-pair-inequalities-describe-the-whole-budget-region) before taking their convex hull.

**Reproduction and limitations.** Run `python -B -m composition.fiftyseven._series --compare /tmp/lvii-runs zerofour` from the repository root with a C++20 compiler and the project environment, then `python -B -m unittest test_composition57_zerofour`. The two independent generations of the shipped panel include no incomplete trace. Exploratory searches for tighter bounds reached step or row limits. This includes the variable-length lower probes using three or seven preceding zeros with optional lengths two and four, and unpruned square upper attempts. Other exploratory runs were stopped during sustained thermal holds. None is used to exclude an attainable price. At the square the first attempt to force the endpoint literal already at byte 55 violated the proposed potential inequality by $1/5$ at three preceding zeros. The separate square proof moves that threshold to 87 and checks the full enlarged set of endpoint classes. The 55-class **native** tests use a different price comparison and remain valid.
