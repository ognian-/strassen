# Start prices and independent noise

[Ten observations](campaign62_observations.md) · [Code](sixtytwo/observations_dates.py) · [Direct answers](../artifacts/campaign62/observations_dates.json)

## 232 also has unboundedly many strict winning intervals

Use exactly the [First return model](campaign61_observations_dates.md), now on 232. Use the same outside base $5+f$, no activation, movement fee one and the cap quote $(k+1)p$. Give the competing increment slope $s$ and constant $D$. There need only be two quotes. Unlike 233 this construction lets $s$ grow.

For $m\ge1$ put
$$
 N=14m^2,\quad k=48N,\quad f=7N/2+6,\quad
 s=1+4N/7,\quad
 D=1+2f+k-4-20N/7+1/3 .
$$
First wins at $p_j=(f-6)/j-2$, $N\le j<N+m$. It loses at $p_j+2/N$. All these prices lie in $[4/3,5/3]$, the two sequences interleave since consecutive dips differ by more than $2/N$, and $D+sp$ is below the cap quote throughout. These are strict comparisons against every early completion and stop.

### Exact tail calculation

Returned states are in order $223,224,332,334,442,443$. Only the last has three mismatches. Every return buys the full set of arms by time one, and by then one start has been billed, including the initial presence of 4. After the last returned 443 at time $r$, put $a=k-r$. On the good suffix exclude returns to 443. Each move still has its own outsider completion. A three-mismatch completion can be discarded because for every edge one can choose an alternative completion with at most two mismatches, two movements and no more than one extra start. On the chosen price range $f$ covers that difference. Equivalently give those expensive completions their actual charge in the recursion below.

Measure costs beyond $6+2f$ and past work. Use zero for the option to stop with two mismatches and negative infinity with one mismatch. For return $q\to z$ of cost $u$ count $u+V(z)$, and for a two-mismatch completion count its own movements plus starts. Take the larger charge and minimize over legal interruptions, including the option to stop by taking a maximum with the stopping payment. At the initial bad vertex omit its immediate stop, counted separately. This calculation is a lower bound if the one-mismatch payments were suppressed. It is exact for all tails of length at least six. To check this, at a one-mismatch completion the relative bill is at most $2+2p-f<0$. A last return to 332 may also have negative charge, but the preceding state is then a two-mismatch stop that dominates it. There are no successive 332 vertices. With further moves from 332 a two-mismatch stop is forced. Thus putting back all suppressed terms has no effect once a layer of good stops intervenes.

Here is also a short algebraic verification. Write $a_0,b,c,d,e$ in the order of the first five states. At each step take
$$
\begin{aligned}
 a_0'&=\max(0,2+2p,1+p+b),\\
 b'&=\max(0,\min(1+a_0,2+d)),\\
 c'&=\min(2+2p+e,\max(2+2p,1+p+d)),\\
 d'&=\max(0,\min(1+c,2+b)),\\
 e'&=\max(0,2+c),\\
 v'&=\min(2+a_0,1+e)
\end{aligned}
$$
where $v'$ is the leaving charge at 443. Initialize by $(0,0,-\infty,0,0)$. At six and seven moves this gives respectively
$$
\begin{aligned}
 &(8+2p,\min(5+3p,8+p),7+2p,7+2p,8+2p,8+p),\\
 &(\min(6+4p,9+2p),9+2p,8+3p,8+2p,9+2p,9+2p).
\end{aligned}
$$
Substitution on both sides of $p=3/2$ repeats these rows every two moves with increment $2+p$. In particular the good charge at a last 443 is $a+2+jp$ for $a=2j+4$ or $2j+3$ within that range. The computations from the actual interruption table include all alternative choices.

### Comparing whole policies

At a dip take $a=2j+4$. Start on 443, alternate with 442 for the first $k-a$ steps, serving one-mismatch completions 242 when available, otherwise taking 433. This prefix costs one start then a unit per movement. Its last bad stop dominates its earlier charges, and the good continuation has the exact charge just found. Subtract $6+2f+k+sp$. The service price is at most
$$
 f-2j-4-(s-1)p_j
 = f-4-20N/7 -2(j-N)^2/j .
$$
The outside price is $f-4-20N/7+1/3$. For the reverse comparison at $p_j+2/N$, if $a\le2j+2$ the last bad stop adds at least $2-8/7=6/7$ to that reduced service expression. If $a\ge2j+3$ the good suffix adds at least $2(j-s+1)/N\ge6/7$ instead. The possible deficit $2(j-N)^2/j$ is below $1/7$. If no bad stop occurs from time one, the five good entries with $k-1$ moves left already give a larger bound using their common two-move increment.

An additional quote $(s+1)p+D-p_{N+m-1}-1/10$ becomes strictly active at the smallest dip and leaves all signs unchanged. The archive checks both tariffs independently on the full Bellman table for $m=1,2$ through 2,688 returns. This proves growth at least of order $\sqrt{k}$. For this balance mechanism, on one affine quote an interlaced run above an outside threshold requires the values $-2j-(s-1)(f-6)/j$ to stay within two units. In the region $j$ and $s-1$ both comparable to $f$, the negative second derivative has size at least a constant times $1/f$, so such a consecutive run has length $O(\sqrt f)$ by comparing its midpoint to its two ends. A faster regime for other schedules or demands is open.

## Two independent clocks

Take two hidden markers, one per bank, one possible erroneous answer independently in each bank, separate compulsory decisions with their ordinary and spent-only acts, and a fixed public interleaving of their test times. A bank may pay at its own last test, or at zero without testing. **Six last uses suffice**, independent of the number of forced dates. For bank $b$ with times $S_b$ replace each nonnegative deadline $d$ by $|S_b\cap[1,d]|$ and retain negative deadlines. Run the [three last-use calculation](campaign61_observations_dates.md#polynomial-decision-with-an-arbitrary-number-of-tight-payments) separately on these two exact lists, including both truthful continuations and the pinned final test. An affirmative answer can bypass idle slots from the other bank. If one program fails, fixing an honest other input would give a single-bank program from a successful joint one, an impossibility. This necessity also applies with only **one shared** error. Sufficiency follows by simultaneous use of the two programs under independent errors. The exchange of equal-margin first and second tests occurs within the compressed bank and still strictly advances the first date. In the 128 interleavings of the two three-marker lists the independent unrestricted recursions on clean and spent multisets agree on every bank. Both pass on 73, only the second on 31, only the first on 24.

With no intermediate expiries, independent errors also have an additive optimal *adaptive* total. At successive questions use as a lower potential the sum of residual one-bank minima. The possible histories are a Cartesian product at each concrete transcript. A question changes just one factor and has an answer reducing that minimum by at most one. Consecutive independent solutions attain the sum. This proof assumes time-invariant admissibility until the common final cutoff.

Pooling the error across dynamically scheduled banks breaks that theorem. With two markers per bank and opposite ordinary acts, each needs three tests in the worst case. Five suffice together under a single shared lie. Test each twice and use the fifth in the one bank that disagreed. Four cannot suffice since $4(1+4)>2^4$ different input and lie transcripts must be distinguished after padding to four questions. On three markers with one distinguished and two equivalent negatives the same proof restricts to two representatives and the upper just asks for the distinguished marker. The archive checks both answers recursively even on the first unequal bank sizes. Variable scheduling with independent errors and general expiries is still open. Like a paid third quote, an unused interrogation can change the answer if its destination is chosen after seeing the history.
