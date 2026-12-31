# LX · What must be renewed when a reference changes?

[Question](campaign60_plan.md#what-are-the-new-deep-connections-between-the-recurring-lines-that-the-past-campaigns-revealed) · [Predictions and corrections](sixty/renew.md) · [Actual finite corners](sixty/renewflags.py) · [Planes, signs and installed panels](../artifacts/campaign60/renewflags.json) · [Independent tests](../test_composition60_renew.py)

The forty polarizations give an exact price of **40, 42, 60 or 80 references** as zero through three complete line groups can go missing. On a single flag the character alone costs three incident references if the bases are hidden. Repeating those three readings on both sides of paired trials identifies the population frequencies of four kinds of reuse. If the goal is only a particular population coefficient, even that price can drop.

* [The paired clock and the marked braid](campaign60_renewclock.md) recover one missing classification at a sharing rate of $1/256$ and give a new date for choosing a pilot on the four marked knots.
* [Two reductions of a gallery product](campaign60_renewgalleries.md) distinguish knowing both local answers from having one installed observer. The real, signed comparison has a sharp failure threshold even with arbitrarily many scalar readings at one unknown chamber. [Moving that chamber](campaign60_renewmotion.md) restores the comparison in three adaptive readings if the device may pause, four if it must move.
* [Three paid dates on the Pascal files](campaign60_renewdates.md) show that hiding the order of service puts a five-load menu back on the lower envelope. A single seat for an inactive label removes it again.

## Two different references on the local flag

Start from [the forty Lagrangians in the LIX normalization](campaign59_jacobi.md#closing-the-finite-normalization-question) of $V=\mathbb F_3^4$ with the standard symplectic form. The 40 one-dimensional subspaces $U$ each lie in four Lagrangian planes $L$. There are 160 flags $(U,L)$. Retain the two nontrivial additive characters. Fix a direction on a line and extend it to an ordered basis $u,v$ of $L$. In another plane on this line choose a partner $w$ with $\omega(v,w)=1$. This gives the quotient basis $v,w$ on $U^\perp/U$. All choices in the receipt are given in the original four coordinates.

First allow a reference to a **stabilizer action**. Its diagonal signs and the character are read in the actual invariant subspace of dimension three. In the adapted coordinates an element takes
\[
 u\mapsto a u,\qquad v\mapsto b u+d v,\qquad
 w\mapsto (bz+ay)u+dzv+d^{-1}w .
\]
Here $a,d=\pm1$ in the field and the fourth-column shear parameter omitted from this display acts trivially on the quotient. Projecting the image of $jw$ onto $d^{-1}jw$ in the Weyl basis gives exponent $-zj^2/2=zj^2$ in $\mathbb F_3$. The full sign in the chosen representation is $\chi(a)\chi(d)$, where $\chi$ is the quadratic character. The code checks the determinant in the actual fixed basis of each plane, every projected exponent, and all 160 choices of flag. The unused shear has multiplicity three. This accounts for $160\cdot324\cdot3$ coset positions. On half the elements omitting the line sign would give a wrong scalar.

As a calibration control, allow an unknown stabilizer sign law $\chi(a)^r\chi(d)^s$ on this flag and an independent choice of character. A normalized nonzero coefficient at $j=1$ gives one sign and one third root, distinguishable since their orders are coprime. A single reading sees at most four of eight cases. Of 66 pairs of distinct settings $(a,d,z)$, exactly 24 separate all eight. One can reverse each diagonal separately and use $z=1$ at least once. If the historical sign law is already installed, one such nonzero phase suffices. The two independent sign choices here are local alternatives for calibration. They need not extend to an action on all the planes.

## A paid comparison between planes

Now hold the historical sign law fixed. Allow only the **corner normalization** as a reference. There is no additional look at a stabilizer coefficient. A fresh epoch may change the sign of the fixed basis on every plane and may conjugate the additive character. The physical plane and its incidence stay fixed.

Write $b_L\in\mathbb F_2$ for the basis reversals and $t\in\mathbb F_2$ for character conjugation. In LIX the scalar multiplying $E_L E_M$ to form the coherent operator $C_{LM}$ is $s_{LM}G^d$, $d=2-\dim(L\cap M)$, with $\bar G=-G$. Compare the new scalar with this particular archived scalar. Its ratio is a sign, with bit
\[
                     b_L+b_M+dt\pmod 2 .
\]
A reading buys that sign for two distinct incident planes. Thus $d=1$. The underlying raw corner in each epoch uses that epoch's character. This contract does not divide operators belonging to different central characters. Comparing a **composition** of already corrected corners would instead always report success.

On every triple of distinct planes through a common $U$ the three bits sum to $t$. The calculation checks all 960 ordered triangles by summing the uncorrected Weyl products. Among the 27 contributing pairs on each triangle the three residue counts are $(9,0,18)$ or $(9,18,0)$, 480 of each. Both signs of the normalization really occur. The triangle recovers the conjugation even if each absolute basis orientation is unavailable.

On a single $U$ take the four incident planes as vertices. One needs at least three readings just to obtain $t$. A graph with one or two edges is bipartite, so a change of $t$ can be absorbed on one side. Full recovery of the four-plane corrections costs four via a triangle and one attachment. More generally let $\delta=2e+r+1$, for $e$ wrong individual readings and $r$ announced erasures. Allow repetitions. Here and below a fixed panel must distinguish histories before a later request is known. Minimum distance at least $\delta$ is necessary and sufficient by erasing and splitting disagreements between two rivals.

| Demand within the four planes | Clean | $\delta\ge2$ |
|---|---:|---:|
| Character alone | 3 | $3\delta$ |
| All corrections | 4 | $3\delta$ |

To tell whether $t$ changed, take any balanced split of the four vertices as the basis change. Exactly the two within-side edges detect the joint change of $t$ and that basis. The three resulting pairs partition all six possible edges, proving the $3\delta$ bound. A repeated triangle suffices for $t$. For the full task repeat each edge $\lfloor\delta/2\rfloor$ times. At odd distance add the three edges at a single vertex. Every cut and the complement of every cut now have the required weight, apart from the empty cut for an unchanged input. In particular every singleton has incident and nonincident weight at least $3\lfloor\delta/2\rfloor\ge\delta$. Losing the entire single group $U$ would disable all these tests.

## Forty planes restore lost flag groups

Require all corner corrections and the basis changes on all seven symplectic generators. For a generator $g$ the additional orientation bit at $L$ is $b_L+b_{gL}$. Hence the answers depend on 39 independent basis differences and $t$. Every one is needed because the available incidence graph is connected and has an odd cycle. On a chosen graph of readings, integrating edge differences along paths recovers every relative basis after $t$ is known. Conversely every component can be rephased separately, and a bipartite graph conceals a change of $t$. Thus a panel succeeds exactly when it is connected and contains an odd cycle. The test verifies both the signs of the seven generators and the span of every requested row on the original labels.

A **line loss** deletes every purchased comparison whose intersection is a given $U$. A corrupted line may change any subset of its replies. Count the number of differing line groups for the same distance test. With individual readings damaged instead, allow repetitions of the same edge as distinct purchases.

| Required distance $\delta$ | 1 | 2 | 3 | 4 | $\delta\ge5$ |
|---|---:|---:|---:|---:|---:|
| Individual readings | 40 | 42 | 60 | 80 | $20\delta$ |
| Whole line groups | 40 | 42 | 60 | 80 | impossible |

**Lower bounds.** Changing one basis alters only incident comparisons. Every vertex therefore needs degree at least $\delta$, and under line damage it needs that many distinct lines. There are exactly four. Rank forces at least 40 measurements. At distance two, 41 readings would give a binary subspace of dimension 40 in 41 coordinates with no weight-one vector. Its sole check must use every position. Yet changing just $t$ gives all 41 ones, which violate that check. This parity obstruction is the extra cost beyond the degree bound.

**Construction.** The receipt records the edge lists $(L,M,U)$ in the original plane order. Decompose the bipartite flag graph into four perfect matchings. Project the first two through their lines to one cycle $H$ visiting all forty planes. The other two give cycles of even length, split alternately into matchings $M,N$ on the planes. A deterministic search found the required decomposition on trial seven. The claims use only the displayed witnesses, independently of search order.

* Add to $H$ the edges $(33,36,21)$ and $(11,21,30)$ of $M$. The result withstands any one missing line. A basis of forty of these 42 readings gives the clean panel.
* $H+M$ withstands any two missing lines. Adding $N$ withstands any three. The calculation removes respectively all 780 pairs and 9,880 triples of lines and tests the rank of the surviving binary rows. [A second check](../test_composition60_renew.py) uses a graph traversal and a two-colouring attempt. Restricting to individual damage gives at least the same distances.
* For **individual** distance five, add another copy of $H$ to $H+M$. If a difference is seen on $H$, it is seen at least twice there because the cycle has even length. If invisible, the only nontrivial difference alternates the basis bits around $H$ and flips $t$. Eight edges of $M$ join like parities and detect it. This proves distance five at cost 100. Concatenate panels of distances three, four and five to realize every higher distance at the degree bound. Repeating readings on the same line cannot give a fifth independent line.

**Changing the target.** A lost plane disables every active edge at that vertex. Its original basis cannot be recovered. If only the surviving planes and transports between them are requested, the very same panels survive every mixture of at most $\delta-1$ announced line and plane losses for $\delta=2,3,4$. For each number $p>0$ of removed planes the calculation tries all such subsets and all $\delta-1-p$ missing lines. The rank is always $40-p$. Smaller line losses follow by keeping the same set of planes. This is a restriction of the target on announced deletions, with no claim about a hidden corrupted plane.

## What are the new deep connections between the recurring lines that the past campaigns revealed?

A triangle can identify the **source of a disagreement** when every endpoint has its own arbitrary sign. On the way to a paired clock this gives a test of partial reuse. In return the clock asks whether one needs to identify the source on each trial at all. The cancellation in [the signed hit test](campaign60_renewclock.md) needs only one edge per side. In the [gallery](campaign60_renewgalleries.md), preserving local signs independently can similarly be cheaper than buying one common observer. On the [three dates](campaign60_renewdates.md), one can distinguish the number of live settings from the number of times they have to be introduced. The next comparison would allow one inactive reference to be kept between frequency windows, then test whether the same physical pair still repairs both after an unannounced change of basis.

## Reproduction and limits

From the repository root in an environment with NumPy and g++ run the seven modules in this order, writing into the same empty output directory.

```sh
mkdir -p /tmp/lx-renew
for panel in renewflags renewclock renewgalleries renewmotion renewjoint renewdates renewphysical
do
    python -B -m "composition.sixty.$panel" --out "/tmp/lx-renew/$panel.json"
    cmp "/tmp/lx-renew/$panel.json" "artifacts/campaign60/$panel.json"
done
python -B -m unittest test_composition60_renew
```

The references, character coupling and incidence charges are explicit experimental choices. The finite computations do not assert a preferred local system, an arithmetic lift outside the stated physical gallery, or a clock distribution for unobserved subjects. Reuse across multiple epochs with strategic changes at unknown times and a joint byte, transition and sweep optimum remain open.
