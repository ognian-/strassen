# A lost triangular cell, a paid phase and a sharp drift angle

[Plan](fiftysix/sensor_plan.md) · [Related tariff](campaign56_motionswitch.md) · [Classifier](fiftysix/lagcell.py) · [All counts and separating dates](../artifacts/campaign56/lagcell.json) · [Tests](../test_composition56_lagcell.py)

On the first incompatible three-cell demands, a single cyclic imaginary lag replaces the missing orientation. A first-letter mark restores the based order. Across **all** nine-step tables the same lag does much less. Even the complete marked power leaves 20 based and four free count classes where whole-cell loss is fatal. With that power three fixed yes/no date readings resolve all based ambiguity, two all free. Site readings robust against whole-cell loss cannot reduce those two numbers on this family.

## Why the first triple is different

In the [LV private-menu obstruction](campaign55_motionsummary.md#why-three-menus-pass-the-pair-test), twenty banks of three menus meet every compulsory pair. All fail an actual triple among $(1,28,37)$ and $(10,19,46)$. Recall that the first uses the three circuits $END,NDE,DEN$ at the origin and the second $EDN,NED,DNE$, where $E=(1,0),N=(0,1),D=(-1,-1)$. Each table has precisely the six orders of its three circuits. Omitting one cell contracts that circuit. The two remaining circuits have only one cyclic order, giving no free distinction. This happens even with all other punctures.

Identify each step with a complex velocity $v_j$. The cyclic lag at one is
$$
 R=\sum_{j=0}^{8}\overline v_j v_{(j+1)\bmod9}.
$$
By multiplying the finite velocity polynomial with its conjugate on the ninth roots, $R$ is a coefficient of the circular power spectrum. Direct summation on the first triple gives $(-6,3)$ and $(0,6)$ as real/imaginary pairs, three orders of each kind. The second triple gives their conjugates. A common rotation of the velocities cancels. Unknown time origin also cancels. Charge one bit reporting the separating side of a threshold on the calibrated imaginary channel, correcting the sign using the known count table. Marking which first direction occurred costs two fixed bits and determines the exact member of that three-element rotation orbit. If the mark is unavailable, the cyclic statistic alone cannot separate those three alternatives.

Allow a different operation, **drift in the lag measurement**. On the first triple read $\operatorname{Im}(e^{i\theta}R)$ with $|\theta|\le\epsilon$ and an additive error bounded by $\eta$. The second triple reverses the sign convention and permits the same error interval. For $0\le\epsilon\le\arctan(1/2)$ the largest reading on the first orientation before additive error is $3\cos\epsilon+6\sin\epsilon$. The smallest on the second is $6\cos\epsilon$. Therefore exactly the following bounds admit a robust common threshold,
$$
 \epsilon<\arctan(1/2),\qquad
 2\eta<3\cos\epsilon-6\sin\epsilon.
$$
Equality permits a shared receipt. Larger angular allowances retain that obstruction. In particular at zero drift additive errors strictly below $3/2$ work. This is the [LV lag calibration](campaign55_motionmarks.md) transported to real triangle order, with the sign, gap and mark costs recomputed.

## All tables under sequential losses

The reader sees counts, commits to a subset of the 24 inner locations with copies, then suffers one reported copy erasure and one reported entire-cell loss. A separate spectral or dated reading is purchased as specified and is unaffected by those site losses. For each table and each observation choice, collapse bounded faces as in [LV](campaign55_motionsummary.md#an-exact-test-for-any-size). Keep collisions only between different targets with identical additional readings. Every set $A$ of unobserved cells permitting such a collision must be hit. Keep the inclusion-minimal obligations.

One site in an obligation cannot survive. Two suffice exactly when each is doubled. Three different sites suffice without doubling. Equivalently after deleting any one site at least two copies in the obligation must remain. These conditions are necessary and sufficient jointly, since all losses are reported. The solver tries minimal two-hit subsets and then enlarges only inside still-tight obligations. An enlargement elsewhere cannot save a required duplicate or increase the number of hits on a two-hit obligation. Two copies per site suffice when feasible.

| Purchased reading in addition to counts | Based impossible | Free impossible |
|---|---:|---:|
| None | 416 | 128 |
| Imaginary cyclic lag at one | 344 | 12 |
| Complex cyclic lag at one | 344 | 12 |
| Entire cyclic power | 344 | 12 |
| First letter and imaginary cyclic lag | 150 | 12 |
| Complex **marked** lag at one | 104 | 8 |
| Entire marked power | 20 | 4 |

For the finite controls the extra readings here are exact. Every other class of the 1,076 is already resolved without any site. Every failed class has a **singleton** obstruction. The marked lag omits the wraparound term, so acquiring it requires a registered beginning. This explains why testing only its cyclic counterpart misses the additional improvement. The complete powers are measurement choices with their own costs, not free side information in the [installation price](campaign56_motionswitch.md).

## The minimum additional dates

With the complete marked power paid, take any colliding pair. Record the positions at which its steps differ. To test the full reader as well, keep the pair only if some entire-cell loss hides it even with every other inner site present. The two families of position masks coincide, six masks for based and two for free. They still coincide for binary questions “was the letter at position $j$ equal to $a$?”, with nineteen and five masks respectively. A fixed panel must hit each mask. Enumerating all smaller panels gives the following exact numbers.

| Target | Full letters, minimum dates | Attaining panels | Binary questions, minimum count | Attaining panels |
|---|---:|---:|---:|---:|
| Based | 2 | 12 | 3 | 336 |
| Free | 1 | 4 | 2 | 80 |

Using zero-based dates, 0 and 2 work for based recovery, just 2 for free. The first minimum binary mask for based is 97 in three bits per date ordered $E,N,D$. Ask about $E$ at date 0, $D$ at 1 and $E$ at 2. Dropping the first question leaves mask 96, sufficient for free recovery. This explicit reverse failure of the site method depends on the allowed loss and supplemental observable. It leaves open adaptive address choices, imperfect marked powers and joint coding of all services.
