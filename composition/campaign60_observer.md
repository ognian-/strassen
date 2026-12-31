# A wiring diagram has a deadline

[Forecast](sixty/observer.md) · [Named interventions](context/driver/frontier.md) · [Actual merge histories](context/driver/hierarchies.md#negative-control-from-actual-binary-gadgets) · [Exact tables](../artifacts/campaign60/observer.json)

The old 57 contexts each supply a different return request. The [new request](context/irreducibility_scope.md) adds a 58th. First route a request to its named intervention by a parallel set of binary group tests. Then replace the name by a physical decision on the 28 archived merger examples. The first experiment allows any subset of the register for a question. The second prices that freedom against reading actual events. There is no assumption of a natural vector of scalar readings for a research topic.

A hidden exchange affects at most two **positions of the reading**. One position is then erased, with its address known. Early and late denote whether the exchange becomes known before or after committing. Charge every position, including copies. These are exact minima.

| Required decision and available questions | Clean | Early | Late |
|---|---:|---:|---:|
| Route any of the 57 or 58 requests | 6 | 7 | 13 |
| Choose an optimal first merge by group questions | 3 | 4 | 7 |
| Choose it by reading event indicators, repetitions paid | 4 | 7 | 12 |
| Same, each event at most once | 4 | 7 | impossible |

The number of input slots in the second experiment is public. The cases with five slots need no questions at all. The other cases give the prices in the table. Group questions there may depend on the complete event table. They price transmission, with no bound on local preprocessing.

## The exact obstruction

For two words let $a$ count positions with $10$ and $b$ positions with $01$. Under late disclosure the two can reach the same received record precisely when
\[
 |a-b|\le1,\qquad \min(a,b)\le 2.
\]
A swap preserves weight. At most two unmatched pairs can be corrected by one swap on either side before erasing the remaining difference. Conversely match the smaller set to the larger, undo up to one pair at each end, then erase the sole unmatched difference if any. This argument allows the two candidate histories to come with different wirings. If revealed in time they must have the same wiring, and only Hamming distance one or zero can fail. The early optimum for $M>1$ requests is $1+\lceil\log_2 M\rceil$ by fixing any erasure and by appending parity. The clean optimum omits that bit.

**Twelve positions carry at most 52 requests under late disclosure.** Padding by zeros preserves the obstruction, so it suffices to treat length twelve. In one weight layer distinct supports require distance at least six. In neighboring layers they require at least seven. No other comparison is needed.

* Weights 0 and 1 together contribute at most one. Weights 2 and 3 together contribute at most four, since the triples must be disjoint and exclude every pair. A weight-four block shares at most one point with each other such block, so each point occurs at most three times and there are at most nine blocks. Complementation gives the same bounds on the other side.
* The three middle layers together contribute at most 24. Subtract the mean from the indicators, normalize them to unit vectors and work in dimension eleven. The inner product before normalization for sizes $u,v$ is the intersection size minus $uv/12$. Within layer 5 it is strictly negative. Within layer 6 it is nonpositive. Between 5 and 6 it is strictly negative. The same holds after complementing.
* For unit vectors with nonpositive mutual products the Gram matrix $G$ has $\mathrm{tr}(G^2)\le 2N$ for $N$ vectors. Square each off-diagonal entry and bound by its negative, using $\sum G_{ij}\ge 0$. Thus $N\le 22$ by the trace inequality. If the graph of strictly negative products is connected, any kernel vector has absolute value in the kernel as well, by comparing quadratic forms. A zero coordinate then propagates to all neighbors. Nullity is at most one, giving $N\le 12$.
* If only the central layer occurs there, use 22. Otherwise each occupied outer layer of 5 or 7, together with all of layer 6, contributes at most 12 by connectedness. This proves the claimed total $2(1+4+9)+24=52$.

At length thirteen there is room for **59**. Read binary supports least significant position first. Use zero and 3, all cyclic shifts of 83, 427, 633 and the thirteen-bit complement of 151, complements of four disjoint triples and the complement of a singleton. The seven even weights have sizes $1,1,13,26,13,4,1$. Within each layer check the distances by rotating just one member relative to the other. The replay also tries every actual exchange and erasure, giving 29,809 distinct received records with no disagreement. The [routing table](../artifacts/campaign60/observer.json) gives the individual codes in the historical order and a spare. We make no capacity claim at 13.

## What a common calibration buys

At seven positions exactly **three** additional known binary reference rows suffice for 57 or 58 requests. Give the seven positions distinct three-bit signatures. Each reference row can itself lose any one position. Fill it by its known total weight, then read the permutation from the signatures. The erasures need not agree across rows. Conversely if two columns share a signature, exchanging them is invisible to every reference. Erase a different data column. The six remaining bits have only $(64+32)/2=48$ orbits under the exchange. This rules out any two fixed reference rows.

The three references can be bought once for a batch under identical wiring, even after the erasure if bought before the decision. For four requests that plan costs $7(4+3)=49$ readings against $13\cdot4=52$ for separate late codes. This compares two implementations. A joint batch code could change the prices. With independent wiring on every reference, or if all references arrive after the first decision, those rows say nothing about the first exchange. Even infinitely many such rows cannot replace the first thirteen positions in this one-request experiment. Swapping the **input names** before every question is different again. Two distinct names can be presented as the same one by exchanging them on one history only, so no length suffices without independent information.


## What is really observed on XLIX

Regenerate all terminal binary merge histories from the [selected 28 examples](../artifacts/campaign49/obstructions.json). A legal step merges terms agreeing on two legs, XORs the other leg and takes the union of their leaf supports. Commit to one first step still allowing exactly two terminal products. A report asks whether a named support occurs as a merge **anywhere in some legal history**, including a suboptimal one. A positive reply need not certify that the support can be made first.

The two five-slot examples both allow starting with $ab$. On four slots there are eleven distinct rows including the action. Ten have singleton actions, forcing all five of $ab,ac,bc,bd,cd$ in the population. Case 28 allows either $ac$ or $bd$. Hence pairwise compatibility suffices for whole intersections here. We also check whole intersections directly. The five forced outputs give the information lower bound for arbitrary group questions. At length six there can be at most four late messages. The two outer pairs of layers 0–1 and 5–6 contribute at most one apiece. A triple excludes all pairs and four-sets, and there are at most two triples. In their absence each of layers 2 and 4 contributes at most one. At seven positions use the masks $0,3,15,113,126$ to report one selected action.

Reading only immediate availability already fails without faults. Cases 3 and 6 both offer $bc,cd$ and require opposite choices. Their distinguishing future events are $acd$ and $abc$. Cases 4 and 7 give the second such pair. The nine observed supports across all depths are $ab,ac,bc,abc,bd,abd,cd,acd,bcd$. Of the 46 incompatible pairs of distinct rows, **35** become indistinguishable after the damage on the whole nine. Dropping some readings could in principle prevent an exchange by changing layer weights. Exhausting the 512 subsets rules this out. It gives four clean optima of size four and a unique early optimum of size seven, omitting $bc,bcd$. The smallest damaged pre-fault sufficient tables thus already occur at size four. For instance $ab,abc,bd,cd$ distinguish every necessary pair before damage. Cases 3 and 6 then differ only on $abc$, which can be erased even under early disclosure.

There are exactly ten minimum paid multisets of size twelve. One takes three copies each of $ab,abc,bd,cd$. For the lower bound assign multiplicities in the order $abc,ac,abd,cd,acd,ab,bd,bc,bcd$. For a conflicting pair, sum multiplicities on the two set differences as soon as all of them have been assigned. If the obstruction holds at that point, no future assignment changes it. Recurse over every value including zero within the incumbent total, starting at twelve. The replay records prefix counts, every optimum and direct intersection checks for all received records. This lower proof permits asymmetric purchases. For example even the optimum using $ab,ac,abd,cd,acd$ with multiplicities $2,2,2,4,2$ works.

Finally transpose two **physical leaf labels** inside all the events before reading them, with actions still owed at the original addresses. Case 1 offers $ab,bd,bcd$. Swap $b,c$ and obtain exactly $ac,cd,bcd$ of case 17. The original required steps $bd,cd$ disagree. Unlimited repetition of every event now fails even without erasure. Restoring the leaf frame before the commitment recovers the clean decision. This pinpoints where the address must be measured when transferring the wiring result to the [moment experiment](campaign60_choicesrot.md). In the reverse direction, event membership after projection can be tested for conflicting actions before optimizing any robust measurement family.

## Replay

Run `python -B -m composition.sixty.observer --out /tmp/observer.json` and compare with the [archive](../artifacts/campaign60/observer.json). Tests are in `test_composition60_observer.py`. The two occurrence populations are the named index and the selected XLIX archive. Their prices do not cover unrestricted gadget histories, sequential feedback, or a single shared optimal batch decoder.
