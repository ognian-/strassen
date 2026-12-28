# Two thirds of a lap can be necessary even with all cyclic powers

[Prediction](fiftysix/window_plan.md) · [LV definitions](campaign55_phasepair.md) · [Checker](fiftysix/twothirds.py) · [Words and switches](../artifacts/campaign56/twothirds.json) · [Tests](../test_composition56_twothirds.py)

Supply the multiset of **all** cyclic windows of a given length, retaining the order inside each window. At slope two, even with full cyclic power, closed schedules of length $n=18h$ can require windows of $2n/3-7$ readings. The exact threshold on the following examples is one less for the joint letter and reading record. For any alphabet, windows of length $\lceil 2n/3\rceil+1$ determine a length-$n$ word up to rotation. Therefore $2/3$ is the sharp leading constant in the worst case along these sizes. This leaves an additive gap for the unrestricted finite extremum.

## What the starting point hides

With $M=2^n-1$, use the [LV values](campaign55_phasepair.md) $J_i=\sum_{j=0}^{n-1}2^j d_{i+j}$, for digits $d(E)=1,d(N)=-1,d(D)=0$. Write $J_i=R_i-Mu_i$ with $0\le R_i<M$. Exclude the three constant words, the only cases with a zero residue. Indeed any nonzero highest signed power of two dominates all the previous ones, and equality with $\pm M$ requires all signs equal. Then $u_i$ is one bit and
\[
  2R_{i+1}=R_i+M(R_i\bmod2),\qquad
  d_i=(R_i\bmod2)+u_i-2u_{i+1}.
\]
Thus a single unordered residue specifies the entire ordered residue cycle up to rotation. Every legal circular assignment of the bits giving digits in range produces the readings by uniqueness of the periodic affine recurrence. Equality of reading multisets means precisely equal numbers of negative lifts in each residue phase. An ambiguity requires a repeated residue cycle. A window of readings retains the ordered lift bits at that phase. A practical state for a piecewise chart must keep the current bit when the next digit matters, even after the residue is known. A prescribed continuation distinguishes two current lifts by using the same allowed next bit when available, or by the change of legal transitions. A full labelled row in the model below determines both lifts at each switch.

At rational slope $p/q$ in lowest terms, scale each evaluation by $q^{n-1}$. If $|p|>2$ or $q>2$, a single exact value determines its entire rooted word. Otherwise the difference polynomial of two words, after stripping initial zeros, would have a nonzero constant and leading coefficient of magnitude at most two with rational root $p/q$. The rational-root divisibilities rule this out. The same proof at slopes $\pm2,\pm1/2$ does not apply. Reversing the word exchanges reciprocal slopes up to the common scaling, and on even lengths alternating the digit signs exchanges opposite slopes with a known phase sign. Such recodings need separate checks of closure and power. At slope one all rotations read the digit sum. At minus one on even lengths they alternate a signed sum. These exact statements do not estimate the precision needed for inversion.

## Three equal changes at unequal spacings

Put $U=\mathrm{ENNDED}, V=\mathrm{NDENED}$. Each block uses every letter twice. Replace three $U$ blocks in a circle of $3h$ blocks by $V$, for $h\ge2$. The first list of marked block indices is $0,h-1,2h-1$, the second $0,h-1,2h$. The oriented spacings are $(h-1,h,h+1)$ and $(h-1,h+1,h)$. Thus the schedules are closed for the physical velocities $1,i,-1-i$.

For any common scalar coding of the letters the velocity polynomial is
\[
 U(z)\sum_{j=0}^{3h-1}z^{6j}+(V(z)-U(z))\sum_{j\ {\rm marked}}z^{6j}.
\]
At each $n$-th root where the first sum survives, the second sum equals three in both cases. Elsewhere the two marker sets are related by reflection and translation, hence have the same Fourier magnitude. This proves equality of all cyclic powers.

The digit change in a single block has polynomial $(z-2)(1-z^2)$. At two it changes only the two readings starting at offsets 1 and 3 of that block. Each change has magnitude $M$ by the recurrence. The reference period has value 11 at its initial phase on length six. Its residue period is six, since the iterates of division by two modulo 63 on 11 have that period. Repetition multiplies the residues by $M/63$. Hence the full reading at any position identifies its block phase. The letters alone also reveal the phase on any window of at least seven letters, since ED occurs exactly once per block at offsets 4 and 5.

