# Two central excursions and the price of reading their order

[Test](fiftyseven/sharedmotion.md) · [LVI drawing and conventions](campaign56_centralcut.md) · [Free calculation](fiftyseven/orderwords.py) · [Signed examples](../artifacts/campaign57/orderwords.json)

Use the same boundary $lrmb$, the nine-step loop $X=lrmbm^{-1}$ and the chronological pure moves
\[
             S=\sigma_2^{-2},\qquad T=\sigma_3^{-2}.
\]
On the two signed LVI winding differences these act by translations $(-1,0),(0,-1)$ respectively. Both fix the outer boundary and have supported disk representatives. The two words after $ST$ and $TS$ are
\[
 A=lrb\,r^{-1}b^{-1}m^{-1}brb^{-1}mb,\qquad
 B=lm^{-1}rmb=Y .
\]
They have the same endpoints, windings and both central shifts. The starting drawing is the same. We do not assume that $A$ has the old nine-edge spelling in the original chart.

## A third degree based measurement becomes a fourth degree free measurement

Use integer Magnus series, sending each meridian to one plus the corresponding letter. Write $\langle\,\rangle$ for projection onto cyclic words by summing coefficients on the distinct rotations. This projection identifies $UV$ and $VU$ on all series, so a change of base by conjugation is harmless. It preserves integral information without dividing by the size of a stabilizer.

Take any two signed histories in $S,T$ with the same signed counts. Write $\alpha$ for the difference between their signed numbers of ordered pairs $S$ before $T$, with the product of the two signs as weight. Allow any common pure substitution before the two histories and another after. Let the starting word have windings $(L,R,M,B_0)$ and set
\[
 F=Ll+Rr+Mm+B_0 b,\quad
 D=(R-M)[r,[m,b]]-(B_0-M)[b,[m,r]] .
\]
On taking the same power $n$ of each resulting word, the **based difference** vanishes through degree two and has degree-three part $n\alpha D$. The **free difference** vanishes through degree three and has degree-four part
\[
                             n^2\alpha\,\langle F D\rangle .
\]

Indeed the first corrections of the negative squares on the series algebra are degree-raising derivations
\[
 s(r)=[r,m],\quad s(m)=[m,r],\qquad
 t(m)=[m,b],\quad t(b)=[b,m],
\]
zero elsewhere. This follows directly by substituting the images of one negative square. On truncating the substitution operators after a rise of two degrees, the inverse of $1+s+s_2$ is $1-s+s^2-s_2$, and likewise for the other move. All pure-square and individual second-order terms depend only on the two signed counts. The two mixed coefficients add to the product of the counts. Thus the difference at rise two is $\alpha(ts-st)$ in chronological order. Acting on $F$ gives the displayed $D$. A common pure substitution has identity linear part and leaves this leading difference unchanged. Each commutator dies in cyclic words.

For the next term work temporarily over the rationals. Cyclic projection of $\log(UV)$ is the sum of the two projected logarithms for series with constant term one. To see this, scale every letter by a variable and differentiate. All positions of the derivative in a power become equal under cyclic projection, leaving $\langle U' U^{-1}\rangle$ and the analogous term for $V$. Both sides start at zero. Consequently the cyclic logarithm of a group word is determined by its windings. In degree four of the logarithm difference, the linear term in the augmentation series is the unknown projected degree-four difference, and the quadratic term contributes precisely $-n^2\alpha\langle FD\rangle$. The higher terms agree at that degree. This proves the integral identity.

**Support criterion.** Suppose $n\alpha\ne0$. Based detection at degree three fails exactly for $R=M=B_0$. With a nonzero based signal, free detection at degree four holds exactly when at least two of the four windings are nonzero. If $L\ne0$, monomials with $l$ record the whole of $D$. Otherwise separate the cyclic words with repeated $r,b,m$. Their three groups have nonzero integer templates multiplied, up to sign, by
\[
                 R(B_0-M),\quad B_0(R-M),\quad M(R-B_0).
\]
Each outer commutator with the repeated letter disappears and Jacobi gives the third group. The three products vanish together exactly when at most one active winding is nonzero or all three are equal. No conclusion about higher degrees follows from failure here.

For $X$ one has $D=[m,[r,b]]$. The coefficient on $\langle lrbm\rangle$ is $-n^2\alpha$, giving $-1$ and $-4$ for the two indicated powers. Directly deleting $l$ still leaves a nonzero free difference. Deleting any **one** of $r,m,b$ makes the reduced words equal. This identifies a genuine three-mark requirement despite four letters in the detecting cyclic word. The check on all 81 winding quadruples in $\{-1,0,1\}^4$ gives 9 invisible at both grades, 6 visible only at the based grade and 66 visible at both. It also checks all signed histories of lengths one to three against stable sorting and five common substitutions against both powers.

## What descends to an elliptic price?

The [joint lift theorem](campaign57_jointlifts.md) makes the distinction precise. Retain the same two independent reference quartets. The two central shifts prescribe one positive quarter turn apiece on named elliptic factors. The two orderings induce exactly the same commuting action. If the attachments are known and distinct, the price is $4M_{\rm CM}$ for each and for both, where $M_{\rm CM}=2^p$. If the second can be attached to the first leg instead, even the **individual** price can become $8M_{\rm CM}$ at fixed signed shifts. The induced plane character is still $(1,1)$, with the same reference permutations. Forgetting the $b$ mark cannot recover the attachment from the remaining $r$ shift.

A different control uses a disclosed wiring rule. Attach $S$ and $T$ to two different positive legs, assigning the **first** excursion to the first leg. The words $A,B$ now index opposite assignments. Either alone costs $4M_{\rm CM}$ and the joint price before identification is $8M_{\rm CM}$. Reading the degree-four coefficient *before installing* suffices to restore the individual price when the chart is known. This operational saving requires the wiring rule. A chronological coefficient has no such consequence for a fixed pair of commuting attachments.

