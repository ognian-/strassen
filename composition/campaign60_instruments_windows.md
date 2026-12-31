# LX · Four released sites still cost 39 names

[Plan](sixty/instruments.md) · [Calculation](sixty/instruments_releases.py) · [224 exclusions and edit bounds](../artifacts/campaign60/instruments_releases.json) · [The earlier open cases](campaign59_spirallimits.md#four-releases-among-the-288-inherited-sites)

The answer for the [four physical windows](campaign57_turnglue.md) at **four releases is exactly 39**. On the larger 625-site chronology, if 38 names suffice with no inherited partition, using them would require **at least 91 site edits** from the installed 42. The earlier conditional floor was 42.

## One palette can force a decision in another

Keep every jump-four conflict induced by an earlier physical centre, the actual translated fourth window with its omitted point, all 288 sites and every unreleased equality. A release lets one site ignore its inherited equalities in every window. It retains all conflicts. Contract the remaining equalities. A pair of blocks conflicts if any two of their members conflict. A clique of 38 blocks uses every available name under the proposed cap.

Let $F(x)$ initially allow any block that could share with $x$, including $x$ itself. A tight clique $C$ implies

\[
 F(x)\ \leftarrow\ F(x)\cap\bigcup_{z\in F(x)\cap C} F(z).
\]

Delete the reverse pairs too. Indeed if $x,y$ have one name, the unique block of $C$ in that name must be allowed with both. Emptying a list, or excluding its diagonal, contradicts feasibility. In particular if exactly one member of $C$ can serve $x$, **identify** the two blocks. Their full neighbourhoods now apply to both. Search for new tight cliques after these identifications.

The LIX branch argument left 224 specific four-site releases feasible for its necessary tests, with no established coloring. The present check takes exactly those records and uses three rules.

1. For each window use all blocks meeting its retained sites if there are 38 and they conflict pairwise. Repeat the single-partner identifications above across these windows until an empty list or a fixed point. This excludes **179** cases.
2. On the resulting blocks, try the window palettes again. From a 37-clique, or any 37-clique obtained by skipping one member of a 38-block window, consider the blocks forbidden to use all 37 names. They must all share the last name. Any forbidden pair excludes the case. Otherwise use any one of them to extend the clique. This test, repeated with updated conflicts, excludes **43** more.
3. Apply the full pair update on each tight clique. In the last **two** cases the diagonal fails. Their releases are $(165,177,206,234)$ and $(177,179,220,537)$.

For example, with $(137,165,177,206)$ released, window 1 forces 206 into the block containing 178, 192, 560 and 584. Window 2 has no colour for this enlarged block after the other forced identifications. The first six capped solver trials in LIX are among the actual cases here. No search timeout is evidence of infeasibility.

The computation never needed the proposed general Hall-set test. Together with the [existing 39-name realization](campaign57_turnglue.md#why-an-extra-name-is-compulsory-even-after-three-releases) releasing just 177 and 206, the conclusion is exact. Extra releases are permissions, so if exactly four have to be bought they may be added without changing a single name. The older 27-site obstruction after 261 poorly placed releases is a different quantifier.

## Bringing the rule back to all 625 sites

Remove all inherited equalities. The first three windows each carry 189 units of [certified dual weight](campaign55_turnboard.md). Direct independent-set enumeration on the 78 positive entries of each gives 634 sets of weight five, 676 of weight four and none larger. The remaining 14 members of the 92-site original panel still exist. Weight zero does not remove any conflict.

In any 38-colour installation **each window has 37 five-unit colours and exactly one four-unit colour**. Call a subset of its positive sites a pattern. A physical site $x$ is eligible for a pattern if it conflicts with none of the pattern's members and, when positive in the window, belongs to that pattern. Any two equal-colour sites have to be eligible for at least one common pattern of weight four or five. If none exists add a conflict. Each new exclusion is a necessary consequence at this cap, so continue to the next window with the strengthened conflicts.

This produces 901, 902 and 868 further conflicts, in order. Even among the original 92 sites the 120 extra conflicts are respected by its given local 38-colouring. Conversely the installed 42-colouring makes 23 of the new pairs equal. For example, on the full board the only eligible first-window pattern for site 564 after propagation is the singleton 247. Thus any 38-colouring forces the equality of these two sites. The next two windows force 588 with 263 and 612 with 279.

For the conditional edit bill, allow any matching of new names to old. Count just the 609 sites with a physical conflict as in [LIX](campaign59_spirallimits.md#paying-for-changing-an-installed-name). At least four names retire. A partial matching may always be extended injectively without decreasing retention. Just demanding a vertex cover of the 23 old same-name clashes or retirement of the affected name gives 49 moves. Here is the stronger test.

* For each old name $a$ and each subset $B$ of the three windows, choose **one pattern per window**, weighing four on $B$ and five elsewhere. Let $u_a(B)$ be the largest number of its original active sites eligible for all three choices together. The calculation intersects sets and discards contained sets after every step. All eligible sets include zero-weight sites outside their windows where allowed.
* For every solution the actual retained sites for $a$ lie in one such intersection. Across the 38 surviving names, their sets $B$ are disjoint and exhaust the three windows. A single name may carry more than one deficiency. Distinct names may be forced to compete for pattern sites, so dropping that constraint only increases retention.
* Process all 42 names. At each step retain the largest sum for each number of retirements and used subset of deficient windows. Retire a name at zero gain, or add $u_a(B)$ for an unused subset. At four retirements with all three deficits assigned the largest relaxed retention is **518**, hence at least $609-518=91$ edits. The archive supplies the full $42\times8$ capacity table and one maximizing assignment. This is a lower bound conditional on success. It provides no 38-colouring on the whole board.

The exploratory fractional relaxations with 14, 24 and 32 exterior vertices chosen by fewest available weight-five patterns stayed numerically at 37.8. No certified improvement of the unconstrained 38–42 interval follows from that probe. The essential extra restriction here is **integral** saturation at 38. A fractional cover can distribute partial deficits differently.

## A paid path across the same board

Transfer back to [704 names for two increasing jumps](campaign56_stepshift.md). A reachable head $i$ needs $d_i$ names, one for each of its later successors. Every earlier-centre list with total 704 partitions all available names. There are sixteen such lists. In the same pair update take $F(i)$ to be the heads which could share *some* name with $i$. One sweep of these lists in chronological order adds 2,404 disjointness obligations between active heads. For instance 29 cannot share with any of 16 through 19.

For each saturated list $C$ a second obligation follows when $i$ lies outside it. Each $z\in C\cap F(i)$ has to share at least

\[
 \left(d_i-\sum_{y\in C\cap F(i),\ y\ne z} d_y\right)_+
\]

names with $i$. There are **88** positive ordered obligations after merging lower bounds on the same pair. Heads 72 and 20 must share at least 24. The actual repaired 704-table passes every disjointness and overlap test. This also checks the direction of the inference. The 1,430 joint messages and 1,437 immediate messages on the 92-site **independent** experiment in [LIX](campaign59_spirallimits.md#who-receives-the-first-coordinate) do not use these ascending-path demands.

## Next intervention

At five releases regenerate the lower-cost branch families before applying the palette rule. At 38 global labels impose simultaneous site ownership on the 518-site relaxation and test if the predicted forced pairs suffice to lower the ceiling further. A physical 38-colouring with 91 edits would certify sharpness and refute any stronger movement bound.