A window meeting the changed sites of at most two marked blocks has its distribution fixed by the one- and two-point counts of the marker set. More precisely, for a given starting phase use only those blocks having a potentially visible change inside the window. Their restricted binary vectors have weight at most two, so each two-point count gives an exact pair multiplicity. Subtraction gives the singles and then the empty choice. This is the inclusion–exclusion step where the power information suffices.

The shortest span from the last changed reading of a first marker to the first changed reading of a third one runs across the two smallest gaps. Its inclusive length is
\[
     6((h-1)+h)+1+1-3=12h-7 .
\]
The three marks and both intermediate spacings are then visible, and the other orientation lacks that ordered triple. The reading endpoints determine the phase, and every changed offset in the window recognizes its block. For letters the two extreme offsets are 3 and 0, giving $12h-8$. The joint record has those same extreme offsets. These are exact first unequal lengths. Returning one controlled origin at offset 1 in block $2h-1$ separates immediately. Of the $18h$ matched absolute starts exactly four give different single readings. If the origin is arbitrary, one query at it has no such guarantee.

## Upper bound for an arbitrary alphabet

Here is a direct proof. Take $L=\lceil 2n/3\rceil$. Use length-$L$ strings as vertices and the supplied length-$(L+1)$ windows as directed edges from prefix to suffix. Label duplicate copies arbitrarily. A reconstruction is a single Euler circuit spelling one cyclic word. The graph remembers the next $L$ letters at each vertex on every traversal.

Any two such circuits are related by the following moves. At a wrong successor change, swap the successors of two arriving edges at the same vertex so one now agrees with the target circuit. This splits the circuit into two. A target transition must cross between them. Swap the successor of its incoming edge with the current predecessor's successor of its desired next edge, at their common vertex. This rejoins them. Neither swap breaks any previously correct successor, by bijectivity, and the first newly corrected one cannot be a crossing. Thus the procedure terminates. With four distinct cuts the two pairs alternate on the old circuit, changing cyclic pieces $ABCD$ to $ADCB$. With three distinct cuts all are at the same vertex and two of three pieces exchange.

For three cuts take the two shortest pieces. Their combined length is at most $2n/3$. Either order is a path from the repeated vertex, so both orders spell the same prefix of its known length-$L$ string. This suffices up to rotation.

For four cuts write $A,C$ for the paths from vertex $U$ to vertex $V$, and $B,D$ for the returns. The vertices need not be distinct. Write their lengths $a,c$ and $b,d$. By rotating and, if necessary, interchanging which circuit is called old, assume $a\le c,b\le d$. Write $P=a+b$ and consider the infinite periodic word $(AB)^\infty$. Its length-$L$ prefix is $U$ and its length-$L$ segment at $a$ is $V$.

If $d\ge n-L$, then $P+c\le L$. Thus $C$ is also a prefix of this periodic word, and the length-$P$ segments at $a,c$ both begin with the same $P$ letters of $V$. Their displacement $c-a$ is a period of the infinite word. Writing $C=TA$ for the initial $c-a$ letters $T$ followed by $A$, we have $TAB=ABT$. Thus $ABC=CBA$, which gives the same cyclic spelling after exchange. If $c\ge n-L$, interchange the two directions of travel in this argument, taking $B,D$ as the outward pieces.

Otherwise $c,d<n-L$, so $P>2L-n\ge n-L$. Put $X=c-a,Y=d-b$. If either vanishes the corresponding two pieces coincide. For positive $X,Y$, the suffix $U[a:L]$ has period $X$ since continuations after both $A$ and $C$ start with $V$. The prefix $U[0:L-b]$ has period $Y$ by using both return paths starting at $V$. The overlap has length $L-P\ge n-2P=X+Y$. On any interval of length $X+Y$, moving by $X$ modulo $X+Y$ uses steps $X,-Y$ and connects each residue class modulo $\gcd(X,Y)$. Consequently the overlap has the common divisor as a period. Extend this equality to both ends by their respective periods. Now $U$ has period $X$, and $P+X\le L$. Its first $P$ letters repeat at $X$, forcing $X$ to be a period of $(AB)^\infty$. Again $ABC=CBA$. This completes the proof.

The checker also gives each cut position its own letter and identifies exactly those required by the two repeated length-$L$ vertices, for every four-cut spacing through length 20. Rotation equality in this finest coloring implies equality for all its coarsenings. The construction and the bound use multisets with multiplicities. A list of distinct windows without counts has no such Euler specification.