## A finite frame sensor that survives every common pure motion

Use the [signed octonion automorphisms](lvi_pilot/transport.py) on the seven imaginary units and their generated group $F$ of size 96. A word of capitals in this section denotes application from left to right. In particular $BC=C\circ B$. A meridian assignment represents the free group, and trace is taken on the seven-dimensional imaginary part. Conjugating every meridian by one automorphism conjugates both returns and preserves the trace. More generally, if multiplication and inputs travel together by a linear frame $g$, the transported product is $x*_g y=g(g^{-1}x\cdot g^{-1}y)$ and the holonomy becomes $gHg^{-1}$. On this alphabet the original multiplication is preserved as well. A based vector may move when this frame changes. Equality, conjugacy in $F$, and unequal trace are three separate tests. Conjugacy in this finite group does not classify conjugacy in the full continuous group.

The LVI assignment $(I,B,AA,I)$ gives the same answer on $A,B$ above. Turn on just the last meridian. For the choice $BC$ the traces are $(3,-1)$ and after squaring $(-1,7)$. But applying a common positive square on $r,m$ kills both trace differences. **Keep the two settings $BC$ and $CB$.** For every common pure motion at least one trace distinguishes the results. The same holds for the squares. Both settings lose the distinction on the fourth powers.

This finite proof covers arbitrarily long common motions. Since $l$ reads as identity, forgetting it commutes with the pure action, leaving three meridians. Every pure action there lifts by support away from $l$. Use one braid word $t_\pi$ per permutation of these three points. The loops $t_\pi\sigma_i t_{\pi s_i}^{-1}$ generate the pure group by telescoping along any word, using inverse loops at negative steps. Pull each assignment back under these generators. It suffices to take their forward closure since they permute a finite set. The [pair orbit](../artifacts/campaign57/sharedmotion.json) has 48 states. Each produces a separation in trace in degrees one and two of the power experiment. The individual panels have failures on 4 of 12 orbit states each.

In the 96 possible settings of $b$, 32 always agree, 32 distinguish at the base on all three powers $1,2,4$, and 32 distinguish at the base on the original words but can agree on squaring. For the original words **no single setting of $b$** guarantees even a conjugacy distinction in $F$. Among the 32 settings that can ever separate conjugacy classes, 64 of the 496 unordered pairs guarantee trace distinction on both powers and another 192 guarantee distinction in finite conjugacy classes on both. Changing only $l$ cannot work since erasing $b$ equates the words.

### What changes when one can also replace a live image?

The [complete three-meridian calculation](fiftyseven/triframe.py) partitions all $96^3=884\,736$ assignments with $l=I$ into 59,884 pure orbits of size at most 256. The [archive](../artifacts/campaign57/triframe.json) classifies every support by its weakest separation on each power. The first field of each row is the sum of bits $1,2,4$ for changing $r,m,b$ relative to $(B,AA,I)$. The next three fields use 0 for equality, 1 for based distinction, 2 for finite conjugacy distinction and 3 for trace distinction. The count and an explicit assignment follow.

Keeping $m=AA$ and changing $r,b$ gives no universally separating trace. Keeping $r=B$ and changing $m,b$ gives 320 assignments that always separate by trace, 192 of which still always separate the squares by finite conjugacy. Thus two changes suffice and one is impossible with $l=I$. Even changing all three never guarantees trace separation after squaring. The [orbit enumeration](fiftyseven/_triframe.cpp) assigns a minimum over a whole orbit to each of its members. The [independent check](../test_composition57_sharedmotion.py) compares pullbacks with direct Artin substitution.

### When the reader cannot see the change of chart

The distinction between two readings in the **same unknown chart** and identifying a single given reading is important. For $BC,CB$ the possible trace signatures on one traversal are
\[
                        (3,-1),\ (3,3),\ (-1,-1).
\]
The two histories give all six oriented edges between these three vertices, with equal multiplicity. For the squares replace $3$ by $-1$ and $-1$ by $7$. No unlabeled signature identifies one history by itself. A controller sees the substitution before learning which history occurs and sends one message. The receiver gets the message and the trace signature of the unknown history. It needs **three possible messages**, exactly. Sending the predicted signature of $A$ works. Each message must separate all tails assigned to it from their heads. Two messages force both orientations of each edge to use different messages and force a two-coloring of the triangle, impossible.

Even sending the receiver all 96 *based* observations leaves the price three for one or two traversals. The [joint action](fiftyseven/sharedmotion.py) on all settings closes on 3,456 states. The directed graph of the resulting based signatures still contains a triangle as recorded in the archive. Equivalently, two messages on any such graph require the sets of possible messages at the tails of adjacent vertices to satisfy strict noncontainment in the directed sense. On a directed cycle of odd length with both endpoints also appearing as heads, each vertex must have exactly one possible outgoing message and adjacent vertices must differ. The projected two-setting signature still gives the upper bound. With just one scalar trace allowed after the message, a message now selects a setting and a decoding rule on its possible values. Exact cover over these cuts raises the optimum to **four**, even allowing all 96 choices. The two original settings and the two orientations suffice. For four traversals all trace signatures and finite conjugacy signatures coincide.

One may instead measure the cyclic Magnus coefficient itself. On one traversal the two possible integer readings always differ by one, irrespective of the common pure change. Sending the parity predicted for $A$ therefore suffices. Zero messages of side information cannot work, since the two words lie in a single pure orbit. Thus the comparison with the finite frame is operational. A reader allowed the ordered coefficient needs one bit of calibration. A reader supplied every setting of the fourth finite image needs a trit.
