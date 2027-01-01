# Campaign LXI · Which part of the measurement is forced?

[Steering note](steering.md) · [LXI proposal](../../composition/campaign61_plan.md) · [Reproducible pilot](pilot.py)

**Recommendation.** Keep all 58 assignments. Give equal standing to two questions. How does changing the context change the geometry in which a distinction is detectable? Can individually optimal decisions still be taken in succession? Couple the questions on the same examples. A valuable result can be a proof that a proposed geometric transfer is impossible without an extra choice.

This assessment is separate from the closed campaign. The proposal in §§3–5 of the note survives review. Below is a way to make the comparison, and to test how much of it comes from extra calibration. No claim of literature priority.

## Three different control experiments

The [commutant table](../../composition/context/irreducibility_proofs.md) works because nonzero scalars can be divided out and invariant subspaces in this specific representation have invariant complements. With two zero parameters the commutant is already complex but still a real division algebra. At three it is quaternionic. The first nontrivial real idempotent occurs with four zeros.

* Scalar commutant for real parameters requires avoiding every double zero. The retraction in the note gives the four-cube graph, with $32-16+1=17$ independent additive periods.
* Requiring only real irreducibility permits the double and triple zeros. The region retracts to $S^3$. All loops contract. The surviving top class is a separate question.
* Complex irreducibility with complex parameters excludes the double zeros again. The retract has one disk and three circle factors at a time. Each fundamental loop of the torus bounds its own disk. The ordinary real inclusion kills the loop classes.

