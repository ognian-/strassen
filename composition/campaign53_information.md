# Campaign LIII · Which information must remain public?

## One exceptional budget

Keep the [activation model](campaign52_interactions.md#a-sharp-activation-bound). An installation is a $k$-subset of $n$ sites. Each client names a required subset and imposes a budget on one of $t$ fee functions. The block is minimally infeasible if every single deletion restores feasibility. Types are available to the population, so a particular obstruction can use fewer than $t$ of them. Assume $1\le k\le n$ and $t\ge1$.

**With one exceptional budget per type, the unrestricted maximum is already sharp.** Indeed a single client with a budget **one lower** on just one type suffices. With only higher exceptions (waivers), each available on at most one client per type, let $e\le t$ types offer them. For freely many sites the sharp bounds are

$$
\begin{aligned}
H_{\rm strict}&=\max(k+1,k-1+t),\\
H_{\rm waiver}(e)&=\max(k+1,k+t-2,t+\min(e,k-1)).
\end{aligned}
$$

Thus with $k=5,t=3$ a stricter client raises the bound to seven while a waiver on each of the three types still permits only six. Four types can cover four compulsory clients. Without exceptions set $e=0$, recovering LII.

**Finite-site correction.** If $n=k$ the maximum is one. Otherwise, write $\epsilon_r=0$ in the strict case and $\epsilon_r=\mathbf1_{r>e}$ with waivers. The exact answer is

$$
\boxed{\max\left(k+1,\ \max_{0\le r<k}
\left[r+\min\left(t-\epsilon_r,\binom{n-r}{k-r}\right)\right]\right)}.
$$

For the proof, a union of required sites of size above $k$ takes at most $k+1$ contributors to exhibit failure. At size $k$ the forced installation needs at most one additional rejecting client. Otherwise let $r$ be the size of the union. Keep a minimum set of $p\le r$ contributors covering it. Every other client must impose a uniquely strictest budget on its type, or it can be deleted. At most $t$ clients remain besides the contributors. Deleting any one of these others must give a witness containing all $r$ sites. Two distinct deletions cannot use the same witness, since it would satisfy the whole block. This gives the binomial bound. If $p=r$ and all $t$ other clients occur, every contributor has a larger budget than another client of its own type. Under the waiver rule that needs $r$ separately eligible types. If $p<r$ the unit saving already holds. This proves the upper bound even for nonadditive fees.

Here is attainment with **positive integral additive** fees. The first term uses $k+1$ singleton requirements. For a larger term put $q=k-r$, and $d=\min(t-\epsilon_r,\binom{n-r}q)$. Require each compulsory site through its own client. Use $d$ further clients with empty requirements. Holding the compulsory sites fixed, these $d$ fees must jointly exclude every possible $q$-set of fillers, with a private witness for each fee.

* For $q=1$ partition fillers into $d$ nonempty parts. Fee $j$ charges two per compulsory site and per member of part $j$, one elsewhere. Use cap $2r+1$.
* For larger $q$ order filler subsets by the sum of distinct binary place values. Exclude each of the first $d-1$ subsets $S$ separately by charging two on the compulsory sites and $S$, one elsewhere, with cap $2k-1$. If there are exactly $d$ subsets use the same rule for the last.
* Otherwise let $W$ exceed the sum of all filler place values. Charge $W$ on each compulsory site and its place value on each filler. Use cap $rW+$ the weight of the $d$th subset minus one. This excludes the entire tail and the first tail witness exceeds the cap by exactly one.

Deleting a compulsory client permits any $q+1$ distinct fillers together with the remaining compulsory sites. Deleting any empty-requirement client permits its private witness. If a separate type is available, all compulsory clients use a flat unit price with budget $k$. Otherwise they all use the first type with its ordinary budget one higher than the strict exception. In the waiver case give them distinct types and a unit waiver each. This completes the construction. With enough sites the displayed maxima use $r=k-1$ or $r=0$ (or the $k+1$ term), and prices one and two suffice. No choice of filler can depend on the budgets if all site prices of each type are constant.

[Executable constructions](fiftythree/waivers.py) · [Deletion witnesses](../artifacts/campaign53/waivers.json). All 1,980 cases through ten sites for the nine values of $t$ and four regimes enumerate every installation. In 98 of 495 strict cases the maximum exceeds the number of sites. For example $n=6,k=4,t=12$ already admits twelve individually necessary fees. The private obligations are **sets** of sites. This is the same reason that a single named Hall test at each placement can still require a large public family.

## Harmonic removals with a missing bit

Reconstruct the twelve physical roots and all two-removal, two-insertion trials. Price both output colours on the resulting graphs. The [6,258 distinct graph checks](fiftythree/backup.py) recover the same 105 universal insertions as [LII](campaign52_decisions.md#when-a-deadline-costs-a-bit). Fix $(15,19)$ first. Then vary through the other 104. At price fourteen there is **one identical legality pattern**. Every root has three removable positions

$$
\{a,i,i+8\},\qquad a\in\{7,40\},\quad i\in\{33,34,36\},
$$

and every pair works. Each of the six triples occurs on two roots. The original first date $a$ leaves the three disjoint choices $\{i,i+8\}$.

Encode the three groups by 00, 01 and 10. Either one flagged erasure can leave two groups. Each ambiguous pair contains 00. Thus a list of **two** dates after the erasure is sharp and **one common backup** suffices. In the ambiguous case propose the noncentral group's date and reserve 33 for the central group. This works on both branches. All 24 injective assignments of the three groups to the square have the same structure, eight centered on each group. A single ordinary bit cannot distinguish three disjoint groups.

The list requires a way to resolve its two candidates, such as a membership reply before any destructive edit. A blind physical action cannot always succeed. With no further interaction, append one parity bit to the two-bit suffix, attaining the shortest possible suffix of three for one flagged erasure. If the **site** can fail physically, protecting every group requires both members of all three pairs, hence six dates. A different first decision also matters. If pairs may be chosen before either removal, $(i,i+8)$ for the three $i$ work independently of $a$. They remove the first branch entirely, at the price of changing the early commitment.

The [price classification](../artifacts/campaign53/backup.json) splits the 105 insertions. For 55 including $(15,19)$ the three common low dates suffice at thirteen. For the other 50 including $(15,35)$ even a separate choice for each branch costs fourteen in the worst case. All 105 cost fourteen if each pair of later dates has to survive a physical outage, or if using the three pairs which ignore $a$. An extra parity bit can retain the cheaper price where it exists. An extra physical site need not retain it.


## Digits, the table and the circuit

The [eleven readings](campaign52_decisions.md#eleven-slots) are sent through the two-deletion channel on the twenty weight-three words of length six. A nine-bit receipt has one or two origins. A query requires an address, then a reliable reply of one bit. A stop has an address and no reply. A singleton may be queried unnecessarily if omitting the stop is cheaper. We condition the address code on a shared public function of the receipt. Only the class is disclosed. A charged class communication is considered separately below.

**Exact frontier.** In each entry $(W,T)$ the worst additional length is at most $W$ and $T$ is the least total additional length weighted by all histories. Each subsequent point strictly lowers $T$. Add eleven to both the worst length and $T/N$. Every expected budget can be read by taking the smallest feasible $W$. Deletion positions $a<b$ are indexed from zero. The laws have weights 1, $1+9\mathbf1_{b=a+1}$ and $(11-a)(11-b)$, respectively. All histories still have positive weight.

| Public information | Uniform, $N=1100$ | Adjacent burst, $N=2900$ | Early, $N=38500$ |
| --- | --- | --- | --- |
| None or receipt parity | (2,2200), (3,1884) | (2,5800), (3,4944) | (2,77000), (3,63740), (4,60466) |
| Any two classes | (1,1100), (2,784) | (1,2900), (2,2044) | (1,38500), (2,25240), (3,21966) |
| Any three | (1,392) | (1,1022) | (1,12620), (2,11636) |
| Any four through seven | (1,364) | (1,964) | (1,10330) |
| Singleton versus ambiguous | (2,784) | (2,2044) | (2,25240), (3,21966) |
| Receipt weight | (1,1100) | (1,2900) | (1,38500) |

[Enumeration](fiftythree/receipts.py) · [Codes](../artifacts/campaign53/receipts.json). Keep all 112 legal schedules from all 601,492 choices up to relabeling. For two origins $x,y$ the separating queries are the support of $x\mathbin{\rm xor} y$. At fixed lengths a cheapest compatible query always suffices. Hence some optimal assignment uses a global priority order, stopped as soon as every ambiguity is covered. This also applies within any fixed public class. For an optimized partition into $b$ classes, use $b$ roots of a binary forest. Duplicate occurrences of an action across trees can be replaced by its shortest occurrence and the public class chosen accordingly. With at most seven actions, enumerate all depth multisets by expanding one leaf at a time, beginning with $\min(b,\text{leaf count})$ roots. A forest with fewer useful roots can split a nontrivial tree into its two subtrees without increasing any depth. Unary nodes may be suppressed. Enumerate the stop position separately. Assign other depths in decreasing order of use, since all replies have equal cost and the same maximum depth constraint. The script constructs the canonical forest and checks the chosen charges again directly. This proves completeness for deterministic public partitions with prefix-free addresses within each class.

At LII's uniform budget $11+1884/1100$ the best worst total is **14 without classes, 12 with one suitable public bit**. The second is absolute since a double receipt needs its reply. A pre-existing parity bit alone buys nothing. For schedule `01122303324` let $w$ be the receipt's Hamming weight. Ask coordinate 5 on $3\le w\le6$ and 0 otherwise. In the middle range the only nonzero difference masks are 33, 34 and 48. Outside they are 3, 9 and 17. This implements the bit without a direct lookup. The comparison uses the bit as common information. Sending the root index of a forest afresh costs $\lceil\log_2 b\rceil$ per message with fixed width. Concatenation then gives an ordinary prefix code, which is already bounded below by the global row.

**Storage.** A simple direct class table stores one or two bits at each of 512 receipt addresses, including unused cells. The [block price](../artifacts/campaign53/selector.json) charges the 512 or 1,024 bits once and amortizes over $H$ messages. The installed codebooks and schedule are common to the accounting conventions and separately identified. For the one-bit worst-one code, $1+512/H\le1884/1100$ first holds at $H=719$. A table at $H=512$ can already fit the mean via the worst-two code, at a worst total of 14 including amortization. At $H=1024$ the best worst bill under the mean cap is 12.5. This is the aggregate block bill divided by $H$. An immediate first use pays the whole build. The weight test provides a separate implementation that needs a population count, two comparisons and fixed query identities.

**How nonlinear is that bit?** Exactly twelve schedule and query-pair combinations allow a zero-bit address after learning the public binary class. [Row elimination](fiftythree/selector.py) uses only receipts on which the query is forced, leaving all other labels free. For all twelve, an affine function fails and degree two suffices over $\mathbb F_2$. Six need at least five fixed input positions and six need six. Ten admit depth four adaptive reads and two need five. A decision tree tries all positions at each still mixed node, minimizing the larger subtree depth.

There is a second distinction even at degree two. With free affine operations over $\mathbb F_2$, a product counts one AND. [Testing products modulo affine functions](../artifacts/campaign53/products.json) gives six choices costing one independent product, four costing two and two needing more. In the last two cases [all quadratic extensions](../artifacts/campaign53/chains.json) give **twenty of polar rank six and twelve of rank eight** per case. The 36 quadratic coefficients have five free directions after eliminating affine terms. Each product contributes at most rank two to the alternating polar form. Splitting off one nonzero off-diagonal entry with its two rows removes a rank-two summand, with squares restored to the linear part. The minimum number of parallel products is therefore three.

For `01022313324` with queries 1 and 5, put $L_m(v)=\operatorname{parity}(m\mathbin{\rm and}v)$, with the first received bit least significant. The selector for coordinate 5 can be

$$
L_{129}+L_9\big(1+L_{92}+L_{96}L_{180}\big).
$$

It takes **two successive products**. [The other example](fiftythree/chains.py) has the same saving. One gate would be a parallel product plus affine terms and has already been excluded. The higher-degree output agrees on the forced domain, the only values required for this decision. That is a concrete converse to the Jones atlas lesson. Preserving an entire polynomial and preserving the readings needed for an action can have different complexity even when all legal inputs and both query labels are explicit.


## Paid stopping with one adversarial error

[LI's path tariffs](campaign51.md) have two opposite unit-loss actions and a third dominated action. Use $n$ independent instances. A protected binary answer costs $p$ and always tells the truth. Each ordinary answer costs $u$. At most one ordinary answer overall can be flipped or erased. Decisions to ask or stop are public deterministic functions of the transcript. A terminal guess may use a private coin after the adversary's choice. Charge $c$ for abstaining on one tariff instead of choosing, and $s$ once if stopping without resolving all tariffs. Include the case $s=0$. All prices are nonnegative. The aim is worst total charge plus expected Hamming loss. Write $a=\min(c,1/2)$.

**All lengths, individual questions.** The exact answer is the least of
$$
np,\quad (2n+1)u,\quad (2n-2)u+p,\quad
na+s,\quad (2n-2)u+a+s,\quad nu+1+s .
$$

For the two reserve terms, query the first $n-1$ bits twice each. On the clean path either protect the last one or stop on it. If a pair disagrees the error has been spent. One more reply resolves the discrepancy and one per untouched bit suffices. That costs at most $2nu$ altogether. For the protected reserve to win we need $p\ge2u$ or $n=1$, since paying $np$ is available. For the stopping reserve similarly $a\ge2u$ or $n=1$. The conflict branch fits the indicated price in each winning region. A flagged erasure is at least as informative. For the second term pair all bits and spend the extra raw answer if needed. The last term asks each bit once and accepts at most one error. Protected-only and immediate stopping give the remaining terms.

For the converse follow a truthful path. Let $d$ bits have at least two ordinary answers and no protected answer, $e$ have protection, $l$ have just one ordinary answer without protection and $t$ be untouched. With $r=t+l>0$ the charge is at least
$$
2du+ep+lu+s+t a+\min(la,1).
$$
On unasked bits use an independent uniform adversary. On isolated ordinary answers with $l\ge2$, choose the wrong position uniformly among those $l$. A private terminal decision costs at least $\min(c,1/l)$ per such bit under this distribution. With $l=1$ balance the truthful and erroneous replies. All these histories induce the same transcript. With $r$ fixed the unresolved contribution excluding $s$ is at least $\min(ra,ru+1)$ by concavity in $l$. The minimum with $1\le r\le n$ occurs at an endpoint. This gives the displayed prices, since mixing $p$ with a more expensive unresolved choice cannot improve on $np$ and mixing $2u$ with a raw singleton cannot improve on $nu+1+s$.

If $r=0$ a protected bit already gives the protected-only or reserve lower bound. If every bit has only ordinary answers, $2n+1$ questions suffice for the lower bound. In the remaining case exactly $2n$ have been asked. Flip the last answer so that two histories with the same public transcript disagree on that bit (either of its two replies was flipped). The extra price is at least $\min(u,p,a+s)$, enough for the bound. This argument also covers $n=1$ where a clean singleton remains ambiguous.

**Separate transmission caps.** Suppose $P$ protected answers are available, and at least $m$ bits must be determined exactly, allowing even the identity of those bits to depend on the transcript. Write $k=\max(m-P,0)$. For $k=0$ no ordinary answer is needed. Otherwise the least raw cap is
$$
\begin{array}{c|c}
\text{individual questions}&2k+1\\
\text{arbitrary binary parity questions}&
\min\{R\ge k:2^{R-k}\ge R+1\}.
\end{array}
$$
In the first case the truthful path needs at least $k$ distinct repeated bits. With exactly $2k$ ordinary answers, flip the last ordinary reply. One repeated bit now becomes ambiguous. Remaining protected answers can resolve at most one additional bit each. This cannot reach $m$. Repetition with a spare and $P$ protected bits attains the bound.

For the second, pad every stopped transcript to lengths $P,R$ of the two kinds with fixed ignored questions. Each input has $R+1$ distinct binary transcripts from zero or one flips, even with feedback. Every transcript permits at most $2^{n-m}$ inputs. Counting gives the inequality. To attain it, send the protected bits and encode $k$ more in a binary linear code with $R-k$ checks. Use $R$ distinct nonzero check columns including a basis. The kernel has dimension $k$. The check value distinguishes a flip from no error and locates it. A flagged missing position can be filled from any check containing it. These are ordinary error-correction checks for the tariff decisions.

**Continuous comparison.** With parity questions allowed, the individual formula remains exact through two decisions. At three it simplifies to
$$
\min(3p,6u,3a+s,3u+1+s).
$$
All four upper bounds are explicit above. For the lower checks keep two disjoint sets of possible bit words, $C$ still clean and $D$ already charged with a false answer. For agreement set $M$ an ordinary answer gives $(C\cap M,(D\cap M)\cup(C\setminus M))$, an erasure gives $(\varnothing,C)$, and a protected answer gives $(C\cap M,D\cap M)$. A question with a self-loop can be dropped because the adversary can return that branch. Every other child strictly decreases $(|C\cup D|,|C|)$ lexicographically. Translations and permutations of coordinates preserve prices and questions.

At a terminal node with $j$ variable bits, opposite vertices on those bits force $ja$ by averaging. A balanced distribution does the same. In the remaining three-bit cases the candidate set contains all three neighbors of a center and lies within distance one of it. Uniformly using the three neighbors for the lower bound and choosing the center or abstaining for the upper gives $\min(3a,1)$. [Exhaustion](fiftythree/tariffs.py) checks this classification, archives the state graphs and computes terminal loss at fixed caps. [Exact rational inequalities](fiftythree/paid.py) test for any prices and any tree beating all candidate expressions. A successful question would have to beat all expressions on every possible child. Reaching $n$ protected or $2n+1$ raw replies rules out strict improvement. The [three systems](../artifacts/campaign53/paid.json) are infeasible, using 5, 15 and 56 states up to symmetry. The proofs for these small parity comparisons rely on the solver.

[Price checks](../artifacts/campaign53/tariffs.json) include 1,764 settings per size, in twelfths of unit loss. For two decisions the optimal branch-dependent bill beats every separately reserved count and terminal bound 47 times. At $(u,p,c,s)=(2,5,1,12)/12$ the reserve costs $9/12$ on a clean transcript, and a disagreement costs at most $8/12$. The best separately reserved bill is $10/12$. For three decisions parity strictly improves 342 settings. These are exact finite counts on the stated grid.


## A changed waiting identity

Keep [LII's three jobs](campaign52_decisions.md#piecewise-tariffs) with demands $(2,3,r)$ for $r=2,3$. Arms 2 and 3 cost their labels to install, arm 4 costs $p$. Mismatches cost $f$ each. At most one job can wait and then only the eligible job, at price one. Arm and time pairs must be distinct.

The first announcement gives a pair $S$ of possible waiters. Install a job assignment that works for either, with timing resolved on use. A correction can name the third job instead, once, before service. If taking the correction, pay $h$ to announce it and $w$ per job moved, buying each additional arm at its stated price without selling old arms. The first pair identifies the outsider, so one flag suffices. Here the announcement is charged on an actual correction. All prices are nonnegative. The unchanged and corrected branches are alternatives. A fixed assignment legal throughout must be injective and costs $R=5+p+f$. If changes are confined to the initial pair there is no such new obligation.

Write $L=w+h$ and call the pair of positions demanding the repeated arm $T$. **With one move the strict improvement region over $R$ is the union of the two conditions in the applicable row.**

| Case | Interval from arms 2 and 3 | Any $p\ge0$ also works if |
| --- | --- | --- |
| $S=T$ | $p>1+L$ | $f+L<2$ |
| $S\ne T,\ r=2$ | $p>1+\max(0,L-f)$ | $\max(f,L)<2$ |
| $S\ne T,\ r=3$ | $p>1+\max(0,L-f)$ | $f+L<2$ |

This gives the first interval including the endpoint rule. Only the second column depends on $p$. In the third column the cheaper plan also uses arm 4, canceling its cost in the comparison. When it applies there is no positive lower cutoff on $p$.

Allowing up to three jobs to move adds exactly one condition, attained by **two moves**. In the last row every $p$ also works when $1+2w+h<f<2$. For example take $S=\{0,1\}, r=3$ and install $(2,2,4)$, changing to $(2,3,3)$. The two bills are $3+p+2f$ and $6+p+2w+h$. At $(p,f,w,h)=(1/2,7/4,1/4,0)$ both undercut $R=29/4$, while no one-move policy does. Here the late installation of arm 3 is essential. For one move the strict region is unchanged if no new arm can be bought after the announcement.

**Pricing the flag.** In any row the allowable $h$ are precisely the nonnegative values below the largest applicable bound below. A nonpositive maximum means no strictly profitable announcement.

* First column with $S=T$ gives $p-1-w$. With $S\ne T$ it gives $p-1+f-w$ provided $p>1$.
* The any-price column gives $2-f-w$ except in the middle row, which gives $2-w$ provided $f<2$.
* The extra two-move region gives $f-1-2w$ in the last row provided $f<2$.

[Proof by finite inequalities](fiftythree/waiters.py) · [Retained assignments](../artifacts/campaign53/waiters.json). Enumerate both job triples. The first must be legal for both members of $S$, the second for the outsider. Timing for each is forced up to avoiding a superfluous delay. A triple using three arms already costs at least $R$ on its own branch. For the other pairs form the unchanged and corrected affine bills
$$
a+bp+cf,\qquad d+ep+gf+kw+h.
$$
Here $d,e$ use the union of installed arms and $k$ is the number of differing jobs. Remove coefficientwise dominated pairs. For each further deletion check whether both bills can be strictly below $R$ anywhere that every remaining pair has a bill at least $R$. Exact rational infeasibility allows deletion. Reading off the surviving inequalities gives the table. The calculation preserves the strict improvement region. To compute the exact minimum throughout, take the minimum over the original pairs of the larger bill, including $R$ as a fallback. With a flag charged even on no change add $h$ to the first bill as well and compare its slack separately.
