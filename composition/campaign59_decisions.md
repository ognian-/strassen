# The first batch, the decision and the missing deadline

[Forecast](fiftynine/prices.md) · [Earlier schedule rules](campaign58_choices.md#live-stock-changes-which-priority-comparisons-are-indispensable) · [Exact trees and slot allocations](fiftynine/decisions.py) · [All 28 records](../artifacts/campaign59/decisions.json) · [Independent reassembly from binary triples](../test_composition59_priority.py)

**On 25 records, permitting early stopping makes disclosure cheaper in one direction and more expensive in the other.** An observer who knows the deadline can categorize it in two ways instead of three before execution. An observer who must specify the work and will be silent after the first batch needs three messages instead of two. Both minima multiply exactly across independent boards. The distinction comes from asking to keep a result live.

## What must be preserved

Keep the actual leaf triples in [the 28 obstructions](../artifacts/campaign49/obstructions.json). Two terms differing in one factor can merge by XOR in that factor. Inputs to a simultaneous batch must be disjoint, destinations allocated before freeing any inputs. A batch is nonempty. Stop at exhaustion or the deadline. The eight questions in order are

| Numbers | Test | Rounds | Scratch above original stock |
|---|---|---|---|
| 0, 1 | Occurred | 1 | 1, 2 |
| 2, 3 | Occurred | 2 | 1, 2 |
| 4, 5 | Still live | 1 | 1, 2 |
| 6, 7 | Still live | 2 | 1, 2 |

Record an event by its leaf support. Priorities order all events that occur anywhere in the unrestricted runs. The target accepts events greedily if the accumulated requests can be met by some schedule. Equivalently, choose the lexicographically greatest available bit vector in that priority order. Every inclusion-maximal attainable mask occurs, by putting its requests first. A receiver must realize the mask. A single mask may have several first batches.

## One disclosed question

For each deadline list the least alphabet for a first batch if priority becomes public afterward, the full number of decisions, the bits to encode a decision, the worst adaptive pair comparisons and the least fixed comparisons. The 25 ordinary records exclude 24, 27 and 28, numbered from one.

| Records | Questions | First | Decisions | Bits | Adaptive | Fixed |
|---|---|---:|---:|---:|---:|---:|
| Ordinary | 0,1,4,5,6,7 | 2 | 2 | 1 | 1 | 1 |
| Ordinary | 2,3 | 2 | 2 | 1 | 2 | 2 |
| 24,27 | 0,4 | 4 | 4 | 2 | 3 | 6 |
| 24,27 | 1,5 | 3 | 3 | 2 | 2 | 3 |
| 24,27 | 2,3 | 3 | 4 | 2 | 5 | 7 |
| 24,27 | 6,7 | 2 | 5 | 3 | 5 | 11 |
| 28 | 0,4 | 3 | 3 | 2 | 2 | 3 |
| 28 | All other | 2 | 2 | 1 | 2 | 2 |

The first price is a hitting number on the sets of legal opening batches for each target. For adaptive depth on remaining priority orders $V$, stop at zero if all answers agree. Otherwise minimize one plus the larger child depth over splitting pairs. The exact iterative depth search drops a branch only if remaining leaves cannot hold its different answers, or all possible splits have failed at that depth. To price a fixed list, swap consecutive labels in each priority and require their comparison if a decision changes. Orders agreeing on those answers are connected by swaps of adjacent incomparable elements of the resulting partial order. No such swap changes the target. Each required comparison has an explicit witness. With one reported erasure, double fixed comparisons, add one adaptive comparison or append one parity bit to a minimum binary index. The adjacent witness, erasing the first reply and deleting the parity position give the three converse bounds. The adaptive receiver must learn of the loss before its next question.

The forecast of equal fixed bills with different encoded prices fails across the single-question table. It holds on adding a second deadline. On ordinary records answering 2 needs one encoded bit and two fixed comparisons. Answering both 2 and 6 needs two bits for three outputs with the same two comparisons. Computing this pair does not guarantee a legal common opening.

| Records | All-eight vectors | Bits | Adaptive | Fixed | Whole order bits |
|---|---:|---:|---:|---:|---:|
| Ordinary | 4 | 2 | 2 | 2 | 3 |
| 24,27 | 19 | 5 | 6 | 14 | 10 |
| 28 | 3 | 2 | 2 | 3 | 3 |

## The receiver learns the question after acting

Let $F(q,x)$ be the set of feasible opening batches for mask $x$ on question $q$. The sender knows both priority and question. A message prescribes the opening. The receiver learns $q$ immediately after that opening, in time to complete or stop.

* If the priority also arrives at that point, the minimum is the hitting number of all $F(q,x)$ at once. The receiver can calculate $x$ and continue.
* If priority never arrives and the sender sends nothing else, allocate $m_b$ messages with first batch $b$. For each $q$ the decoder must inject the possible $x$ into compatible message slots. The necessary and sufficient inequalities for every subset $S$ of masks of that question are
\[
       \sum_{b\in\bigcup_{x\in S}F(q,x)}m_b\ \ge\ |S|.
\]
Hall's condition applies separately to each question because the decoder knows it before continuation. Slots can be reused across questions. The archive gives the actual matching and schedule for every mask.

| Records | Distinct openings | Silent sender | If the question is unknown to both, minimum early question classes |
|---|---:|---:|---:|
| Ordinary | 2 | 2 | 3 |
| 24,27 | 7 | 8 | 3 |
| 28 | 4 | 4 | 2 |

On 24 all seven different batches are forced by questions 0 and 1. In question 2, masks 18 and 42 in the ordered event list $3,5,6,7,21,24$ both require first batch $[5]$. Complete one with $[21]$ and the other with $[7,24]$. This requires two distinct slots for $[5]$. The live question 6 permits more choices for mask 40. Assigning that mask the same unique first batch would give an invalid lower argument. On 27 the corresponding repeated slot is $[18]$ with masks 26 and 40 in question 2.

There is an exact product theorem here. Across the entire table every occupied $b$ has a question forcing $m_b$ distinct masks **each with only that batch**. This follows directly by inspecting the schedules, independently checked in the tests. For any tuple of first batches choose those forcing questions componentwise. The product of forced counts is a lower bound for messages producing that tuple. Sum over tuples. Independent encoding attains the product, including for different records and the stopping intervention below. The support version gives the product for the first column. For $n$ copies of 24, the two costs are $7^n,8^n$. The one-board binary bill of three hides the difference. With four boards it is still twelve for both. With six it is seventeen versus eighteen.

## When neither knows the question before acting

Now require a partition of the question set disclosed before execution, chosen independently of priority. Given the priority, each block must admit a common opening. Later the actual question becomes public. This requires
\[
           \bigcap_{q\in C} F(q,x_q(\pi))\ne\varnothing
                 \qquad\text{for each priority }\pi .
\]
Among the 255 nonempty subsets, respectively 21, 21 and 75 satisfy the test. Every minimal failure is a pair on this population. The archive gives a priority and its conflicting demands for each pair, and contingent schedules for every good block in the following partitions.

| Records | Blocks |
|---|---|
| Ordinary | 23, 67, 0145 |
| 24,27 | 04, 15, 2367 |
| 28 | 15, 023467 |

Digits in one string name the questions in one block. Each optimum has a matching clique of incompatible questions. Their products give matching cliques for independent questions and priorities. One coordinate of disagreement is enough to produce a conflicting priority. If the partition can depend on priority, the worst minimum falls to two on ordinary records and stays three and two elsewhere. The previous all-eight decision vector alone cannot cure the incompatibility. Even a free full priority order cannot do so.

## Changing the right to stop

Allow voluntary stopping after the first legal batch. An independent replay originally did this unintentionally. After restoring mandatory continuation, we kept the relaxed rule as a separate experiment on all records. It leaves all prices in the two exceptional rows unchanged. On the ordinary records questions 6 and 7 now cost $2,3,2,2,3$ in the five-column format. For example in case 1 with supports $3,10,14$ the branch starting at 10 can either keep that output or execute 14. The third live alternative forces a repeated code for 10. The full vector still has four values but now requires three fixed comparisons.

Meanwhile the 30 feasible question subsets admit two blocks $0145,2367$. Every two-round history can be stopped with the old output in place when that is the live demand. Thus first disclosure falls from three to two classes. Conversely the silent sender needs three messages for two possible first batches. This is a change in the decision rule itself. If we kept the old target chosen before enlarging the schedule set, its previous implementation would still suffice.

The [506 comparison](campaign59_swaps.md) returns the adjacency test to an enormous population of actual ordered executions. The [539 comparison](campaign59_passage.md) asks which intermediate successes a receiver must be able to visit. A next test is a common priced protocol when the first query class and later continuation message share a finite channel. Shared scratch between boards would also change the product argument.