The last space uses the simplicial complex of allowed zero sets, the four isolated vertices. The reduced forbidden set has a different complex. See the [coordinate complement model in Grbić and Theriault, Definition 2.3 and Theorem 2.5](https://arxiv.org/pdf/math/0601279#page=8) and the [support calculation in poly_complex Theory 70 §5](README.md). The explicit radial retraction in the supplied note suffices here.

For a support $S$ of size $s$, write $d_h$ for the cochain dual to the cell with a disk at $h$ and circles at $S-\{h\}$. Use increasing order. The disk has boundary the circle, so the one relation is the sum of the **corrected** cochains $D_h=(-1)^{\mathrm{pos}_S(h)-1}d_h$ with positions starting at one. Thus this summand is $\mathbb Z^S/\mathbb Z\mathbf1$ in degree $s+1$. The ranks in degrees 3, 4 and 5 are 6, 8 and 3. No cup product or symmetry identification follows just from the ranks.

## One explicit comparison, with a choice that can be changed

Use a real cube cycle $\gamma$. Write $t_i=(1+x_i)/2$, with $x_i\in[-1,1]$. For every $i\in S$ supply an **independent** phase $u_i\in S^1$ and choose two integer winding numbers $a_i,b_i$. Sweep
\[
  F_i(x_i,u_i)=-(1-t_i)u_i^{a_i}+t_i u_i^{b_i}.
\]
Leave other coordinates real, or project to the support. All these laws agree with the original real experiment at $u_i=1$. Every cube edge has at most one variable coordinate, so at most one swept coordinate leaves the unit circle. This is a legal family in the specified complex complement. It produces the cycle $F_*(\gamma\times[T^S])$, with path direction first and phases ordered. It is an additional operation on the controls.

On a forward crossing of $h$, the oriented cylinder maps to the disk with relative degree $\Delta_h=b_h-a_h$. This follows by taking the winding of the outgoing boundary minus the incoming winding. Every other phase contributes its endpoint degree. Bringing the path direction next to the phase at $h$ gives the sign already included in $D_h$. Evaluation is therefore
\[
 \langle D_h,F_*(\gamma\times[T^S])\rangle
  =\Delta_h\sum_{e\parallel h}\epsilon_e
       \prod_{i\in S-\{h\}}\bigl(a_i+\Delta_i t_i(e)\bigr).
\]
Here $\epsilon_e$ is the crossing sign and $t_i(e)$ is zero or one. Equivalently, count signed preimages of an interior disk point and generic points on the remaining circles. The sum over $h$ telescopes on a loop. The formula requires a family with oriented parameters or equivalent signed incidence data. A single physical path cannot supply it unaided.

| Endpoint windings on each axis | What the receiver obtains |
|---|---|
| $(0,1)$ | Exactly the [LX crossing gate](../../composition/campaign60_periods.md) $W(S,h)$. The negative endpoint is marked and fixed. |
| $(1,1)$ | Zero on every gate. The experiment is the ordinary rotation $x_i u_i$. |
| $(-1,1)$ | Twice the counter weighted by the product of the other endpoint signs. This law intertwines $x_i\mapsto-x_i$ with $z_i\mapsto-\bar z_i$. |

For $(0,1)$ the family therefore takes 17 real periods to 17 higher evaluations with an integral inverse after the marking and orientation choices. For instance the two parallel 12 squares of LX have different $W(123,2)$. Their swept degree-four readings differ by one. Ordinary inclusion would miss this distinction. If one of these families has nonzero period, it cannot contract through families filling the path while retaining the phase torus and target complement. This explains how each individual loop can contract while a marked family cannot.

**The price of the choice.** Order the gates by support size and omit $h=\min S$. Their sum relation removes that generator. On expanding the measurement formula, the term of full support has coefficient $\prod_{i\in S}\Delta_i$ and all other terms have smaller support. Singleton counters vanish on cycles. The determinant magnitude over $n$ axes is
\[
 \prod_i|\Delta_i|^{(n-1)2^{n-2}}.
\]
Thus every axis needs a unit winding difference for an integral inverse in this product family. For the centred law $(-1,1)$, a term on $k$ axes has coefficient $\pm 2^k$. Replacing an omitted generator uses only its own support. The matrix is unit lower triangular times the diagonal $2^{|S|}$. This proves the Smith list in the table below. A symmetry requiring opposite endpoint windings forces an even difference. The marked choice avoids that constraint.

| Axes | Rank | Centred raw Smith factors with multiplicities |
|---:|---:|---|
| 3 | 5 | $4^{[3]},8^{[2]}$ |
| 4 | 17 | $4^{[6]},8^{[8]},16^{[3]}$ |
| 5 | 49 | $4^{[10]},8^{[20]},16^{[15]},32^{[4]}$ |

At four axes the centred raw index is $2^{48}$. Dividing **all outputs by four on closed cycles** gives integral values with index $2^{14}$. This recovers the LX index on the gate side. It is different from the dual index $2^{20}$, and the division itself requires a declared readout rule. The complex cellular pairing by itself is unimodular. No gain, bit or hardware price follows from an index alone.

## What survives a change of frame?

A permutation acts on the corrected disk classes by permuting labels and multiplying by the orientation sign on $S$. This follows from permuting the $s-1$ odd circle cells. The real gates only permute. The torus orientation supplies the difference in the swept experiment. Even swapping a pair detects the twist.

Reversing a real sign $j\in S-\{h\}$ takes $W(S,h)$ to $W(S-\{j\},h)-W(S,h)$. Modulo two the lower term can survive, already for a triple. On the complex side, a reflection reverses a circle and its relative disk and consequently acts by a scalar sign on each support. Rotation by minus one acts trivially. Both become identity modulo two. Hence no integral change of basis intertwines the full real action with either of those untwisted complex actions. Passing to the quotients by lower supports or marking a reference is consequential. The [eleven-dimensional trace mismatch and ordered commutator](../../composition/campaign60_periods.md) remain controls. This construction transports additive periods only.

## Predict a decision before searching

Here is a **proposed coupling** to the real [installed product convention](../../composition/campaign60_lieproducts.md). Work over the rationals with eight diagonal products retained. Use $J=E_4E_5$ and $H=J\Omega=-E_6E_7$. Couple two oriented pair readings on 45 and 67 to those two outputs, with public initial signs. A sign reversal at axis four lifts either to a rotation or to a reflection. On the higher pair classes the former preserves both signs, while the latter flips just 45. Up to overall sign, the possible targets are $J+H$ and $J-H$. **The assignment from measured pair to output is additional data.** The topological experiment alone does not impose it.

On the actual matrices each target has two disjoint skew edges, with disjoint halves for the two targets. One edge needs one extra product modulo diagonals, using $(x_i+x_j)(y_j-y_i)$ and the retained diagonal terms. Taking one row and the other column per edge gives a rank lower bound unaffected by diagonal completions. A known target thus costs two. The two together span $J$, which has four edges and needs four products.

If $k$ of the extra products must be purchased before the lift is known and later additions are possible, the sharp worst total for $0\le k\le4$ is
\[
  2+\lceil k/2\rceil .
\]
Indeed two completions of size at most $c$ sharing the $k$ purchases give a union of size at most $2c-k$ that must cover both targets. Split the first $k$ purchases as evenly as possible between the two edge sets to attain the bound. Count even unused purchases. This is a new conditional deduction on an old bank. A prospective test would hide the lift on the rectangular rotation experiment and predict the first unavailable intermediate. Repeat with just the final scalar requested.

## Where the arithmetic can choose between laws

**Proposal for the Pascal and Gaussian lines.** Derive an ensemble of directions from the [square and hexagonal unit planes](../../composition/campaign60_lie.md) in the order. Include all 28 coordinate planes, including the 21 missing the identity. Fix local angular zero on a unit ray in each plane. At norm 13 a square plane supplies eight vectors and a hexagonal one twelve. Let $S,H$ count the two types. Uniform plane weighting gives square fraction $S/(S+H)$. Uniform weighting of plane-vector incidences gives $8S/(8S+12H)$.

| Order | Uniform planes | Uniform incidences |
|---|---:|---:|
| Hurwitz | $9/17$ | $3/7$ |
| Integral octaves | $27/35$ | $9/13$ |

On a square plane the normalized fourth cosine moment from $3+2i$ is $-119/169$ and the sixth vanishes. On a hexagonal plane the sixth from $(7+i\sqrt3)/2$ is $253/2197$ and the fourth vanishes. This uses all unit rotations and conjugates. The two harmonics are invariant under the corresponding choices of unit ray and reversal. Measure the height increments, rather than only the quarter-turn sum, of the [Pascal experiment](../../composition/lix_pilot/tetrahedral.md). The multipliers are $1/105$ and $1/252$ at heights four and six. Predict both amplitudes from the order and measure, then infer the mixture blind from one and test the other. Check the all-square control where the laws coincide. A global laboratory frame or the entire octavian shell changes this experiment. Which averaging law a physical readout realizes is still to be determined. Do not equate shell norms with Ulam labels.

On four otherwise interchangeable axes the three perfect matchings form a single permutation orbit. A rule invariant under the full permutation group cannot choose one. Test the actual stabilizer of the marked order and the three permanent generators before treating any pairing of Gaussian directions as forced. A first purchased pair could supply that marking. Preserve the earlier negative controls on held-out waves.

## Keeping both discovery targets active

For each of the six investigations, specify one object, two laws that agree on a defined baseline, the first observation on which they should differ and one prediction returned to the original experiment. Report what had to be marked, even when the prediction works. Keep the 58 assignments and the omissions ledger. Do not count the following pairs of questions as substitutes for one another.

| LXI investigation | Geometric prediction and reverse control |
|---|---|
| Prefixes and active decisions | Does lower-support mixing force a rewrite when a sign is forgotten? Compare histories with unchanged physical stock. Change the stock with the report fixed. |
| Products and galleries | Test the two lifts on the same pair channels. Try to infer the lift from one unavailable intermediate, then erase that intermediate. |
| Jones, union, Hodge, digits and Collatz | Move the control tie through resolution. Predict the first surviving support and its relation. Return the resulting contrast to a legal gate or branch. Require a cycle map for any Hodge claim. |
| RDIC, order and smooth motion | Compare commutant type with existence of a transported idempotent. Return a failure to an angular itinerary with the same early traces. Test actual unit moves in each order. |
| Returns, knots and dynamics | Predict which additive measurements survive a declared lift and test the commutator that none can see. Check marks in the 97-cycle graph separately. Return signed shell moments to Pascal heights. |
| Learning a reference | Ask whether the data identify the endpoint winding law or merely its output on one population. Change the starting mark and test an already purchased receiver. |

## Evidence and limits

The [pilot](pilot.py) constructs signed sums of face boundaries dual to all the labelled gates. It checks integral pairing, the original LX gate matrix at four axes, the relation at each support, permutations, coordinate reversals and Smith factors at three, four and five axes. It also checks the actual diagonal-bank matchings and the two plane-weight predictions. Run from the repository root with its Python dependencies and `PYTHONPATH=$PWD python -B composition/lxi_pilot/pilot.py`. The topological argument is analytical. The finite code checks its induced integer formulas. It does not simulate a physical apparatus, establish a universal comparison, or verify the proposed blind experiments. The LX archive and frontier checks were rerun, not the full research campaign. No tracked files were changed.
