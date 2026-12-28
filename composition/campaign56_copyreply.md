# LVI · When a short scan costs less than returning the first answer

[Forecast](fiftysix/continuationfees.md) · [Decision class](campaign56_onesignal.md) · [Uniform bounds](fiftysix/copyreply.py) · [Certificate](../artifacts/campaign56/copyreply.json) · [Tests](../test_composition56_copyreply.py)

A charged feedback bit at unit price **cannot** improve the best of pure, sender-first and precommitted controls on any of the twenty packing instances. The proof survives arbitrary changes of service cost for any order on any record. It uses equal multiplicity of the failed pairs, row tests and charged installation. The detailed tariff measurements test how far the non-improvement interval extends beyond this guarantee.

## Replicating a contingent policy

Each possible unordered pair of failed rows occurs once in each of $H$ pools. There are $M=H\binom n2$ receipts. Neither the pool name nor the pair name is handed to the decision tree. Inspect one row. On a hit, there are $m=n-1$ possible partners. On a miss, the pair avoids that row. The disclosed information may activate a binary distance question on either or both branches, followed by arbitrary receiver tests. If activated anywhere, feedback costs one bit on *every* receipt. The response is paid only when requested. A receiver node costs $h=1+\lceil\log_2 n\rceil$ to install, a leaf $L=1+\lceil\log_2 n!\rceil$, and a sender question on $r$ classes costs $r$. Installation, service and literal traffic are separate. A precommitted question is global, with one first receiver node installed once and a continuation at each nonempty intersection.

Given any contingent policy, **precommit the question on the miss branch**, extending the binary choice on absent classes arbitrarily. This adds at most $m$ installed bits. If that branch never asks, use a pure receiver policy. Keep the miss decision exactly. On a hit, the precommitted answer may be ignored. If a distinct answer was required there, inspect partners on the smaller side of its partition until one hits or the list is exhausted. This exactly determines the answer. Follow the old continuation. Prune questions constant on surviving candidates at every stage, including the first inspection of a prospective partner. Each receipt then reaches its old order. The new hit forest, even accounting for copies after a precommitted question, has at most $m$ leaves. Each owns a nonempty disjoint set of partners. A pruned binary forest has at most $m-1$ internal nodes. Thus a safe bound on *extra* installation is
$$
S=mL+(m-1)h+m.
$$
This bound pays the entire new hit forest without crediting its predecessor.

For a split with smaller side of size $s$, the number of extra inspections over the $m$ possible partners in one pool is at most
$$
T(m,s)=sm-s(s-1)/2.
$$
This scan cost is optimal if no other answer is available and the task is membership. Every inspection on the hit branch is a singleton equality test. A sequence of misses cannot decide membership before $s$ distinct partners have been excluded. The $j$th query in that sequence therefore charges at least $m-j+1$ candidates for every $1\le j\le s$. Querying the smaller side attains equality. Put $T=\max(m,T(m,\lfloor m/2\rfloor))$. If the old hit branch requested a response, response count cannot increase. If it did not, the simulation adds no inspections and at most $Hm$ responses. These costs are alternatives.

Write $F$ for the free-feedback optimum and $C$ for the best control. When every inspection and response has price $x$, the proof gives $C-F\le S+HTx$. When responses cost one and inspections $x$, it gives $C-F\le S+H\max(m,Tx)$. Feedback adds $Mx$ or $M$ respectively to an active policy. An inactive one is already a control. The following **sufficient** closed intervals for no paid gain follow directly. All fixed-price rows satisfy $M\ge S+Hm$.

| Rows | Pools | $S$ | $T$ | Common tariff | Fixed messages |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 3 | 152 | 13 | 2 | $x\ge13/152$ | $x\le443/304$ |
| 5 | 92 | 48 | 7 | $x\ge4/23$ | $x\le218/161$ |
| 7 | 66 | 110 | 15 | $x\ge5/18$ | $x\le58/45$ |
| 9 | 51 | 203 | 26 | $x\ge203/510$ | $x\le1633/1326$ |

Prices are nonnegative. At two rows the only failed pair is known and there is no nonconstant first question. At unit price as few as 13, 16, 19, 21 pools respectively suffice for the displayed simulation. A return charged only when the sender is active on that particular receipt would require another argument.

## Three rows and the first orientation conflicts

On three rows even **free** feedback has no strict advantage on the original records at any tariff. The only active possibility splits the hit branch containing two pairs by line distance. This identifies all three pairs. A sender-first line split followed by inspecting one distinguishing row in the two-pair child uses the same installation, five messages or inspections over each set of three pairs, and realizes all three orders. This settles common tariffs. For fixed messages, replacing the hit question with a second receiver test costs one extra installed bit and saves $2H(1-x)$, so dominates through $x=1-1/(2H)$. Above this, even the compulsory first receiver test costs more than $454$. The four original advantages in service of using a separate order per pair over a common order are only 112, 168, 228 and 280 [from LIV](../artifacts/campaign54/packing.json). Every policy pays for at least one leaf. This last high-price argument uses the specific data.

Two active branch questions can be restrictions of one question iff their cuts agree on shared distance classes up to complement. For line distance the first conflict is at four rows. With first row 0, split the hit distances as $\{1,2\}\mid\{3\}$ and misses as $\{1\}\mid\{2\}$. At three rows the miss has only one pair. Cyclic distances have at most two classes through five rows, so any two nonconstant questions agree. At six rows both branches see $1,2,3$ and can split off 1 and 3 respectively. The same examples extend to larger sizes by assigning new classes freely. At nine rows the number of incompatible pairs of active questions, summing over first rows and identifying complements separately, is 43,473 of 44,577 on the line and 378 of 441 on the circle. An independent test enumerates restrictions of all global cuts through seven rows. Existence of an obstruction to direct extension does not imply a gain after pricing. The scan simulates even these conflicting pairs.
