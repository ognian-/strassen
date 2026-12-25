# Jones objects and legal edits

24 December 2026 · [Accepted LIII scope](campaign53_plan.md#accepted-jones-studies-in-full) · [Variables, degree and RDIC](jones_degree.md) · [Interactive comparison](campaign53_atlas.html) · [Checker](campaign53_pilot.py) · [Exact outputs](../artifacts/campaign53_jones.json)

## Decision

**Accepted in full for LIII under `representations`.** Ask which independent changes of the readings are physically realizable, and what the compiler must retain to predict a later change. Keep [LII's 2,092 signed boxes](campaign52_decisions.md) as a separate pricing problem. Charge both addresses and responses for six erasures, compare a public conditional rule with a transmitted menu, then test seven erasures.

The source is the supplied 24 December handoff `/tmp/jones-objects.md`, *Jones objects · A geometric atlas for the fourteen equations*. Jones here means the Jones–Sato–Wada–Wiens system in [repository order](residuals.py). **Factors and factorization are explicitly excluded.** Use supplied records and declared variations of their inputs. There is no search for new witnesses. This is a scope assessment with a pilot. The corner, edit and memory results below are new deductions for this assessment.

| On the fixed slice $k=0$ | Small real zero from the handoff | [XXII integer zero](campaign22_prices.md#exact-simultaneous-switches) |
| --- | --- | --- |
| Local real coordinates on the success set | 3 unrestricted, 8 one-sided | 7 unrestricted, 4 one-sided |
| Independently variable signed readings nearby, with coordinated real inputs | 14 | 14 |
| Labels isolatable by changing one input by $+1$ or $-1$ | 10 | 11 |
| Largest set of such edits realizing every subset of its labels together | 9 | 11 |

An edit of the real point keeps its irrational offset. The integer column uses a symbolic certificate throughout. The numerical coincidence of eleven free dimensions and eleven possible independent edits has two separate proofs.

## What the handoff gets right

Fix $k=N-2$ with $N\ge2$ and let $F=(Q_1,\ldots,Q_{14})$ on the other 25 nonnegative inputs. The target is $F=0$, or equivalently $P=N$ for $P=N(1-\|F\|^2)$. The level $P=0$ has energy one. Positivity on integer inputs forces success, while real positivity only requires energy below one.

Only $Q_3=A-f^2$ and $Q_5=B-o^2$ use $f,o$, respectively. Here

$$
 A=16(k+1)^3(k+2)(n+1)^2+1,\qquad B=e^3(e+2)(a+1)^2+1 .
$$

Write $\xi$ for the other 23 coordinates and $R$ for the other twelve readings. The inverse to retaining $(\xi,\tau,\sigma)=(\xi,Q_3,Q_5)$ is
$(f,o)=(\sqrt{A-\tau},\sqrt{B-\sigma})$ for $\tau\le A,\sigma\le B$.
Nonnegativity fixes the branches. On the zero section both radicands are positive and $\operatorname{rank}DF=2+\operatorname{rank}DR$ by the two private pivots. On integer inputs the two radicands must separately be integer squares. Use the original chart at either zero input where a square-root derivative diverges.

On the `almost(True)` line varying only $o$, all other readings vanish and $B=4\,456\,449$. At $2111$ and $2112$ the signed readings are $128$ and $-4095$. Thus this line has one real zero $o_*=\sqrt B$ and no integer zero. Its displacement to the root is $|Q_5|/(o+o_*)$. The base `almost(False)` fails only $Q_{11}$. Neither fixture determines the rest of the slice.

The Euclidean input metric in the interior of the chart is

$$
 \|d\xi\|^2+\frac{(dA-d\tau)^2}{4(A-\tau)}
             +\frac{(dB-d\sigma)^2}{4(B-\sigma)} .
$$

Setting $d\tau=d\sigma=\tau=\sigma=0$ recovers the handoff's metric on the zero graph. Residual norm measures vertical distance to the horizontal section in the product space. An invertible row change $F'=LF$ preserves the zero set. To preserve squared residual length use $W'=L^{-\top}WL^{-1}$. A rescaling by $1000$ multiplies the affected unweighted squared contribution by $10^6$, and mixing rows can change the failure labels.

## Two local charts, including the boundary

Use the [original equations](residuals.py) and keep $k$ out of every minor. The following column strings give the order of the input derivatives, with `l` denoting $\ell$.

* At the small real zero, the minor on `aefhjlmnopquvx` is $163200\,o_*$. Deleting rows 3 and 5 and columns $f,o$ gives determinant $2400$ by integer elimination. The two missing pivots are $-34$ and $-2o_*$. The [checker](campaign53_pilot.py) computes the reduced determinant and checks the full minor at four integral values of $o$. Only the $o$ column depends on $o$. The remaining inputs are `wyz` and the eight zero inputs `bcdgirst`.
* At XXII's all-success point use `hjfeoxrvmlcnsp`. The first two columns give determinant $-1$ on rows 1 and 2. In the remaining rows eliminate in order $10,9,14,12,3,4,5,6,7,8,11,13$, using columns $\ell,m,p,n,f,e,o,x,r,v,c,s$. The respective pivots are
  $-1,-2a,-6,-1,-34,-1,-2o,-2x,32r y^4(a^2-1),1,-2u(x+cu),8a-17$.
  Each is nonzero by [XXII's assignments](campaign22_prices.md#exact-simultaneous-switches), including $u>1$, $r>0$ and $a>2^{180}$. The remaining inputs are `adquwyz` and the four zero inputs `bgit`.

In both cases **all fourteen pivot inputs are positive**. Extend the polynomial map to an open real neighborhood and use the inverse function theorem on the map sending inputs to $(F,\text{remaining inputs})$. Shrink the neighborhood to keep the pivot inputs and the other positive inputs positive. The orthant cuts only the displayed zero inputs. Consequently the two success sets locally have the form $\mathbb R^3\times[0,\infty)^8$ and $\mathbb R^7\times[0,\infty)^4$ at their respective origins, after translating the unrestricted coordinates.

This also gives actual local incidence geometry. For each subset $I$ the equations $Q_i=0$ for $i\in I$ cut codimension $|I|$ in this chart. All $3^{14}$ sign patterns occur locally. A sufficiently small box in the fourteen readings lifts with the eleven remaining inputs fixed. Its faces fit together by the same inverse. This is a **continuous** construction. It neither preserves integrality nor supplies edges for an input edit graph. The abstract order complex of all subsets has a cone point at the empty set and gives no global topology of the success set.

## A sharp bound on changing one input

Start from an all-success setting. A label is **isolated** if precisely that equation fails after one allowed move. For a cube of dimension $d$, choose $d$ distinct inputs, a fixed signed unit change on each, and a distinct label for each. Applying any subset of the changes must fail exactly the corresponding subset of labels. We count the dimension of this cube and keep orientations in the evidence.

**At most eleven labels can be isolated on any fixed slice**, even allowing an arbitrary nonzero change of one input that stays nonnegative.

1. To change $Q_4$ one must change one of $n,p,q,z,e$. Respectively this also changes $Q_3,Q_{12},Q_1,Q_2,Q_5$. The two nonlinear dependencies are strictly monotone on the nonnegative axis with the other inputs fixed.
2. If $e>0$, touching $a,y,x$ to change $Q_6$ also changes $Q_5,Q_8,Q_{13}$ respectively. Touching $a,\ell,m$ to change $Q_9$ also changes $Q_5,Q_8,Q_{12}$. Thus $4,6,9$ are unavailable.
3. If $e=0$, success in $Q_4$ gives $n=p=q=z=0$, and $Q_1$ gives $h=j=0$. Now $w,g$ have no effect on $Q_1,Q_2$. Moving $h$ or $j$ affects both since $g(k+2)+k+1>0$. Moving $q$ or $z$ affects $Q_4$. This time $1,2,4$ are unavailable.

**Attainment.** The following $+1$ edits at XXII's all-success point act on separate equations. Here $o_0$ is the archived integer, distinct from $o_*$.

| Input | $w$ | $g$ | $f$ | $o$ | $r$ | $v$ | $i$ | $c$ | $b$ | $s$ | $t$ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Label | 1 | 2 | 3 | 5 | 7 | 8 | 10 | 11 | 12 | 13 | 14 |

Each selected input occurs only in the indicated residual. The first four changes give $9,14,-35,-(2o_0+1)$. The next four give $16(2r+1)y^4(a^2-1),1,a-1,-2u(x+cu)-u^2$. The last three give $6a-10,8a-17,6a-10$. All are nonzero and independent of the other chosen edits. This gives a full eleven-dimensional cube of **2,048 actual integer settings**. The checker verifies the private inputs and replays the $1,024$ corners without the $r$ edit. The $r+1$ formula proves the other half. XXII's own switch for 7 resets $r$ to zero and would be the wrong unit edit.

**The smaller point.** Exhaust all legal signed unit changes at the real zero. The only isolated labels and their moves are

| Label | 1 | 2 | 3 | 5 | 7 | 8 | 11 | 12 | 13 | 14 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Move | $w\pm1$ | $g+1$ | $f\pm1$ | $o\pm1$ | $u-1$ | $v\pm1$ | $c+1$ | $b+1$ | $s+1$ | $t+1$ |

For $o\mapsto o_*+j$, $j=\pm1$, the change $-2jo_*-1$ is nonzero by irrationality. All other tests are integers after substituting $o_*^2=B$. The moves for 7 and 11 together give only 7 since $cu=0$ at $u=0$. Thus ten labels are individually available, yet the maximum cube dimension is **nine**. Either omission works in all sixteen choices of the other signs. The checker tests $32\cdot512$ corners with repeats. This number counts checks, unlike [XXII's $16\,384$ distinct masks](../artifacts/campaign22/all_masks.json).

## The same missing square measures the cost of forgetting

The handoff's integer pair $f=16,18$ on `almost(True)` has the same failure set $\{3,5\}$, but $f+1$ separates it. The two signed readings of $Q_3$ already differ. A stronger control comes from **the same two inputs $c,u$ that defeated the square above**.

Take `almost(True)`, fix any one of the displayed choices of $o$, and put $c=j\ge0$. Compare $u=0$ with $u=1$. The rows other than 5, 7 and 11 vanish. For $D=B-o^2$,

| Point | $Q_5$ | $Q_7$ | $Q_{11}$ | Energy |
| --- | --- | --- | --- | --- |
| Before, $u=0$ | $D$ | 1 | 0 | $D^2+1$ |
| After, $u=1$ | $D$ | 0 | $-j(j+2)$ | $D^2+j^2(j+2)^2$ |

Indeed $a=x=1$, $d=0$ and $a+u^2(u^2-a)=1$ at both ends. Thus **all fourteen signed readings**, energy and mask are identical before the move for every $j$. For $o=0$ this is entirely integral. For $o=o_*$ it is the real square of the [figure](campaign53_atlas.html) at $j=1$.

* On the real two-input plane $o=o_*$ with the other inputs fixed, success requires $u=1$ by $Q_7$, then $c=0$ by $Q_{11}$. Along $u=0$ the vertical distance is always one, the input distance to the unique zero **in this plane** is $\sqrt{1+j^2}$ and the shortest signed unit path takes $1+j$ edits for integral $j$. This makes no assertion about shorter paths leaving the plane.
* On $0\le j\le M$ integral, $M\ge1$, with the starting readings public and no reread, the next mask costs exactly **one fixed-width bit**, namely $[j>0]$. The next signed vector or energy costs exactly **$\lceil\log_2(M+1)\rceil$ bits** because $j(j+2)$ is strictly increasing. Storing $j$ attains the bound. A fixed edit needs no address. A disclosed active-face flag for $c$ would already answer the mask question. It would leave all positive $j$ merged.
* At $u=0$ the right derivative $\partial_u Q_{11}=-2j$ recovers $j$ exactly. The energy has zero first derivative and second derivative $8j^2-4$ there. This follows by expanding $Q_7=1-u^2$ and $Q_{11}=4((1+u^2(u^2-1))^2-1)+1-(1+ju)^2$. A derivative of one named reading and a derivative of the sum of squares give different information.

**A shortest two-step test.** Set $o=0$ and compare $j=1$ with $j=2$. All starting zero inputs coincide. Every legal single signed unit move with $k$ fixed gives the same mask on both. A move outside $u$ leaves $cu=0$, and $u+1$ makes $Q_{11}$ nonzero for both. The legal first moves also coincide. Now apply $c-1$ followed by $u+1$. The resulting masks are $\{5\}$ and $\{5,11\}$. This proves minimal length two for the mask observer. A signed observer separates the pair in one step.

### Why the compiler belongs in this test

In the [arithmetic graph](residuals.py), the sole consumer of the load $c$ is the product $cu$. With $u=0$ every **computed** gate is identical across the family. The raw input itself is outside that observation. Changing $cu$ to $c(u+1)-c$ leaves all fourteen polynomials and their derivatives unchanged while making one computed intermediate equal to $j$ before the edit. The shared arithmetic count rises from 120 to 122. The program still has to retain the intermediate or its relevant bit. A free reread would eliminate the need for retained advice. The two-gate addition is a tested construction, with no optimality claim.

If the graph includes inputs and one unit-weight coordinate per computed gate, the squared length of a unit tangent in the $c$ direction at $u=0$ changes from 1 to 2. Only the added product has a nonzero $c$ derivative among these gates. The intrinsic input length stays one. This is a metric effect of the representation even though the residuals and their derivatives agree.


For either graph introduce one signed variable per arithmetic gate and an equation $v_i-\phi_i=0$ in evaluation order. The gate block of the Jacobian is unit lower triangular. Substitution gives a unique lift, and eliminating this block leaves $DF$ on the fourteen output constraints. With $m$ gates the rank is $m+\operatorname{rank}DF$. The lifted graphs have the same input dimension. Equality of their induced lengths would need an extra argument.

The [EML lowering](eml.py) already creates a gate $\exp(c)$ on the path to $Q_{11}$. This is injective over the reals. In the code's notation $X(t)=e^t>0$, $L(v)=\log v$ for $v>0$, and $S(v,t)=v-t$ for $v>0$. Hence $G(t)=X(t)-t\ge1$. Addition uses only positive first arguments to $S$, and multiplication expands $(X(s)-G(s))(X(t)-G(t))$ using products of positive quantities. The outer subtraction in multiplication also has a positive first argument. This proves the real domains of those identities. It supplies neither a finite precision code for $\exp(c)$ nor a storage bound. The checker verifies ancestry and [Campaign V's structural counts](campaign5_primes.md), without evaluating the large EML expressions.

## LIII acceptance tests

Make the first question quantitative. **How many input coordinates must change together to isolate the missing labels, and can those changes be reused across the corners of a single cube?** At each supplied point compare the support of a real tangent satisfying $DF\,v=e_i$ (or $-e_i$ with the appropriate boundary signs), a local curve with just that reading varying, and a simultaneous change of a bounded set of inputs by signed units. Count changed coordinates and intermediate observations separately. A mask at the endpoint cannot certify a route with legal intermediate states.

| Work | What would close it | Control and return to other lines |
| --- | --- | --- |
| Object inventory | Export all 26 named inputs, constants, ordered ports including repetitions, shared gate ancestry, fourteen roots and final readout. Verify the two near-solutions. | Use [object per dimension](../poly_complex_atg.md#object-per-dimension) and [IVb](campaign4b.md). Separate arity, boundary ranks, chain and coherence degrees, carrier and Pascal height. Compare signed monomial occurrences with collected supports and bring cancellations back to compiler costs. |
| Fixed slice and incidence | Draw real charts, integer certificates and literal edit edges separately. For each missing direction give a lower bound and a matching move, or state the gap. Test simultaneous realization on shared faces. | Incidence supplies the list of required intersections. The absent $7,11$ square tests whether folds and union calculations silently assume independence. Compare to the $14,11,9$ controls. |
| Charts and distances | Check both inverse compositions with domains, the two integer square obligations, active faces and rank. Transport path lengths and reconstruct endpoint chords. | Retain $o=0$, the adjacent integers, the four XXII unit changes and the row rescaling. Send discrepancies between metric and edit length to the discrete and smooth comparisons. |
| Gate geometry | Replay all input derivatives on direct, shared and lifted arithmetic. Check the lifted rank, duplicated gates and local domain certificates for any numerical EML illustration. | Compare keeping $c$, a derivative, a rewritten gate and a charged reread. Return the measured live storage to the LIII interaction question. Do not equate an operation count with a bit price. |
| Decision sufficiency | Freeze allowed edits, disclosed faces, fees and horizon. Compare present masks, signs, values, first derivatives and energy derivatives for one and two steps. Prove a separating pair and a matching attainable code for each claimed price. | Test the fold and search rules on $c=1,2$ with $u=0$. They agree even on active faces. After $c-1$ and then $u+1$ their masks differ. Ask RDIC and the marked observation lines which physical query can supply the missing distinction and feed its price back. |
| Existing erasures | Finish the six-erasure response charge and seven-erasure test on the original boxes. | Use [LII's panel](../artifacts/campaign52/jones.json). Keep its conditional menus and public information separate from the fixed edit above. |

Keep a record of source, fixed and free coordinates, exact or symbolic values, residual order, chart domain, permitted moves, active faces, units, public data, cost and evidence status. Any proposed comparison of evaluation histories needs an actual sequence of legal rewrites with a common boundary. A graph of gates alone gives no higher cells. Work across $N$ can start later with the direct dependence on $k$ in rows 2, 3 and 10.

## Reproduction

Run at repository root with assertions enabled.

```sh
python -B -m composition.campaign53_pilot | diff -u artifacts/campaign53_jones.json -
python -B -m unittest -v test_campaign53_pilot
python -B -m composition.frontier
```

The pilot replays the archived near-solutions, selected formal switches, small minor, signed moves and $0\le c\le31$ with $u=0,1$. It checks the original and rewritten arithmetic on the latter family, including their $c,u$ differentials. The [tests](../test_campaign53_pilot.py) independently verify the displayed points and shortest mask separator. The optional SymPy test, run for this assessment, checks both symbolic minors and the derivative identities directly from the equations. Open the [standalone figure](campaign53_atlas.html) locally to vary the input and the choice of $o$. The separate XXII all-mask replay uses `composition.twentytwo.all_masks.run({}, None)`.

## Research omissions and constraints

### Policy restrictions

None arose within the requested assessment.

### Interrupted investigations

None.

### Mathematical obstacles

The continuous inverse gives no quantitative radius or edit sparsity. Coordinated edit minima, global connectivity, other singularities and the remaining coupled constraints are open. The two local descriptions do not exhaust the fixed slice.

### Technical limitations

The large certificate stays symbolic. No large EML numerical evaluation, finite precision claim, general live-memory optimum or all-input compiler differential replay is included. The two-direction check only covers the specified family.

### Scope deviations

The user excluded factors and factorization. The handoff excludes witness discovery. The added $c,u$ controls and signed unit changes are variations of supplied settings. The proposed full inventory, transported paths, wider observation tests, other slices and erasure pricing remain prospective. No recurring work is replaced.
