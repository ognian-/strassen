# Campaign LVI · When paying for the second gate reverses the value of two labels

[Previous traces](campaign55_triplegate.md) · [Prediction](fiftysix/decision_protocol.md) · [Calculation](fiftysix/sharednodes.py) · [Tables](../artifacts/campaign56/sharednodes.json) · [Tests](../test_composition56_sharednodes.py)

**On the first three-edit conflict no number of shared nodes in one tree restores the three pair discounts.** Two installed trees still fail. Three trees selected by a disclosed address suffice. On the five-edit example, adding a second shared node in a tree turns complementary labels into substitutes.

## What is purchased

Keep all requests, truth labels, old depths, and installation, use and pad charges from [LV](campaign55_triplegate.md#one-installation-three-requests). The three requested words are public. The hidden customer is one of AB, AC, BC. The installation must deliver **all three walks** in a single tree. The customer may redeem one reduction of $h$ on a physical node at which its two members both need a substitution. Before redemption the installer preselects up to two shareable nodes on the same delivered tree. These nodes already require installation in the gross bill. There is no separate activation surcharge unless specified below. We also evaluate redeeming at all qualifying installed nodes.

For one fixed tree and set of nodes use the actual triple of bills. For a block of customers take their maximum, then minimize over legal installations. The zero-information optimum $H$ uses one block. Label A reports membership of A in the customer, label B does the same for B. Allow the chosen labels **before committing the tree**, and take the maximum over blocks of the resulting partition. Use $R$ for B alone, $L$ for A alone and $S$ for both as in the [three-game tariff](campaign55_marginal.md#when-two-paid-marks-are-complementary). Each block still buys a single tree and up to two physical nodes before the customer redeems. An alternative keeps the tree fixed before any signal and lets the signal select only a node. That service cannot beat $H$, even with a free choice of the redeeming node.

For gross fees other than the displayed values, each trace gives the same linear expression as LV, decreased by $h$ on the served coordinates. The [archive](../artifacts/campaign56/sharednodes.json) retains the delivered words, physical node masks, historical depths, minimizing tree counts, selected subsets and ties. Thus comparing any fresh use and padding prices requires only finite minima and maxima. An independent portfolio test permits any sender to select from at most $k$ distinct available delivered traces, including its predetermined installations. This charges one execution and counts the number of alternative trees, without charging their construction as a common dollar cost.

## Exact prices

| C, request, gross fee | Maximum saving with a single fixed tree | $(H,R,L,S)$ allowing two nodes | $I=R+L-H-S$ |
| --- | ---: | --- | ---: |
| 70, 187/28/68, 47 | 0 | $(587,587,587,587)$ | 0 |
| 70, 187/28/68, 48 | 0 | $(590,590,590,589)$ | 1 |
| 66, 107/60/01, $23/2$ | 0 | $(533.5,533.5,533.5,533.5)$ | 0 |
| 66, 107/60/01, 12 | 0 | $(536,535,535,535)$ | $-1$ |
| 128 repeats A, 87/08/78, LV tariffs | 0 | $(624,624,624,623)$ | 1 |
| 257 repeats B, 187/28/68, 48 | 0 | $(535,535,535,535)$ | 0 |

All-use redemption gives the same table. Duplicate A uses $h=1$, use fees $(92,0,46)$ and pads $(1,0,0)$. A repeated input must have a single physical path of a single length. On the old source we replayed every feasible input and trace shape at the three original length triples.

For the first conflict every legal delivery has form $j87/j8/jk$. Only the root can earn a reduction, on exactly one pair. Roots 6, 2 and 1 supply AB, AC and BC at 589, 542 and 572 respectively. A customer other than the served one can only pay gross, at least 590. A two-trace portfolio only lowers the sum of individual bills, leaving one customer at or above 590. All twelve distance-three examples on 70 and 71 give the same four prices. The private failures of the two-trace portfolios agree with the [triangle of sum caps](campaign56_threesums.md#one-filler-all-graphs).

With fees $a,b\ge0$ for the two labels, optimal price is $\min(H,R+b,L+a,S+a+b)$. Here strict gain requires **both** and exactly $a+b<1$. Equality gives a tie. A binary sender with unrestricted labels instead needs an alphabet of three messages, hence two bits. If per-bit fee $c$ is paid only for the actual message, send AB in one bit and AC, BC in two. All three still gain exactly for $c<1$, the sharp bound from AB. A fixed length sender needs $c<1/2$. These charges buy a choice of delivery, and cannot be replaced by a pointer within one tree.

The cheaper five-edit threshold works differently. At 12, root 1 gross 536 covers BC at the root and AB at the shared second test. Root 6 gross 547 covers AC at the root and also permits AB at the shared second test. Two deliveries therefore suffice. The pair optima are $524,535,524$. Either A or B alone permits worst price 535, while C alone leaves 536. With only one installed node per tree the four prices are $536,536,536,535$ instead. For a separate active-node disclosure costing $c$ whenever the stored pair of nodes must be addressed, each block can pay the smaller of its one-node price and its two-node price plus $c$. The [two prices per block](../artifacts/campaign56/sharednodes.json) show that the two mixed blocks have different bills. Label B groups AB with BC, hence $R=\min(536,\max(535,524+c))$. Label A groups AB with AC and gives $L=\min(536,535+c)$. Full disclosure keeps $S=535$. Thus $I<0$ for $0\le c<1$, $I=0$ through 11 thereafter, and $I>0$ above 11. Buying both labels is strictly optimal precisely at $a<R-S$, $b<L-S$, $a+b<H-S$. The first complementarity after adding the second node therefore depends on which node the reader must name.

## The reverse test on genuine game policies

At $(p,u,v,d)=(65/4,21/2,12,3/4)$ the actual shared-flag games $(2,1,1)$ give $(723,723,723,722)/4$. Thus the gate experiment's strict two-label rule transfers at one quarter of the fee scale. Resetting flags gives $(950,950,950,950)/4$, so buying either label loses strict benefit. Here the service is still the actual minimax game. We compare purchase inequalities, without identifying a game strategy with a gate tree.

In quarter units, the last common game has two efficient mark pairs, $(283,283)$ and $(286,280)$. With no disclosures the middle controller has attainable efficient pairs respectively
\[
 \{(452,452),(457,451)\},\qquad \{(454,455),(455,452)\}.
\]
Thus the same two advertised ceilings $(457,451)$ are feasible at one supplied last tree and fail at the other. The compatibility check must retain the supplier. With both marks disclosed the middle minima reach $(451,451)$, which cannot be attained by either hidden installation.

For the diagonal $D=(x,y)$ and matrix unit $E_{12}$, the simple-pole current reading from [LV](campaign55_marginal.md#a-current-coefficient-detects-the-asymmetry-and-misses-admissibility) gives $x-y$. Both balanced pairs give zero. Adjoining the trace $x+y$ recovers both numerical charges, as verified on every actual intermediate efficient pair. Even this does not certify supplier compatibility, as the fixed ceilings show. An actual chiral comparison would still need objects on distinct configurations, maps on collisions, charge transport and the pair and triple consistency laws. The current computation tests which price coordinates survive a linear operation.
