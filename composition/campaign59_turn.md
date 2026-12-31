# A bit before moving, or after?

[Pilot](lix_pilot/tetrahedral.md#5-from-a-shift-to-an-ordered-loop) · [Unmarked comparison](campaign59_edge.md) · [Prediction](fiftynine/edge.md) · [Travel search](fiftynine/turn.py) · [Profiles](../artifacts/campaign59/turn.json) · [Independent checks](../test_composition59_edge.py)

Take the pilot's six sites $++-+--$ or their reversal, an arbitrary initial edge, and the same direction of all arrows as before. All links are the unit shear $A$ except one replaced by $M$. Install one marker, paying its maximum absolute entry and recording the determinant sign. A report at position $i$ measures the signed determinant modulo $2^k$, charged as one report and $k$ residue bits, or a separately specified local size. Each edge of motion costs one. Steps in either direction are legal. The physical sign of motion may itself be hidden but remains fixed.

## Motion and arithmetic exchange roles

For the **identity** mark the two ordered lists are
\[
 (75,81,85,73,87,69),\qquad (87,73,85,81,75,69).
\]
They agree after reversal and a rotation. With hidden travel sign no number of these readings can decide, even adaptively. Supply one bit giving that sign. At four bits of residue, two consecutive reports with one move suffice. The bit can arrive **after both reports** because the same physical move works in either sense once the observer knows how to interpret it. It is necessary in the worst case by the reflected coupling.

At three bits, with the travel sign known, the shortest fixed schedule has four reports and three moves. Adaptation saves a report. Start at relative zero, take the next report at one. If the first residue was one, take a third at three. If it was five, take a third at two. For three and seven the first two already decide. One and five each leave an ambiguity for every single continuation. The two orientations also share a three-consecutive-reading subword, so two moves cannot suffice, even adaptively. These prices concern one installed marker. The cost of the best installation may differ.

For a **different height-one mark**, use
\[
              M=\begin{pmatrix}-1&-1\\1&0\end{pmatrix}.
\]
Modulo sixteen the lists are $(8,10,0,14,10,4)$ and $(2,8,2,4,0,14)$. Two reports suffice. On a first residue zero, only a physical move of $-1$ works among the two adjacent moves. On 14, only $+1$ works. On four or eight either works and two or ten already decide. Thus the useful bit giving travel sign may arrive after the first report but **must precede the move** to keep one move in the worst case. With the sign revealed after the second report, either direction at distance two works on every first branch. The price is now two moves. Without that bit, there is a trade between two reports at distance three and three consecutive reports. All comparisons retain the same hidden origin.

For the pilot's **height-two mark** $(2,1,-1,0)$ in row order, modulo eight one move and two reports suffice even with the sign hidden forever. Modulo 32 one report suffices. The two lists have disjoint residues there and agree somewhere modulo sixteen. At two every local size is one at every precision. At five the local size instead gives four reports and three moves, with either knowledge rule for travel. The reported numbers and their local cokernel sizes are different observations.

## Paying the origin separately

Keep the identity mark. Suppose the sender knows only the starting edge index $i$ in the two ordered lists, common to the competing histories. A one-shot reader may select its initial offset after an early instruction. At three residue bits or higher only absolute positions zero and four separate, with the two ordered answers **exchanged** there. With one fixed offset two different starting indices cannot use the same instruction. Either at least one hits a tied edge or they hit the exchanged pair. Thus six names are necessary and sufficient, placing every history at position zero. If the offset is irrevocable before the instruction, even the exact starting index cannot repair a tied edge. At two bits no offset helps for this marker. This timing question assumes a known orientation of addresses. An offset prescribed before installation differs from a move along the installed chain.

## Completeness of the finite comparison

For height caps one and two, and each determinant sign, the [archive](../artifacts/campaign59/turn.json) groups **all** unimodular markers by the two movement frontiers for $k=1,\ldots,8$. For determinant one and known travel sign the numbers of successful marks at the first five precisions are respectively $0,8,10,16,18$ at height one and $0,16,42,48,50$ at height two. At hidden travel sign they are $0,0,4,4,4$ and $0,0,20,28,28$. A few extra digits can remove an entire movement or a report. If reflections are allowed, six height-one marks already give one report at five bits with hidden travel sign. At determinant one, none of the twenty height-one marks ever gives one report, as the full integer readings overlap in every case.

A surviving history is one of two lists, six starts and either one or two travel signs. For fixed scripts, a walk with $m$ moves lies in an arc of size at most $m+1$. Rotational uncertainty permits sliding the initial location to its first queried point in the increasing arc order. Traversing the chosen arc monotonically suffices with no more motion. Enumerate all subsets containing zero. For adaptive scripts keep the complete set of histories compatible with previous reads, the current physical offset and the remaining number of reports. Minimize distance to the next query plus the worst optimal branch cost. A query constant on the current set can be omitted by the triangle inequality. Repeating a location cannot help. Six reports therefore suffice if anything does. If an optimum with $r$ reports uses fewer than $r$ moves, any strictly cheaper path would visit at most $r$ locations and was already considered. These are simultaneous worst-case caps, allowing unused reports. There is no probabilistic prior.

## Move both ends

For a site basis $G_j\in\mathrm{GL}_2(\mathbb Z)$ send
\[
 D_j\mapsto G_j D_j G_j^{-1},\qquad
 L_j\mapsto G_j L_j G_{j+1}^{-1}.
\]
This is a full integral conjugation. It preserves the signed determinant and every local list at every marked position, even when some site frames reverse orientation. In the full twelve-dimensional replay, leaving out the destination inverse on the marked edge alone changes the identity report at edge zero from $(75,87)$ to $(50,40)$. It would produce a spurious parity observation on a board whose true determinants are all odd. The reverse prediction for a [directed braid measurement](campaign59_closures.md) is the same. A change of basis at a cut must transport a specified suffix too. Otherwise the resulting determinant measures a different continuation.
