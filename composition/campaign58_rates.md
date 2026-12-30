# Exact histories and their exponential prices

[Two-copy failure](campaign58_reverse.md) · [Triangle](campaign58_first.md) · [Rotation bank](campaign57_contextdate.md) · [Finite checks](../test_composition58_rates.py)

The 15-history controller suggested a different question. Allow a subexponential factor at the terminal date. **How many early decisions are still necessary?** Let $E_n,L_n$ count early and late histories for $n$ boards, with a fully informed joint sender, independent operations and all requests allowed in every coordinate. Count a leaf with two different parents twice. For rates use base-two logarithms per board and take upper limits. The table displays the exponential bases.

| Geometry and dates | Minimum early base alone | Minimum terminal count | Minimum early count at this exact terminal count | Minimum early base at the optimal terminal rate |
|---|---:|---:|---:|---:|
| Triangle, 2 and 3 | $9/5$ | $3^n$ | $3^n$ | $3/2^{2/3}$ |
| Pappus, 3 and 6 | $3/2$ | $6^n$ | $3^n$ | $3/2$ |

In particular for all sufficiently large $n$, at most $2^n$ early messages on triangles permit $3^{n+o(n)}$ terminal histories. Yet the one-copy tradeoff leaves four per board. Even in the limit, attaining the smallest possible early rate and attaining the smallest possible late rate **remain incompatible** on this triangle.

## A general two-date calculation

A finite request $X=x$ can use a parent $P=p$ and its child $Q=q$ exactly on a specified list of legal triples $(x,p,q)$. A child includes the parent as part of the history if necessary. Retaining full histories makes the following characterization simple.

For **each** law of $X$ there must exist a stochastic choice of legal $(P,Q)$ given $X$ with
\[
            I(X;P)\le R_E,\qquad I(X;P,Q)\le R_L.
\]
These inequalities characterize achievable upper rate budgets when $R_E\le R_L$. The laws and choices are devices for designing and testing a deterministic cover of **every** request. They need no sampling assumption on the actual client.

For necessity test a code on independent requests with this law. The entropy of either message is bounded by the log alphabet. Independence and conditioning imply
\[
 \log E_n\ \ge I(X^n;P^n)\ \ge\sum_i I(X_i;P_i)
\]
and likewise for the complete history. Average the coordinate channels. Mutual information for fixed input law is convex in the channel by the log-sum inequality. Compactness gives a simultaneous limiting channel.

For sufficiency group input words by empirical law. For each law take its channel and round the conditional counts at each letter to integers summing to its multiplicity using only legal cells. This changes joint frequencies by $O(1/n)$, so entropies change by $O((\log n)/n)$ on fixed alphabets. Choose parents uniformly from the resulting parent type class. For each input word of the given type the probability of the required joint counts is
\[
 \frac{\prod_x {n_x\choose (n_{xp})_p}}
      {{n\choose (n_p)_p}}
 =2^{-n I(X;P)+O(\log n)}.
\]
A polynomial times $2^{nI(X;P)}$ draws covers the whole type with positive probability, by a union bound over at most $|\mathcal X|^n$ words. Assign each input to one covering parent. Under each parent draw children uniformly with the required counts at each parent letter. The same calculation conditional on $p$ gives probability $2^{-nI(X;Q\mid P)+O(\log n)}$ for each assigned input. Cover all of them. Multiplying the two counts gives a polynomial times $2^{nI(X;P,Q)}$ leaves. Taking the union over polynomially many types proves the claim. The proof gives existence with no bound on efficient encoding time.

## A test without finding the channel

Choose a trial distribution on parents and a trial distribution on the children of each parent. Let $t_{xp}$ be the probability that a child of $p$ serves $x$. For $0<\theta\le1$ let
\[
           g_x=\sum_p\pi_p\,t_{xp}^{\theta}.
\]
It suffices for each $\theta$ to find trial laws with $g_x\ge2^{-(1-\theta)R_E-\theta R_L}$ simultaneously. To see why, for each request draw the parent with probability proportional to $\pi_p t_{xp}^{\theta}$. Then draw a trial child conditioned on serving the request. The relative entropy against the parent prior plus $\theta$ times the expected conditional relative entropy against the child prior is $-\log g_x$, by cancellation of the two log success terms. Averaging over requests upper bounds
\[
                  I(X;P)+\theta I(X;Q\mid P)
\]
because the corresponding marginal divergences are nonnegative. At zero use a limit. For each fixed input law the region above the two mutual informations is closed and convex. A point outside it is separated by a linear functional with nonnegative weights since the region is upward closed. The tests exclude all such separating functionals. This supplies a common channel for both inequalities, even if different trial laws were used at different weights.

## The triangle

