# A physical insertion and two compulsory return payments

[Plan](campaign63_plan.md) · [Study contract](context/README.md) · [Predictions](campaign63_movement_predictions.md) · [Checks](../test_composition63_movement.py)

## One paid cut without a mark

[Actual boards](sixtythree/movement_cut.py) · [Evidence](../artifacts/campaign63/movement_cut.json) · [Prior anchor](campaign61_movement_sites.md#one-position-with-an-anchor)

**One inserted position suffices on any long line without supplying a marked row, the name of the cut or even the mass of its line.** The designer has the intervals and deliberately exposes a long line. The recipient has the number of inactive jobs separately and anonymous pairs of counts on the active jobs, with no row identified. A second cut and the virtual intersection are unnecessary, including on disjoint lines.

At deficiency three keep the full occupied board with $n$ active jobs and the old omission degree $d$ per active job. At the chosen cut add a site and a job restricted to that site. Extend exactly the intervals incident on the cut. In the new measurement omit this new job and record per old job how many partners can be omitted with it. Taking this count away from $n$ gives $R$. Keep the **joint** multiset $(d,R)$. On a uniform simplification retain the [degree-only inverse](campaign61_movement_sites.md#no-long-line-requires-no-further-reading) without installation. The paid-position protocol signals which of these cases applies by whether a second count was supplied at all.

By the [Hall and support argument](campaign61_movement_sites.md#one-position-with-an-anchor), either long line of the simplification can be exposed. A rank-two set of jobs incident on this cut suppresses exactly the formerly independent pairs contained in its line $L$. Hence $R=M$, the total job mass of $L$, along that line. Elsewhere $R$ is the job's actual parallel multiplicity. We show how to read $M$.

1. For each $(d,R)$ reduce its multiplicity modulo $R$. Any nonzero remainder identifies $R=M$, since outside classes contribute in multiples of their size. If there are no remainders then all jobs of $L$ have the same degree. Indeed any nonempty proper subcollection from one such bin would have positive size below $M$.
2. In that case $L$ consists of lights and shares no point with another long line. To see it, put $T=n-M$ and let $Q$ count pairs on distinct outside points. A job of weight $w$ on $L$ has degree
   $$
   Q+(M-w)T-E,
   $$
   where $E$ vanishes except at an intersection with another long line, where it is strictly positive. There is an exclusive light on $L$. With two lines, contracting an exclusive point on the other leaves at most one heavy among the exclusive points of $L$, which number at least two. With one line, contracting any outsider leaves at most two heavy points of $L$, which has at least three points. The resulting maximum degree on $L$ forces every job there to be an exclusive light.
3. Contract a point of $L$. The rest of $L$ already contributes one nonsingleton class, so there is at most one outside heavy $q$. The values of $R$ greater than one can only be $M$ and $q$. A single distinct value gives $M$. For two different values $a<b$ take the degree of the jobs with $R=b$. Select $M=b$ exactly when this degree exceeds $\binom{n-b}2$. An outside heavy can never exceed that cap. If $b=M$ instead, the excess over the cap is
   $$
   (M-1)T-\binom q2>0,
   $$
   since $T≥q$ and $M>q$. Thus even a larger outsider cannot imitate the line.

Use the [anchored inverse](campaign61_movement_sites.md#one-position-with-an-anchor) at the recovered $M$. This gives the two degrees, hence the [entire triple system](campaign61_movement_singular.md#two-numbers-per-job-globally) up to permutation, from which all three intersection quantities in [LXII](campaign62_movement_mark.md) can be calculated. This proof assumes the interval bound on contractions. No abstract rank-three extension is purchased.

On all three-site boards with six intervals there are 397 full boards. Their 253 exposed lines use 110 remainder tests, 107 single-mass tests and 36 upper tests. For the other outcome let $a$ jobs use $[1,a-1]$ and $b-q$ jobs use $[a-1,a+b-q-2]$. Give the remaining $q$ jobs $[a-1,a+b-3]$. There are $q-1$ private sites. Each side must lose at least one job and at most one of the $q$ may be lost. These conditions suffice by filling the private sites, then both disjoint interiors, with one job on the shared site. The lines are disjoint, with left mass $a$, right mass $b$ and a parallel class of weight $q$ on the right. At $(a,b,q)=(3,7,5)$ the left exposure must pick the **smaller** mass. The verifier inserts the physical site and checks all resulting matching counts. Controls keep equal masses and shared points of weights 1, 2 and 7.

This settles the physical upper question. The anonymous original degree histogram without any additional reading remains open outside the earlier proved cases and finite checks. No lower bound of one insertion follows.

## Removing a supplier before carrying it back

[Ledger](sixtythree/movement_last.py) · [All prices](../artifacts/campaign63/movement_last.json) · [Earlier 128 bound](campaign62_movement_mark.md#the-endpoint-128) · [Ordered return](campaign61_movement_backwards.md)

For both rosters and either service rule **peak 96 is sharp from six through 129 edits**. A route at peak 95, if one exists, needs at least 130. Retain the [six-write route](campaign56_latepacking.md) and the [whole old ledger](campaign61_movement_backwards.md#ledger-without-the-previous-pre-crossing-surcharges), including both possible 208 fillings.

Only terminal 170 and $(b,m,x)=(1,1,1)$ could still meet 129 before new payments. This means a single double, one terminal resident off its old site at packing, and $X$ at 78. If both 79 and 80 ever lose their residents, the [extra singleton and restoration](campaign58_movement.md#where-another-late-backup-is-compulsory) already give two more. Otherwise write $l$ for the only mutable site among 79 and 80. The isolated 81 and 82 continue unchanged. We can waive the extra pre-packing repeat at 211 entirely in this argument.

At packing both $B=\{78,84,211\}$ and $H=\{0,157,184\}$ are **early**. Every position except $X$ meets the packing. Only $B$ can serve 211 there, and only $H$ can serve 157 there. Each is a single physical name. The last-contact proof requires $B$ to be at $l$, then $G=\{0,211\}$ there later. It also requires $H$ there, then a later exit $\{32,157,170\}$ or $\{157,191\}$.

Take the first removal of the packed early $B$ before its required late appearance. In the state immediately after that removal the physical name $B$ is absent, since a write changes just one date. There must already be another supply of 211. This is a singleton or $G$. No such supply was present at packing. The write of $G$ paid by the later last-contact test **cannot** pay this bill. That write must occupy $l$ continuously up to the last $G$ state. The intervening last $B$ on the same slot precludes this. This argument includes replacement on the vacated early slot itself and needs no claim about how long 211 stays early.

Apply the same reasoning to 157 when the packed early $H$ first leaves. Its alternatives are its singleton and the two exits. The paid last exit at $l$ must likewise come after the intervening $H$. This is a second new payment. No supplier pays for both. They concern different masks from the repeated 84 and 184 singletons. The terminal-170 first-replacement list meets neither set of alternatives. The original chain section supplying 157 and 211 was paid before packing, and the crossing and displacement payments involve other masks. The two payments therefore add to 128 independently of the earlier argument. The same proof would need another test at two mobile suffix slots because an early replacement could then persist at a different late position.

This is the reverse of the one-cut recovery above. There the designer has to expose the right flat but marking its name turns out to be free. Here knowledge of a supplier name cannot make its earlier and later uses continuous. Erase the date of the paid occurrence of $G$ or of the exit and both lower charges can be missed.

## Initial advice and two paid renewals

Reuse the [same sellers and laws](campaign62_movement_mark.md#buying-another-checkpoint). In particular there are 136 allowed failure sets, never simultaneously losing the final two sellers. Keep one checkpoint. If service is still live at either date $a,b$, the set changes according to the given law and the new set is disclosed. Issue an optional replacement at price $f$ for any future checkpoint including the current position. Only interruptions after this action pay for it. No initial advice is renewed free before $a$.

Set $F_b(T,k)=\max_{i≥b}V(T,i,k)$ for the original interruption bill $V$. At the earlier endpoint $l$ of either interval $[l,d)$ compute
$$
 F_l(S,k)=\max\left(\max_{l≤i<d}V(S,i,k),\
   \max_{T\sim S}\min\big(F_d(T,k),f+\min_{j≥d}F_d(T,j)\big)\right).
$$
Use $(l,d)=(a,b),(0,a)$ in that order. This backward induction is exact since the incoming set and checkpoint determine all next choices. At date zero evaluate the full matrix before choosing the initial checkpoint, a pair of checkpoints reached by a bit about that initial set, or one per set. A named bit can ask only whether one chosen seller has failed.

| Dates | Fee | Law | No advice | Named | Any bit | Full |
|---|---:|---|---:|---:|---:|---:|
| 8,11 | 0,1,7 | all | 62 | 62 | 62 | 62 |
| 6,11 | 0,1 | all | 62 | 62 | 62 | 62 |
| 6,11 | 7 | one flip | 64 | 63 | 63 | 63 |
| 6,11 | 7 | one move or reset | 64 | 64 | 64 | 64 |
| 9,12 | 0,1,7 | all | 67 | 65 | 65 | 65 |

The one bit can always be implemented here by asking about seller 8 whenever it helps. Adding the first option at date eight removes even the full-advice benefit of the free option at eleven alone, where prices were 73,67,65. In reverse, delaying both renewal dates by just one restores two units of initial information value even when both renewals are free. If the sender charges for sending the initial bit regardless of the path, add that fee to the bit column before comparing with no advice. The initially committed pair is never chosen on the basis of the later set.
