# Piecewise RDIC for Campaign XXIX

21 December 2026 · [Proposal](campaign29_plan.md) · [Pilot](piecewise_rdic_pilot.py) · [Exact counts and transcripts](../artifacts/campaign29/piecewise_rdic_pilot.json) · [Tests](../test_piecewise_rdic_pilot.py)

**Recommendation.** Add two checks to the recurring work. For a route through a controller, record how much it takes to enter and how much is spent on that route. For a recurrence, record the individual parent contributions before collecting equal terms. In both cases we can specify exactly when an observer loses information. Carry those tests into the planned two-reset and Pascal experiments first. Keep the 41 assignments and their existing controls.

The [earlier comparison](../poly_complex_atg.md#7-rdic-metrics-and-spectra) separated dimensions and metrics. [Campaign XI](campaign11_rdic_fox.md) used RDIC for compatible lifts of marked carries. The missing step for [XXVIII restoration](campaign28_digits.md#forced-probes-and-remaining-fees) is to ask when two paths remain interchangeable **after another request**.

## What the continuation actually supplies

I used the [trimmed continuation][pc] and checked the cited files against the pinned public revision. The following claims describe those sources. The budget construction, four-letter calculation and proposed tests below are work here.

* **Occurrences.** [Theory 186][definition] calls psRDIC a piecewise-smooth real-filtered incidence higher-complex chart. Its data include addressed strata, optional integer chain degree, real rank, individual occurrences, freely composable paths, filtration, orientations or local coefficients, declared higher relations and specified observers. In the [disk example][client] the face has degree 2 and rank $3/2$. Three incidences with signs $+,+,-$ into one loop and two ends with signs $-,+$ give six signed paths to one vertex. Their sum vanishes. Keeping just the fact that the cells touch leaves one path and loses the proof.
* **Three distinct tests.** [Filtration][filtration] gives $\nu(gf)\le\nu(f)+\nu(g)$ with slack $1/4$ on one displayed path. The [weighted differential][weighted] instead asks whether signed two-step products sum to zero separately at each endpoint **and total exponent**. Potential differences telescope. In the [counterexample][curved] $T-T^{5/6}$ vanishes at $T=1$ but obstructs a weighted chain complex. On the [quarter grid][diamonds], 85 of 625 diamonds cancel and 540 fail. [Theory 187][novikov] imposes local finiteness in bounded energy for its infinite version. The [Theory 191 adapter][pascal] measures yet another quantity, the rise in valuation from a lowest parent to the sum. A positive rise can occur in an exact recurrence.
* **Choice of metric and observer.** In [the fold example][fold] a naive quotient changes a nonzero Laplacian eigenvalue from 8 to 4. Orthonormal sum and difference coordinates recover 8. A separate lossy example has boundary product 48. [Theory 199][cog] supplies a finite-stabilizer trace construction, with [additional hypotheses][measured] for measured data. [Theory 200][planar] gives a place for the planar standard invariant. A Jones scheduling cost still needs its own proof. In [Theory 242][response], orders $3/2,3,12$ agree upon normalizing the base parameter, and matching sign characters alone cannot identify the covers.
* **Smooth pieces and interfaces.** [Theory 317][smooth] actually checks three holomorphic charts on $\mathbf P^2$, Jacobian composition and metric transport. It distinguishes invertible changes of coordinates from attachment to another stratum. Its chain and form example lives separately on $(\mathbf P^1)^3$. [Theory 318][blind] explains why $L^*L$ supplies too little data to define a complex. In [Theory 321, §2][relation] the condition $B^q R^q\subseteq R^{q+1}$ preserves the entire admissible relation on the specified trace spaces of a piecewise $H^1$ problem. [Unequal lengths][lengths] and [isolated spectral clusters][clusters] need further analytic hypotheses.

The finite controller below takes the occurrence and filtration ideas from 186 and the question about preserving a relation from 321. Its response is genuinely piecewise affine. Its irreversible restrictions have no asserted inverse charts or Hilbert complex. The finite argument stands on its own.

## A piecewise response for a prescribed path

Use the [XXVIII rules](twentyeight/rdic.py). At $K=(S,A_0,A_1,A_2)$ the possible fourth losses are $S$ and restoring row $i$ succeeds on $A_i$. Retain either physical labels or the three sorted roles. A nontrivial restricted base or row-bit predicate $X$, including complements, costs $c=1+|X|+3\,\#\{\text{bases met by }X\}$. Restrict all four sets on each reply. A nonterminal yes uses one reset. With $r$ resets, ordinary optimal cost $f_r$ and yes/no children $u,v$, asking this question requires
\[
 t=c+\max\{f_{r-1}(u),f_r(v)\}.
\]
A terminal costs zero even if the last answer was yes. An unavailable continuation costs infinity.

Consider a prescribed transcript $P$. Require ordinary completion on every branch that leaves it and at its endpoint. Write $t_P$ for the least starting budget and $c_P$ for the sum actually spent on the named replies. If the endpoint must additionally be ready for a continuation requiring budget $z$, then
\[
 F_P(z)=\max(t_P,c_P+z),\qquad
 (t,c)\star(u,d)=(\max(t,c+u),c+d).
\]
Indeed, starting with $B$ suffices exactly when the original obligations fit and $B-c_P\ge z$. Substitution proves the product law and associativity, with identity $(0,0)$ on nonnegative reserves. The breakpoint is $t_P-c_P$. The least entry budget is itself a subadditive filtration with explicit slack
\[
 t+u-\max(t,c+u)=\min(u,t-c).
\]
Thus some of the first route's reserve for other branches can also cover the next obligation.

At fixed input and output types, give two routes opposite signs and compare their formal basis labels $e_{(t,c)}$. Their difference vanishes exactly when the response functions agree on all $z\ge0$. Evaluation at zero recovers $t$ and the eventual intercept recovers $c$. Composition generally depends on order. For example, $(5,1)\star(3,3)=(5,4)$ while $(3,3)\star(5,1)=(8,4)$. The argument uses the independence of formal basis elements directly. No global boundary operators or homology follow.

**Exact restricted test.** At an attained $B$ that admits both routes, write $Z$ for the set of thresholds of legal prescribed continuations from their common endpoint, including ordinary return. A continuation distinguishes feasibility precisely when
\[
 Z\ \cap\ \bigl(B-\max(c_P,c_Q),\, B-\min(c_P,c_Q)\bigr]\ne\varnothing.
\]
This follows by comparing each $z$ with both remaining balances. At lower attained budgets also test $t_P\le B$ against $t_Q\le B$. A difference of formal labels can be invisible on the reachable domain. Even equality on this domain only certifies the named path and budget observer. The other replies, allowed actions, outputs and ties still need checking before merging controller states.

### One reachable reversal

Take physical triple 7480, rows $(8,22,24)$ in zero-based indexing. Start with 65 and one reset. No replies to base 10, base 8 and base 16 cost $10+9+9$, leaving 37. Let $X$ ask for bit 3 of the row index and $Y$ ask for base 4. Restrict the second question to the surviving rows. On two no replies both orders reach the same observation with the same credit. Ordinary completion there costs 8.

| Order | Actual fees | Response | Ordinary, $z=8$ | Next bit required, $z=14$ |
|---|---|---|---:|---:|
| $X,Y$ | $15+10$ | $\max(33,25+z)$ | 33 | 39 |
| $Y,X$ | $11+11$ | $\max(35,22+z)$ | 35 | 36 |

The two responses meet at $z=10$. Requiring bit 4 next, with ordinary completion available on either reply, needs 14. Only $Y,X$ fits 37. Conversely, **equal fees** can hide different entry conditions. On triple 4273 the two orders both spend 13 but require 21 and 24. Both starting balances occur. The [evidence](../artifacts/campaign29/piecewise_rdic_pilot.json) gives masks, replies, root and endpoint for both examples.

### How often this happens

Pool the eight XXVIII tasks at cap 65, with one initial reset. Count once per observation, physical triple, remaining credit, unordered pair of distinct restricted positive masks and fixed reply attached to each mask. Require both orders feasible at some common attained balance, with intermediate and final states nonterminal. Two continuing yes replies are impossible here. Duplicate predicate names inducing one restricted mask count once.

| Physical comparisons | Two no replies | One yes, one no | Total |
|---|---:|---:|---:|
| Eligible | 169,140 | 42,303 | 211,443 |
| Same spend, different entry | 1,005 | 187 | 1,192 |
| Of those, separated at an attained entry budget | 28 | 26 | 54 |
| Same entry, different spend | 39 | 59 | 98 |
| Of those, separated by a legal continuation | 21 | 28 | 49 |
| Strict opposite rankings by entry and spend | 246 | 478 | 724 |
| Of those, reversed with just one order still feasible | 236 | 130 | **366** |

These totals count comparisons. Multiple comparisons may share histories or a controller state. Under sorted roles the last count is 358 in 199,445 eligible comparisons. The [pilot](piecewise_rdic_pilot.py) reproduces XXVIII's 237 extra states for roles and 242 for physical labels, including two propagated splits in each model. No saving in those bounds is claimed.

The search computes $Z$ backwards. Start with $f_r(K)$, then for every available question and either reply include $\max(t,c+z)$ for each child threshold $z$, using zero at a terminal. Each question shrinks $S$, so induction covers all finite transcripts. Keep a shortest example per threshold. A threshold above the largest balance ever attained at that observation and credit can never witness a successful continuation. Comparisons use the full attained sets, including holes. The [tests](../test_piecewise_rdic_pilot.py) independently price the opposite branch at every step of every archived witness.

## A Pascal result for any number of letters

[Theory 191][pascal] assigns degree zero to coefficients, degree one to relations and real level $v_p(M)\log p$ to a coefficient $M$. Its [code][valuation] and [faces][faces] retain parent slots. Measure the jump in units of $\log p$. For positive counts $a_1,\ldots,a_d$, put $N=\sum_i a_i$ and $M=N!/\prod_i a_i!$. The parent where letter $i$ is removed contributes $P_i=M a_i/N$. Write $m_t$ for the number of letters with count $t$. Collecting equal parents replaces $m_t$ occurrences by one summand $m_t P_i$ with $a_i=t$.

**Proposition.** The two jumps are
\[
 J_p=v_p(M)-\min_i v_p(P_i)=v_p(N)-\min_i v_p(a_i),\qquad
 J'_p=v_p(N)-\min_t v_p(m_t t).
\]
Thus $0\le J'_p\le J_p$. The jump decreases **if and only if every distinct count attaining the minimum valuation occurs a multiple of $p$ times**. The loss is at most $\lfloor\log_p d\rfloor$, attained when $d$ is a power of $p$ and every count is one.

**Proof.** Substitute the parent formula in the two minima. The grouped summands still sum to $M$, so their minimum valuation cannot exceed $v_p(M)$. Grouping raises the minimum exactly when each minimizer gains at least one factor of $p$. Evaluating at any old minimizer bounds the increase by $v_p(m_t)$, and $m_t\le d$. For zero counts simply omit absent letters.

With $(1,1,1,1)$ the four contributions of 6 sum to 24 and the binary jump falls from two to zero. With $(1,1,1,3)$ the contributions $20+20+20+60=120$ give a ternary jump of one. After grouping, $60+60$ gives zero jump. This measures cancellation hidden *inside* the grouped contribution. Keeping a labelled fibre alongside an orbit sum allows recovery.

For positive labelled counts of total at most 64, evaluate every sorted tuple and weight it by its number of labellings. Use $p=2,3,5,7,11,13$. The pilot recomputes integer factorials and each parent independently of the valuation formula.

| Letters and primes | Content–prime pairs | Positive jump | Decreased | Fell to zero |
|---|---:|---:|---:|---:|
| Two, all six primes | 12,096 | 2,108 | 32 | 32 |
| Four, $p=2$ | 635,376 | 310,248 | 18,196 | 8,386 |
| Four, $p=3$ | 635,376 | 207,980 | 656 | 408 |
| Four, all six primes | 3,812,256 | 806,614 | **18,852** | **8,794** |

For $p>d$ a drop is impossible. The optional source check recomputes every original two-letter jump. The four-letter result concerns the recurrence summands. It cannot certify any of the [25 deletion minors](campaign28_history.md#pascal-erasure-beyond-equal-contents).

## What are the new deep connections between the recurring lines that the past campaigns revealed?

1. **Start with RDIC, union and fold.** Extend the interval test to two reset credits, including two continuing yes replies. Keep each attained balance and credit attached to its history. For a candidate block, require one ordinary action covering all histories. For each externally forced input and observed reply, restrict to histories where it is legal, then require a single destination containing the whole nonterminal image and compatible terminal outputs. Transfer this test to [union menus 7 and 11](campaign28_digits.md#overlapping-insertion-controllers) at 6,574–6,900 and [one-refill fold](campaign28_geometry.md#which-insertion-is-known-at-initialization) at 314–326. Conversely allow overlapping RDIC blocks as in union. Compare against exhaustive transitions on small roots. One uncovered successor defeats a proposed merger. A state saving requires a complete machine.
2. **Pascal, Work2 and actual multiplication.** Stratify the open four-letter erasure cases by the two jump losses. Test the seven candidate exchanges on each and retain exact minors for every deletion, with the 56- and 102-attachment controls. In reverse use any zero minor to test whether the same jump occurs in an invertible case. This can refute a proposed rank predictor. For [Work2 and the compiler](pascal_routes.md), transport signed, ordered occurrences around a based loop before summation. The triangle circulation preserves a square while visiting an ordered cell twice and its reverse zero times. Test stock and EML reuse by restoring independent input labels and the live owner through both switches. Feed a failed return back as a forbidden identification of occurrences. Only attach a cancelling face after checking its actual boundary.
3. **Selectors, signs and spectral steering.** The [37 selector triples and 15 price vertices](campaign28_geometry.md#a-common-selector-library) give a second piecewise problem. Recover tied physical installations on price walls and test them on the next cut. Use the resulting distinguishing edits to choose continuation tests in RDIC. Conversely, split equal-price installations when one cannot meet the next bill. Apply the same check to a signed phase crossing with Jones rebuild costs. For Walsh or steering, compare the full and folded operators in specified metrics before using a spectral score to order searches. Check the proposed ordering against charged schedules on held-out instances. Keep the native Fox H coefficient and error tests independent of matching sign or valuation data.

Prioritize the first two experiments. Use the selector test to check behavior at ties before attempting a smooth interpretation. Defer analytic transport until actual patch maps, domains and metrics are available. None of the pilot counts improve an arithmetic complexity or controller bound by themselves.

## Reproduction

From the repository root, the default pilot needs only this checkout. The last command optionally compares all six paths, 625 diamonds and 12,096 faces directly to the pinned continuation files, read-only.

~~~
python -B -m composition.piecewise_rdic_pilot | diff -u artifacts/campaign29/piecewise_rdic_pilot.json -
python -B -m unittest -q test_piecewise_rdic_pilot test_frontier test_composition28_digits
python -B -m composition.piecewise_rdic_pilot --verify-source "$HOME/poly_complex/poly_complex"
~~~

[pc]: https://github.com/ognian-/poly_complex/tree/b0b5416e2567c51dce4047d60ee34fdc2055e96f
[definition]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory186-psrdic-definition.json
[client]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory186-psrdic-occurrence-client.json
[weighted]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory186-weighted-incidence-theorem.json
[fold]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory186-fold-weighted-spectral.json
[pascal]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory191-pascal-valuation-rdic-adapter.json
[valuation]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/apoly/theory191_rdic_valuation.py
[relation]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory321-rdic.md
[filtration]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory186-psrdic-filtration.json
[curved]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory186-weighted-flat-curved-clients.json
[diamonds]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory186-weighted-diamond-census.json
[novikov]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory187-novikov-support-contract.json
[faces]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory191-pascal-valuation-curvature.json
[cog]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory199-cog-to-psrdic.md
[measured]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory199-measured-psrdic.md
[planar]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory200-planar-psrdic-theorem.md
[response]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory242-psrdic-response-chart.md
[smooth]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory317-psrdic-sector.md
[blind]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory318-blind-rdic.md
[lengths]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory322-rdic.md
[clusters]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory325-rdic.md
