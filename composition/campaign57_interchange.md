# Gluing paths, carrying the generator and finding the right observation

[Prediction](fiftyseven/interchange.md) · [Path and braid checks](fiftyseven/interchange.py) · [All comparisons](../artifacts/campaign57/interchange.json) · [Tests](../test_composition57_interchange.py) · [Related return experiment](campaign57_sixturns.md)

## A diagonal with a direction-dependent storage price

Let $A,B,C$ be cut first laps with lengths $a,b,c$ and generator counts $u,v,w$. In the point chart, the successive vertices of a lap are $(i,ig\bmod a)$, including a distinct endpoint at the final occurrence of zero. Length one uses $g=0$ and has exactly one edge. The underlying directed path forgets the second coordinate. After that projection synchronous comparison and the requested lengths are independent of every supplied generator choice. The [flag constructions](campaign57_twolaps.md) are separate from this materialized representation.

Concatenation identifies a terminal vertex and the next initial one. Substitution replaces each edge of the outer path by a separately chosen inner path. Its occurrence address is the concatenation of the two edge addresses. The empty address on one edge is the identity for substitution. Both associations of three copies have the same ordered addresses $(i,j,k)$, with one $A$ choice, a $B$ choice for each $i$ and a $C$ choice for each $(i,j)$. Their assignment sets coincide, of size $uv^a w^{ab}$. The equality $(A+B)C=AC+BC$ is also ordered, with $uv w^{a+b}$ choices and one common boundary after the last substituted $A$ edge. The checker constructs the paths on all 216 triples of lengths from one to six.

There are two distinct requirements in $C(A+B)$ versus $CA+CB$. In the latter the two copies of $C$ can be chosen independently, giving $w^2(uv)^c$ assignments. Install an actual gate $z=x-y$ on the two outer generators, requiring $z\in E_1$. Removing the $w(w-1)(uv)^c$ failures leaves $w(uv)^c$, exactly the first count. This is the diagonal used to join two views of one RDIC object. If one first projects to the unmarked layer then $E_c$ has full projection on both legs, so an intersection on separate projections predicts no failures.

On $3(2+1)$ the two copies have numerators 1 and 2 over 3. In sixths the four gate outputs are $0,4,2,0$. The two accepted histories have the same visible inner blocks. Duplicating an independently chosen witness changes the **count**, even when a test for existence is unchanged.

Now require an online conversion with symbolic generator tokens, no rereads and no output used as scratch space. At a fixed date count distinct retained states. Ignore the position counter. Convert
\[
  G,A_1,B_1,\ldots,A_c,B_c
           \quad\longleftrightarrow\quad
  G,A_1,\ldots,A_c,G,B_1,\ldots,B_c .
\]
In the forward direction immediately before $A_c$ the first $c-1$ B choices and $G$ are all pending. Every two different such states require different suffix outputs under common remaining input. Buffering exactly these choices suffices. In reverse require validation of the duplicated generator and allow online emission before a final failure signal. Just before reading the second $G$, the receiver has to distinguish both the old $G$ for testing and $A_2,\ldots,A_c$ for emission upon success. A changed $G$ is separated by offering the first state's copy, and a changed buffered token by completing a valid stream. Thus the exact peak alphabets are
\[
                         wv^{c-1},\qquad wu^{c-1}.
\]
A promise of an already valid input removes the verification factor on the reverse path. On $4(3+2)$ the prices are 2 and 16. Interchanging the inner order reverses them. Thus even a repaired equality at the interface does not price the memory required for its chronological realization.

## Transported order and lifted readings

Stable sorting the $c$ consecutive pairs of blocks into two runs requires $\binom c2$ adjacent block exchanges, or $ab\binom c2$ adjacent edge exchanges. Each earlier B must cross each later A once. For $c=3$ a positive lift uses generators $2,4,3$ on the six occurrences. Return by the negative reverse word restores every free meridian. A positive reverse word has the same permutation and a different action. Mirroring the traversal acts on the $2c$ strands by $i\mapsto 2c-i$ on generator indices and by changing the crossing signs. The free meridian images agree after reversing the order of the letters as well as reflecting the labels. The checks use $1\le c\le6$.

After imposing the equality on $3(2+1)$ the first label disagreement is at step three. There the carry is still tied. The two fine floor records are
\[
                       011122233,\qquad 011222333 .
\]
They first differ at four and agree at the final winding. For $3(1+1)$ even the complete fine record agrees. In general with $W$ the total integer winding and $m_j$ the number of nonzero steps in the last $j$ positions, the negative reversed path has $F'_j=m_j+F_{n-j}-W$. This formula handles identity edges. The eight explicit assignment panels check every date and generated history in both orders.

## Which part of a shared point matters?

Return to the five-step comparison with 6 first, marked at a sixth, then 35 or 77. The same 7-component is required in both edges with opposite signs. Extract the positive component $q/7$ by reducing the two actual edge residues in the 7-coordinate. The extracted values agree on every tuple after accounting for sign. With equality installed internally and the name suppressed the aggregate still gives 40 crossings on either side. The [old date-three distinction](campaign56_crossingdate.md) survives.

| Retained $q$ | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---:|---:|---:|---:|---:|---:|
| Date-two crossings with 35 | 0 | 10 | 10 | 0 | 10 | 10 |
| Date-two crossings with 77 | 8 | 4 | 8 | 8 | 8 | 4 |

For the six-step extension multiply every entry by 12. Disclosing the complete address separates at date two for **every** $q$. A single purchased flag also suffices, for instance $q=1$. Out of 31 unordered nontrivial binary partitions exactly four fail, given by a shore $123,234,125,245$. These are exactly the nonempty subsets excluding 6 with signed count zero. The predicted half-turn split $123$ fails. This corrects the idea that an orientation bit automatically replaces the dated carry. On the 24 orders of the next four labels of the six-step panel, a sign does refine the joint prefix through date three from seven to nine classes, while a complete address gives twelve. Thus in this example the gate that imposes identity, the flag useful for a particular decision and the mark useful for other continuations are three different purchases.
