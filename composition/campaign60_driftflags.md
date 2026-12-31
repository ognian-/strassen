# LX · What survives if only 11 is disclosed?

[Main comparison](campaign60_drift.md) · [Code](sixty/drift.py) · [Rational certificate and occupancy checks](../artifacts/campaign60/drift.json) · [Tests](../test_composition60_drift.py)

The [restart test](campaign60_drift.md) pays for renewal only after two hits. That does **not** make a single flag for those hits sufficient. To test disclosure in both directions take a conjunction to the [actual gradient clock](campaign59_clock.md), then send its hidden partition back through the four-reply game.

## Independent tests in a gradient directory

Keep the independent entrance model, scales, support, dated candidate construction and fixed cap for success with probability at least half from [LIX](campaign59_clock.md#contract-and-result). Here $S$ is the duration at the root and $L\asymp\log\log S$ the number of internal levels. Use the critical radius power
$$
 u=20545/4272,\qquad a=5/u-1=163/4109,\qquad
 \Pr(T\le t)\asymp t^u.
$$
This is an allowed radius law in that family. It differs from the original Gamma clock at time three. Put $h=11/14+14^{-3}$, $l=1-h$, $\gamma=(11/14)l$. Then $6\gamma-1=al$. In a node of duration $X$ and remaining height $j$, the number of children is $n\asymp X^l$. Fix a positive integer $k$ independently of $S$. Partition the last half of the children into $k$ consecutive groups of comparable sizes. A group passes if some entrance radius there is at most
$$
 t_j=C(j^{1/k}n)^{-1/u}.
$$
Release one bit only, indicating that **all** groups pass. The controller does not learn which marks passed or receive a child index. This bit is a prepared test of latent primitive radii. It is not inferred from a failed mesh query. The theorem assumes sufficiently large fixed $C$, and sufficiently large base threshold for fixed $k$. Bounded bottom levels can take full traversal. Charge the use of the flag at entered nodes. Giving all flags for free in advance is allowed in the lower bound. Publishing the full directory at positive width per node still costs linear space.

**Result.** With this one flag per node the optimal query order is
$$
 \boxed{\quad\Theta(S/L^{\omega_k}),\qquad
          \omega_k=\max\{a,(1+a)/k\}.\quad}
$$
This concerns the specified disclosure. An arbitrary one-bit encoder can still send the old one-group flag. The only varying primitive is the measurement used to set the bit. The same proof allows group sizes bounded above and below by fixed fractions of $n$ and cutoffs within fixed factors, with a large enough activation constant for attainment.

| Groups | Exponent of the saving | Comparison |
|---:|---:|---|
| 1 | $4272/4109$ | LIX one flag |
| 2 | $2136/4109$ | Only 11 disclosed |
| 26 | $2136/53417$ | Last strict asymptotic improvement |
| 27 or more | $163/4109$ | Hidden order |

At every fixed $k$, activation has order $1/j$ by independence. For a continuous strictly increasing small-radius CDF one can use exact quantiles to give each group pass probability $(c/j)^{1/k}$ at all sufficiently large $j$. Thus the competing flags can have identical Bernoulli laws at each level, and the same product law across nodes. For $T^u$ uniform, 4,096 sites per test and activation $4/j$, the paired table compares one test to two. At $j=16,256,4096$ the ratios of the fifth powers of the required radii are $2.495,9.229,37.306$. This is an occupancy check on the cut, not a simulation of an asymptotic tree.

### Sufficiency

On announcement scan the last group in reverse order using the [signed mesh](campaign59_precision.md#a-grid-with-a-reliable-angular-measurement), then traverse the remaining suffix. The flag guarantees an entrance there. On absence traverse all children, omitting the scanning grids. By the same local acquisition proof the total grid bill on a positive flag is at most
$$
 O_C\big(n X^\gamma+n X^{6\gamma}t_j^5\big)
       =O_C\big(Xj^{-(1+a)/k}\big).
$$
Here $l+\gamma<1$, $6\gamma-al=1$ and $X$ grows faster than geometrically in $j$. A positive flag removes at least a constant fraction of the children for large nodes. The independent flags concern only the parent's entrance variables. Bound the number of children by the entire announced suffix envelope, regardless of earlier acceptance of a mesh point. This keeps the child data independent of the envelope. As in [the critical acquisition recurrence](campaign59_clock.md#attainment-by-a-residue), mean cost divided by $X$ obeys
$$
 B_j\le (1-K/j)B_{j-1}+C_K j^{-1-(1+a)/k},
$$
where $K>(1+a)/k$ is possible by increasing $C$. Gap, lookup and bit costs fit the displayed bound. Induction and truncating at a fixed multiple of the mean give the indicated cap. One may ignore the bit and use the [hidden strategy](campaign58_stride.md#the-exact-loss-at-the-critical-radius-power), yielding the larger saving exponent.

### Necessity

Here is the extra argument needed when the controller sees all flags before its first query. Merely bounding the alphabet size by two loses the dependence on $k$.

Use [the shortened chronology](campaign58_stride.md#why-the-simulated-candidate-stays-valid) with all $N\asymp S$ leaves and stride $d=\lceil K L^{\omega_k}\rceil$. At each potential block start simulate the candidate from its dated past and the full directory. At an ancestor whose flag is being tested, replace just that bit by a specified guess, as in [the LIX proof](campaign59_clock.md#necessity-with-future-messages-already-public). The candidate agrees with the actual one on a reached block and correct guess. The simulation has no access to the later local primitive draws except through the replaced name. Other flags use disjoint radii. Make the same default choice on impossible simulated histories regardless of which ancestor was selected. In particular with the true message the simulated time is common to all ancestors of that start.

Recall the two charges. At most one later stage at this ancestor is time-eligible. At stage $i$ a hit can skip at most $X$ leaves. Given the radii, the charge for hitting is bounded by
$$
 C'X^{-6\gamma}(T_i^{-5}+T_{i+1}^{-5}),
$$
including the terminal operand if needed. The time indicator can be retained. At an outgoing connection one can skip at most $X^h$ leaves. The [connection bound](campaign59_clock.md#necessity-with-future-messages-already-public) with its separate cutoff $cX^{-1/100}$ applies unchanged even if all radii are disclosed. Its exclusions per target sum to $O(c^u\sum_j X_j^{-u/100})$. Remaining charges per start sum to $O_c(1)$ by the strict power margin. We analyze the stage charges.

Write $I_j^b$ for eligibility of a later stage at ancestor $j$ on guessing $b$, and $I_j$ for the true simulated time. These refer to one potential start. In the actual chronology $\sum_j I_j\le1$ because eligibility at an ancestor puts the time outside the current child. Under each guess the later operand indexed by the eligible time is fresh. For a deterministic cutoff $\tau$, partial integration gives
$$
 \mathbb E[T^{-5}\mathbf1_{T\ge\tau}]\le C'\tau^{u-5}.
$$
For each target leaf one may exclude bad events on the whole ancestor **once**, and count all skips at that ancestor involving that target towards their probability. For the other skips sum by candidate, multiplying by $X$.

**Guessed absence.** Let
$$
 q_j=c^u L^{-a/(1+a)}j^{-1/(1+a)},\qquad
 \tau_j=(q_j/n)^{1/u}.
$$
Exclude any local later operand below $\tau_j$, allowing all $n+1$ radii for the union bound. Per target this costs $O(\sum_j q_j)=O(c^u)$. The remaining cost per potential start and level is at most
$$
 C' X^{1-6\gamma}\tau_j^{u-5}\mathbb E I_j^0
      \le C'' q_j^{-a}\mathbb E I_j^0 .
$$
Here we only need the indexed operand above cutoff, and drop the event of absence after forcing the candidate. A forced time differs from the true simulated time only if the flag fired. Consequently
$$
 \sum_{j=1}^L q_j^{-a}\mathbb E I_j^0
 \le \max_j q_j^{-a} + C'\sum_{j=1}^L q_j^{-a}/j
 =O_c(L^a).
$$
This varying cutoff removes the extra logarithm that would remain with a uniform exclusion probability.

**Guessed presence.** Put $b=1-1/k$. For any local operand, a correct positive flag requires all the *other* groups to pass. If the operand belongs to no tested group, omit any one group. There are only $k$ possible such subsidiary events, each independent of the operand and of probability $O_C(j^{-b})$. Now use
$$
 \tau'_j=(c^u j^b/(L n))^{1/u}.
$$
Exclude a subthreshold operand only together with the required other groups. Per target this costs $O_C(c^u/L)$ at that level. For the remaining stage cost, first fix a possible addressed index and one of its two later operands. Its eligibility indicator on the forced flag and the subsidiary event are jointly independent of that operand. This follows by fixing all other local radii and using the dated simulation, which never reads the later operand. Retain the indicator while integrating the displayed truncated moment. Then sum the eligible indices. For either operand position the combined indicator is bounded by the union of the $k$ subsidiary events because only one index is eligible. No independence of the *chosen index* from those other groups is needed. The resulting total per potential start is at most
$$
 C_{c,C,k}\sum_{j=1}^L X_j^{1-6\gamma}
      (\tau'_j)^{u-5}j^{-b}
 \ \lesssim_{c,C,k}\ L^a\sum_{j=1}^L j^{-b(1+a)}
 \ \lesssim_{c,C,k}\ L^{\omega_k}.
$$
The equality $b(1+a)=1$ would require $k=4272/163$, which is not an integer. This also explains the 26 versus 27 threshold.

There are at most $2N/d$ potential starts. Choose $c$ small then $K$ large to keep the total expected skipped count below $N/4$. The same progress inequality gives cap at least $N/(8d)-1$, as claimed. This proof assumes the independent primitive fields of the indicated family. Overlapping radius groups, disclosure of the individual flags or an encoder observing the ball directions would require new conditioning arguments.

## Unequal cuts and an arbitrary Boolean test

The number of simultaneous obligations alone does not determine the saving. Here is a stronger classification at the same announcement frequency. Keep a fixed finite collection of disjoint groups of comparable sizes in the last half. In group $i$ use cutoff
$$
 t_{i,j}=C(j^{\lambda_i}n)^{-1/u},\qquad \lambda_i>0 .
$$
Only a fixed Boolean function of their pass bits is announced. Complement it if necessary so that the all-zero pattern is rejected. For an accepted pattern write $P$ for the **exact** subset of groups passing, and $w(P)=\sum_{i\in P}\lambda_i$. Assume $\min w(P)=1$, precisely the case of activation order $1/j$ for these rare independent tests. Set
$$
 \Lambda=\max\{\lambda_i:i\in P,\ w(P)=1\}.
$$
The exact saving exponent becomes
$$
 \boxed{\quad\omega=\max\{a,(1+a)\Lambda\}.\quad}
$$

For sufficiency choose one group attaining $\Lambda$ in a weight-one pattern. On a positive bit scan only that group's eligible grid, falling back to ordinary traversal on failure. The chosen whole pattern occurs with probability of order $1/j$ and with arbitrarily large leading lower constant by increasing $C$ for all cuts, then taking $j$ sufficiently large. On that pattern the scan succeeds and removes a fixed fraction. The total activation probability remains $O_C(1/j)$, so the recurrence for attainment holds with $\Lambda$ replacing $1/k$. No pattern name is needed.

For necessity charge all occurrences of weight greater than one at levels $j\ge j_0$ to exclusions on the target's ancestor chain. Their probabilities have a summable tail, arbitrarily small for fixed large $j_0$. On the bounded bottom levels a trivial per-start cost bounded by the sum of those node durations suffices because the durations there are bounded in terms of $j_0$ and the base threshold. The guessed-zero calculation is unchanged. For guessed presence, if an operand belongs to group $i$, retain the positive tests from an accepted weight-one pattern except for $i$ and drop all its negative requirements. For an outside operand keep all the positives. The union over these finitely many subsidiary events has probability $O(j^{-(1-\Lambda)})$. Each applicable event is independent of the operand being integrated.

A simpler common cutoff now avoids any borderline summation. Take $\tau=c(n L^\Lambda)^{-1/u}$ at that level. The joint exclusion costs at most
$$
 C' c^u L^{-\Lambda}\sum_{j=1}^L j^{-1+\Lambda}=O(c^u).
$$
Summing by eligible index exactly as above, the remaining presence cost per start is
$$
 O_c\left(L^{a\Lambda}\sum_{j=1}^L j^{-1+\Lambda}\right)
   = O_c(L^{(1+a)\Lambda}).
$$
This proves the classification, including equality of the two exponents. The same cutoff gives another proof of the equal-group theorem.

**Two checks.** Let $z=j^{-1/6}$ and use group pass probabilities $z^3,z^3,z^2,z^2,z^2,z^8$. The union of the first pair passing, the next triple passing or the last test passing has polynomial
$$
 2z^6+z^8-z^{12}-2z^{14}+z^{20}.
$$
The pair controls the exponent, $\Lambda=1/2$. Requiring exactly the middle three passes gives $z^6(1-z^3)^2(1-z^8)$ and $\Lambda=1/3$. The [enumeration](../artifacts/campaign60/drift.json) uses all 64 patterns. These displayed polynomials set the constants to one to check incidence. The query theorem uses sufficiently large activation constants as above.

For a matched-law comparison take a conjunction of 27 passes and set their probabilities to $(c/j)^{\lambda_i}$ for large $j$. Under equal weights $1/27$ the optimal order is hidden. With one weight $1/2$ and the other 26 equal to $1/52$, the exponent rises to $2136/4109$. The same single bit has probability $c/j$ in both designs. These quantities are realized, for example, by exact quantiles under $T^u$ uniform. The archive checks the products on a common rational grid for the exponents. The distinctions concern where that bit attaches to the tree. No observer of the flag stream alone could distinguish these two designs.

## Sending the flag back to the four-reply experiment

Precommit the first two commands in the [same five-state chain](campaign60_drift.md). Only a name of the first pair is then released. The underlying chain continues. Allow adaptive commands three and four, full retention of those replies and a private seed. Compare no restart to one optional perfect restart immediately on receiving the name. There is no gain error here. A fixed encoder uses one partition for every seed. For a variable encoder the receiver knows which partition its own precommitted command seed installed. This distinction matters.

| First-pair disclosure | Freely precommitted, optional restart | Fixed $q,q$, no restart | Fixed $q,q$, optional restart |
|---|---:|---:|---:|
| None | .5018518519 | .5018518519 | .5018518519 |
| AND | .5033825175 | .5030790049 | .5030792308 |
| Just second bit | .5033825175 | .5033825175 | .5033825175 |
| XOR | .5034695167 | .5029223487 | .5029225826 |
| Best varying binary encoder | .5034695167 | .5033825175 | .5033825175 |
| Best fixed three names | .5036346241 | .5033846006 | .5033846678 |
| Best varying three names | .5037109749 | .5033846006 | .5033846678 |
| All four | .5037773712 | .5033846006 | .5033846678 |

The unrestricted first column is unchanged if restart is forbidden. On a free initial pair AND can simply request $1,q$, making its first input certain. Even the best binary comparison falls short of three names. **Four names are necessary** to reproduce the full optimum with precommitted commands. The first conjecture of a free merger failed. The best variable three-name scheme takes $p,q$ in either case. With probability $83702/215967$ merge 01 with 10, otherwise merge 01 with 11. Its exact score is $435139792453/863868000000$. The fixed-encoder winner merges 01 with 10. Under the forced $q,q$ experiment three names suffice by merging 00 with 10. Here keeping just the renewal flag loses even to retaining just the second bit.

For verification, enumerate the seven unlabeled binary partitions and all six pair mergers. At the second date sum the two sign-specific state-mass vectors separately within each disclosed cell. At a continuation combine the upper polygons of possible success pairs using the two observed outcomes, retaining the option to replace both vectors by uniform vectors of the same masses at renewal. Apply the same independent sums over cells. Allowing a different encoder with the command seed takes the convex hull of the union. The crossing of the upper boundary with equal scores gives each entry. Randomized encoders whose seed the receiver cannot see are bounded by this same visible-seed calculation. The archive numbers cells $00,01,10,11$ as $0,1,2,3$ and gives exact fractions and witnesses in `prefixes`.

The two transfers identify distinct failure mechanisms. In the gradient experiment a conjunction moves the conditional scale at a fixed announcement frequency. In the finite experiment disclosing the purchase trigger loses information needed to decide the other histories. A next test would allow one extra name only when a conjunction fails and price that name at a specified deadline, keeping the activation frequency fixed.
