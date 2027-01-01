# Can one public word test all priority orders?

[Forecast](campaign65_choicesforecast.md) · [Earlier four-job exclusions](campaign64_choiceswindows.md) · [Universal word and variable prohibitions](sixtyfive/choicespublic.py) · [Domains, words and witnesses](../artifacts/campaign65/choicespublic.json)

## A short obstruction at arbitrary size

Write a placement in job order. Job zero must be first legally. The priority map holds all prefixes containing zero fixed as sets. On earlier prefixes it inserts zero and removes the highest-priority opponent in that prefix. This is equivalent to [comparing zero against the opponents in priority order](campaign61_choicesboxes.md#all-projections-are-forced-by-prefix-geometry), hence respects the physical displacement of every window.

At a placement with opponents $U$ before zero consider the bill condition on the **highest priority in $U$**. Assume that whenever the observed bills forbid a comparator image they forbid all comparator images for the same top choice at this placement. Their constraints then have form $(U,p)$ forbidding $p$ to come first in $U$. For any fixed size $k=|U|$ of these tests and **any number of jobs**, one priority exists if and only if all public window games are safe. In particular **arbitrary pair tests** are covered, since the highest-priority member already determines the whole image on a two-opponent prefix. The tail after zero can be different at every test.

Indeed, order the opponents by removing any name not currently forbidden to be highest in any remaining test. Delete the tests containing that name and continue. A stuck residual $C$ means every $p\in C$ has a prohibiting test $U_p\subseteq C$. Conversely such a residual blocks all priorities. Let $r=|C|$ and $m$ the total number of opponents. The following **one** publicly announced sequence defeats the stuck family. Use full displacement on the first three windows, omitting singletons. Positions are zero based.

1. Begin legally with $C$ in positions one through $r$. In $[0,r]$ put zero last among these jobs. The legal answer has some $p\in C$ at position $r$.
2. In $[0,r-1]$ put the opponents of $U_p$ first, in their required order. The legal answer still has $p$ at $r$. When $k=r$, all these opponents fit, since the unrestricted zero is just beyond this window.
3. In $[k,m]$ put zero at $k$ and arrange the required **entire** tail. The first $k$ places of the legal answer cannot contain $p$.
4. Insert a stationary test at this placement. Then move zero left to the front with the adjacent sweep $[k-1,k],\ldots,[0,1]$ and require the legal terminal endpoint.

The stationary move uses $[0,1]$, so the legal reply cannot change even with a free undo. To reach the endpoint on the remaining sweep, the legal placement at the test must have the prescribed tail and the first $k+1$ entries exactly $U_p$ and zero. Thus $p$ is at $k$. Moreover the only possible earlier legal positions are comparator images. Reverse the sweep from the endpoint. At cut $i$ the first $i$ opponents except one have been emitted in order of positions, and the remaining opponent may either be emitted now or passed on in favor of the next. Any such successive choice is realized by ranking each new opponent higher than all earlier ones if retained and lower than all earlier ones otherwise. The last retained opponent is $p$. Hence some applicable bill fails. A single stationary test can choose a failing bill after seeing the legal answer. This is the point at which hiding **placements** still matters.

At most $k+4$ public windows suffice. In the converse direction a single comparator preserving every bill always serves the words. Multiple arities are also covered when the blocking residual can be taken to be the **whole** opponent set. Keep zero last and $p$ last in the legal reply after the first move. Permute all opponents at the second to put the required $U_p$ and all remaining names in the desired order. Sweep zero left starting from the end with stationary tests at every position. At every such test a possible completion forces the earlier comparator image by the same reversed sweep. Before zero has passed $p$ in the unrestricted order, the current prefix still rejects $p$ since the initial legal first $|U_p|$ positions excluded it.

## A stronger four-job experiment

At four jobs no restriction on the bills is needed. The following single list of windows tests **every** failed family. Start with a full unrestricted window, then
\[
 [0,2],\ [0,1],\ [2,3],\ [1,2],\ [0,1].
\]
Use full displacement and insert a stationary test after every nonfinal move. The [earlier six-bill family](campaign61_choicesboxes.md#a-word-forcing-the-entire-obstruction), the singleton 77862, mixtures and all 252 earlier orbit representatives are defeated. The archived replay counts the unrestricted starts of each suffix whose allowed legal response set is empty. The initial full window makes each such start accessible. The earlier calculation had different words for different failures.

To test a list of words simultaneously assign an unknown permission $C_{xy}$ to each pair of illegal $x$ and legal comparator image $y$. Give all other images permission. Any failed family admits this relaxation while still excluding all comparator maps. Every chosen exclusion can in turn be realized by the single bill $\{x\}\cup(G\setminus\{y\})$, with $G$ the legal states. On illegal starts these bills realize the indicated permissions exactly. To establish a universal **negative** test it suffices to give all replies permission at legal interior starts.

For the empty suffix the domain is $G$, requiring equality at termination. For each prepended window $A$ retain only starts $x$ with at least one successor in the previous domain $D$. Compute
\[
 R'(x,y)=C_{xy}\land
 \bigwedge_{z\in A(x)\cap D}
 \bigvee_{w\in A(y)\cap G}R(z,w).
\]
Require at least one true value for every surviving start, and require at least one excluded image for each priority. The verifier shares the Boolean subexpressions of these tests. Only implications from a gate to its required children are needed, since gates are used positively. Four jobs already give a contradiction on the stated word. The independent direct replay on the old representatives needs no Boolean solver.

## At five jobs, all tests with zero last

For five jobs the first theorem covers arbitrary restrictions based on the first two opponents. It also covers fixed-size prohibitions of a top choice irrespective of the lower ordering. Exhausting the directed prohibitions at arities two, three, four yields 3553 of 4096, 2657 of 4096, and one of sixteen failed menus respectively.

A stronger result uses **arbitrary** exclusions at placements where zero is last. Even if they distinguish the entire ordered image, one priority preserving them is necessary. It suffices that the failure of every priority can already be witnessed at such a placement. In particular every family of penalties concentrated on this layer, including the factorial obstruction, satisfies the priority criterion. The 24 archived words give this result by contradiction in the preceding Boolean test with only this layer allowed to vary. Each archived word is preceded by one full window and padded with stationary tests. The longest needs sixteen windows before that prepend and padding. If a legal reply is possible under all the words, the formula forces at least one of the 24 orders. The corresponding restriction to the two-opponent layer also gives a contradiction as predicted. This is a finite decision calculation using the declared solver, with no assumption that the largest word individually suffices.

The same word list still allows a failure of all priorities when **several** placement layers are involved. Number placements lexicographically by the vector of positions of successive jobs, starting at zero. The archive gives fourteen forbidden pairs. Each of the 24 orders violates some pair. The [explicit bill replay](sixtyfive/choiceslive.py) on [both legal domains](../artifacts/campaign65/choiceslive.json) verifies that these bills survive all 24 words, even if a legal interior placement must be its own reply. Thus the positive result on the last layer cannot simply be widened by testing the same words. A mere satisfying assignment granting extra freedom at legal starts would not establish this.

A **twenty-fifth** word catches precisely that gap in the experiment. In archived window indices after the initial full step it is
\[
 1,19,16,19,0,1,3,2,0,19,3,2,0,3,6,5.
\]
It leaves two failing starts both with the actual bills and with relaxed legal replies. The search used a backward table of suffixes, retaining only undominated reply sets at a common domain. Its search order does not establish a shortest word. This refutes the fourteen-pair candidate as a globally safe family. Whether every five-job priority failure is detected by some sequence remains open.

The [reservation experiment](campaign65_choicesstock.md) also has a smaller signature for one late observation and needs a joint check across two. Here even four jobs recover the entire priority obstruction on one common public word. Going in reverse, a complete record **within one layer** at five jobs can miss the interaction of different placements.