Use only the six pair and three long-line requests, by the [flat reduction](campaign58_reverse.md#a-saving-from-joint-refinement). A child is described by the **unbought** triple.

* A buys a uniformly chosen spoke. Among the remaining two spokes choose one uniformly and append the other available vertex of $cef$ to make the omitted triple.
* B buys two uniformly chosen members of $abd$. With probability $1/2$ omit $cef$. Otherwise omit the one intact spoke and one of the two remaining vertices of $cef$ with equal probabilities.

Write $w=1-\theta$. The values of $3g_x$ are

| Parent trial | Spoke | Side | Long line |
|---|---:|---:|---:|
| A | $2^w$ | $1$ | $2^w$ |
| B | $(1/2)^\theta$ | $2(3/4)^\theta+(1/2)^\theta$ | $2(1/4)^\theta$ |

The long column dominates the spoke column. We may mix the two rows. For any weights on spoke and side with spoke weight at least $2/3$, A averages at least $2^{2w/3}$ by weighted AM–GM. With spoke weight at most $2/3$, B does at least as well relative to this target. Indeed at the endpoint $2/3$ the average is
\[
  \tfrac12\,2^w+\tfrac12(4/3)^w\ge(8/3)^{w/2}\ge 2^{2w/3}
\]
using $(8/3)^3>16$. A mixture therefore reaches the threshold in both columns, by separation of a line segment from the upper quadrant. This proves achievability at $R_E=\log_2 3-2/3$, $R_L=\log_2 3$. For the early date alone, mix A with probability $2/3$ and B otherwise. The probability of some feasible extension is at least $5/9$ on every line. Product trials and the same union bound give the early-only rate matching the [weight bound](campaign58_reverse.md#a-saving-from-joint-refinement).

**Converse.** Give probability $2/9$ to each spoke and $1/9$ to each side. Each omitted triple allows a set of requests of probability at most $1/3$. Conditioning the prior on that set costs at least $\log_2 3$ in relative entropy, with equality only on a full-mass set with posterior equal to the restricted and renormalized prior. Since $I(X;P,Q)$ averages these divergences, at the optimal terminal rate every positive-probability leaf has equality. Its triple is either $cef$ or one spoke and one side. The latter gives posterior spoke probability $2/3$, the former zero. The prior forces the latter throughout.

Given a parent the probability of a spoke is thus still $2/3$. The four free points can support either two spokes and one side, or one spoke and at most two sides that appear **with that spoke in a triple**. Hence
\[
 H(X\mid P)\le h_2(2/3)+2/3,\qquad
 H(X)=h_2(2/3)+\log_2 3.
\]
Here $h_2$ is binary entropy. The channel characterization proves the required lower bound. Restricting to these six requests in the lower bound is legitimate. Doing so in the finite upper bound would miss some long lines.

## The Pappus installation

Buy one uniformly chosen radius of three sites. Of the six free sites, omit a uniform entire radius with total probability $1/4$. Otherwise omit a uniform triple meeting both free radii. All such triples are noncollinear. A same-radius pair is available under two parents out of three. When available it is omitted with probability $1/8+(3/4)(3/18)=1/4$. An exceptional line always retains one cross pair. This pair is omitted with probability $(3/4)(4/18)=1/6$. Singletons follow from the same-radius cases and the whole-plane request is automatic.

Therefore $g_x$ is $(2/3)(1/4)^\theta$ or $(1/6)^\theta$. Both are at least $(2/3)^{1-\theta}(1/6)^\theta$. This attains both individual count bounds in exponential rate. In both installations the operations and protection rules are fixed. The difference is which optimal completions can coexist under a common prefix when the sender is allowed a small overhead at the last date.

## A small relative overhead still costs exponentially more

The rate construction permits $6^n$ times a polynomial. Suppose instead $L_n\le(1+\eta)6^n$ on the Pappus installation. Even as $\eta\to0$, the early base must be at least $3^{2/3}>2$.

Take independent uniform requests among the 18 lines. Fix all except coordinate $i$ and count leaves serving those fixed requests. At least six must remain, with expectation at most $L_n/6^{n-1}$ since each leaf covers at most three lines per coordinate. With probability at least $1-6\eta$ exactly six remain. On such a good slice the R and T partition of [the exact proof](campaign58_reverse.md#the-nine-site-comparison) is compulsory. The posterior request given a particular leaf on this slice is uniform over its three lines.

Set $w=3^{2/3}$. For each coordinate parent assign the following weights on its possible good requests, zero elsewhere.

* Give each pair on an intact radius weight $w$.
* For occupancy $2,2,2$ give each exceptional line weight one.
* For occupancy $3,2,1$ let $c$ be the singleton. A T triple uses two lines through $c$ and one other. Give the first kind weight $\alpha=2/3^{1/3}$ and the second kind $\beta=w/4$ whenever viable. There are at most three and four such lines respectively. Indeed among the six pairs across the first two radii, two already lie on lines through $c$.

Total weight is at most $6w$, since $3\alpha+4\beta=3w$. On every good slice half the requests are served by R triples, and every T triple has weight product one since $\alpha^2\beta=1$. Thus conditional on a good slice the average log weight, using the assigned parent for each request, is $\tfrac12\log_2 w$. Nonnegativity of relative entropy against the normalized weights yields
\[
           H(X_i\mid P_i,\mathrm{good})\le\log_2(6\sqrt w).
\]
Here the weights depend on the parent, so averaging over slices needs no knowledge of the other requests at the receiver. Budget a binary indicator and the full $\log_2 18$ on the remaining slices. For $6\eta\le1/2$ the independent-coordinate bound gives
\[
 \frac{\log_2 E_n}n\ \ge\
 (1-6\eta)\frac23\log_2 3-h_2(6\eta).
\]
The sharp price with vanishing relative overhead remains open. In particular exponential rates alone cannot answer whether a few extra late histories suffice.
