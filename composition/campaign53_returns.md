# Campaign LIII · Which cyclic readings survive closure and forgetting?

[Scope](campaign53_plan.md) · [LII calculation](campaign52_readings.md#two-stems-and-the-first-visible-degree) · [Orbit tables](../artifacts/campaign53/necklaces.json) · [Closure tests](../artifacts/campaign53/stabilize.json) · [Rooted words](../artifacts/campaign53/rootmarks.json)

## Three changes of observer

Distinguish a free change of base of a loop, a common transport of two marked readings and **independent** presentations of two closed links. Use oriented components, with one distinguished traveler whose loop is read in the complement of the remaining unlink. Forgetting puncture names never forgets which component is being read. We study linear combinations of cyclic coefficients over $\mathbb Z$ or $\mathbb Q$. A common permutation can also preserve nonlinear data, such as the multiset of absolute coefficients. The linear classification below concerns all scalar weights that are independent of puncture names on the ambient cyclic space.

Write $\langle W\rangle$ for projection of a homogeneous noncommutative polynomial to necklaces, summing over distinct rotations. Write $[W]$ for the further projection forgetting all names. A basis of this quotient is given by equality patterns on circular positions. Rename the letters of each rotation in order of first appearance, beginning with 0, and take the lexicographically least list. Two words agree here exactly when one can be renamed and rotated to the other. Thus arbitrary integer weights on these patterns are precisely the invariant linear observations. Identifying the variables themselves is a different operation and collapses the private brackets.

For each word $g$ observe
\[
             \langle (M(g)-1)^2\rangle
\]
with the integral Magnus substitution $x\mapsto 1+X$. Changing the base conjugates the series by a unit and leaves this reading unchanged. An oriented meridian changes by conjugation and possibly a permutation of labels. On the first nonvanishing homogeneous part the induced map is the permutation alone. This holds also for the first nonzero part of a *difference* under a common change, because substitution respects the cyclic quotient. If the two changes are independent, lower parts can enter a higher difference. Section 5 gives an actual obstruction.

## 1. Disjoint and shared letters

Use the LII return. Conjugate the commutator with leading bracket $T_i$ by stem $i$ to obtain $A_i$. Use the same stem with bracket $T_{p(i)}$ for $B_i$. Let
\[
 X=(\prod A_i)^{-1}\prod B_i,\qquad Y=\prod(A_i^{-1}B_i),\qquad r_i=p^{-1}(i).
\]
Use either disjoint brackets $T_i=[a_i,b_i]$ or brackets $T_i=[h,b_i]$ sharing one letter. All $b_i$ are distinct. Stem letters are disjoint from the brackets. Denote the linear terms of the stems by $S_i$ and put $s_i$ equal to the sum of coefficients in $S_i$.

The original degree test holds for **both** designs. For a nonidentity permutation the first transported difference is in degree seven if some $S_{r_i}\ne S_i$, and in degree eight otherwise. To see the shared-letter extension, products of abstract generators $T_i$ embed in the free algebra by selecting the forward spelling $h b_{i_1}\cdots h b_{i_k}$. The cubic part of either return is
\[
   D=\sum_i[S_{r_i}-S_i,T_i].
\]
Write $P,Q$ for the fourth parts after setting all stem letters to zero. Write $Z$ for the full fourth-part difference. Here are the coefficients in the basis $[T_i,T_j]$ for $i<j$, extended by skew symmetry.
\[
 x_{ij}=-[r_i>r_j],\qquad
 z_{ij}=-[r_i\ge j]-[r_j<i],\qquad
 y_{ij}=x_{ij}-z_{ij}.
\]
Inside scalar formulas square brackets also denote indicators. Sorting the full products gives $P$ with matrix $x$. Moving inverse factors to the front gives $Z=\sum_{i<j}[T_{p(i)}-T_i,T_j]$ with matrix $z$, hence $Q$ with matrix $y$.

When $D\ne0$, rotate the degree-seven term $2\langle DZ\rangle$ to its one stem letter. At a letter whose coefficient vector is nonzero this yields twice $[L,Z]$ for a nonzero linear combination $L$ of the $T_i$. In the abstract free algebra the only homogeneous quadratics commuting with $L$ are multiples of $L^2$, by making $L$ the first generator and comparing words. $Z$ is nonzero and skew. When $D=0$, specialize to two adjacent indices beginning at the first moved position. Exactly one of $P,Q$ contains that bracket. In the shared design its square has coefficient four on the cyclic alternating spelling $h b_i h b_j h b_i h b_j$. In the private design the corresponding coefficient is two. Thus the leading transported difference still separates before forgetting. The identity gives identical words.

## 2. A complete linear calculation after forgetting

Define the integer statistics
\[
 \Delta=\sum_{i<j}(x_{ij}^2-y_{ij}^2),\qquad
 R=\sum_i(i-r_i)^2,\qquad
 G=\sum_i(s_{r_i}-s_i)(i-r_i).
\]
In each design let $A,B,C$ denote the following anonymous templates, using a fresh stem letter $s$.
\[
 A=\big[[s,T_1][T_1,T_2]\big],\quad
 B=\big[[T_1,T_2]^2\big],\quad
 C=\big[[T_1,T_2][T_1,T_3]\big].
\]
The outer brackets perform the equality-pattern projection. For $n<3$ use the same formal templates, with absent combinations having zero coefficient. The projected first differences are

| Leading degree | Disjoint letters | Shared first letter |
|---|---|---|
| 7 | zero | $2G A$ |
| 8 | $\Delta B$ | $\Delta B+(R-2\Delta)C$ |

For degree eight the hypothesis is $D=0$. Alternatively remove the stem components first, in which case the same eighth-degree formula holds for every stem choice. With constant linear stems on cycles but different stem words, the fourth parts can have a common term $K$. Its summands are brackets of a degree-two stem commutator with a private bracket. Indeed linear conjugation terms match under the reindexing and the quadratic difference of two stems with the same linear part is a sum of commutators, as seen by reordering the stem letters. Then $K^2$ cancels and the cross term with $Z$ vanishes after forgetting by exchanging the two stem letters in each summand.

**Proof of the table.** A bracket appearing once in a product of disjoint private brackets kills that summand on forgetting, by interchanging its two letters. Thus only squares survive. With a shared first letter the three-distinct-index cubic products still disappear by exchanging the two unused private indices in the skew bracket. The remaining coefficient is twice
\[
 \sum_{i<j}\big((s_{r_i}-s_i)-(s_{r_j}-s_j)\big)z_{ij}.
\]
The row sum of $z$ at $i$ is $i-r_i$ by contracting the expression for $Z$ above with the all-ones vector in the second slot. The row sum of $x$ is the same, by counting inversions before and after $i$. Thus $y$ has zero row sums and the displayed scalar is $2G$. For the fourth-part squares the products on four different indices vanish by a transposition. The remaining terms are squares and two brackets meeting at one index. Orient each meeting pair out of the common index. For a skew matrix $v$ their ordered coefficient is
\[
 \sum_i\left(\sum_j v_{ij}\right)^2-2\sum_{i<j}v_{ij}^2.
\]
Subtraction proves the claim.

The [template expansion](fiftythree/_rings.py) gives exact integral scales. The three disjoint templates have respectively 0,6,0 nonzero patterns. The sole nonzero one has coefficient gcd 8. The shared templates have 12,14,24 patterns with gcd 1,2,2. The latter two have disjoint support, with letter multiplicities $(4,2,2)$ and $(4,2,1,1)$. For instance the degree-seven pattern `0010123` has coefficient $-1$ in $A$. The squared and meeting templates are nonzero already at `00101022` and `00101023` with coefficients 4 and 2. These small expansions certify the zero and independence assertions over characteristic zero and specify the factors lost before reduction modulo a prime. Swapping the two individual letters of every private pair independently forces even multiplicities for disjoint survival. If arbitrary individual component orientations are also forgotten, odd multiplicity at any letter kills its coefficient under an independent sign change. Only the squared template remains from this table in that stricter linear model.

In particular the shared design recovers $R$ as the second coefficient plus twice the first, so every nonidentity permutation survives degree eight. In degree seven, the linear ramp $s_i=i$ gives $G=-R$. One exceptional unit mark at position $j$ gives $G=p(j)+r_j-2j$. This can vanish at a moved interior position, already at $j=1$ for $p=(2,0,1)$ in zero-based notation. It is positive at a moved first position.

**Forgetting can identify entire words.** For $p=(2,3,0,1)$ and empty stems write $A,B,C,D$ temporarily for the four disjoint private commutators. The two words are
\[
 D^{-1}C^{-1}B^{-1}A^{-1}CDAB,\qquad A^{-1}CB^{-1}DC^{-1}AD^{-1}B.
\]
Substitute $A\mapsto D^{-1},B\mapsto B,C\mapsto C^{-1},D\mapsto A$. Each inverse is implemented by swapping the two letters. This is a relabeling of whole free words. It explains a failure at every degree for that observer. It does not assert an isotopy of unmarked links. With a shared letter $R=16$, $\Delta=0$, and the meeting template separates.

## 3. Sharp range of the disjoint scalar

For every $n\ge2$,
\[
 -\left\lfloor\frac{n-1}{2}\right\rfloor^2
       \le \Delta\le \binom n2 .
\]
The upper equality is unique at reversal. Indeed $x$ has to use every inversion. At reversal exactly one of the two conditions defining $-z$ holds in every pair, so $y=0$.

For the other direction divide the positions of $r$ into $P=\{i:r_i\ge i\}$ and $Q=\{i:r_i<i\}$, of sizes $p_+,q$. Let $N$ be the number of inversions internal to these two classes, and $H$ count pairs $r_j<i<j\le r_i$. Then
\[
                 \Delta=q+2N-2H.
\]
Here is a derivation. Put $c=-z_{ij}$ and $e=[r_i>r_j]$. Each pair contributes $2ec-c^2$. The total of $c$ is $2t-q$ for $t=\sum_{i\in P}(r_i-i)$. For a cut just before $j$ let $h_j$ count positions $i<j$ whose values are at least $j$. This equals the number of positions at or after $j$ with values below it. Then $\sum_j h_j=t$. The within-class sum of $c$ is $\sum_{j\in P}h_j+\sum_{j\in Q}(h_j-1)=t-q$. In the first sum count pairs ending at $j$, in the second count pairs beginning at $j$. Every internal inversion has $c=1$. Every cross-class pair with $c>0$ is an inversion. The value 2 occurs exactly $H$ times. Substitution gives the identity.

For a fixed $i\in P$, at most $h_i$ later positions can end below $i$, and $h_i$ is at most the number of earlier positions of $P$. For a fixed $j\in Q$, at most $h_j$ earlier positions can end at or above $j$, and $h_j$ is at most the number of remaining positions of $Q$ including $j$. Consequently
\[
  2H\le\min\{p_+(p_+-1),q(q+1)\}.
\]
The resulting lower bound $\max\{-q^2,q-p_+(p_+-1)\}$ decreases on the first branch and increases on the second. Its unique minimizing integer is $q=\lfloor(n-1)/2\rfloor$. The rotation $r_i=i+q\bmod n$ attains it.

One can also count the minimizers. For this paragraph number positions from one. Equality requires both classes internally increasing and $H=q(q+1)/2$. Write the positions and values of the negative class as $b_t,c_t$, $1\le t\le q$. Every later negative value must be below $b_1$. For the cut at $b_t$, the $q-t+1$ positive positions crossing it are the last such positions before the cut. The first of them has positive rank $b_t-q$. All of them must exceed $c_t$. Since the first $c_t$ positions are positive, the condition is precisely $b_t-c_t\ge q+1$. Conversely these inequalities give all those crossings. For odd $n$ they force $c_t=t$, $b_t=q+1+t$. For even $n$ the $c_t$ omit one rank $v$ of $1,\ldots,q+1$ and the $b_t$ omit one rank $u$ of $q+2,\ldots,2q+2$. The inequalities are $u\le v$, giving $\binom{q+2}2$ possibilities. The empty negative class at $n=2$ also gives one.

The [enumeration](fiftythree/necklaces.py) checks every permutation through nine and 232 direct expansions through four including equal linear stems with different quadratic terms. At nine, 11,005 permutations give zero gap including the identity, and 20,725 give negative gap. Reversal and the minimum are unique there.


## 4. Closing the braid and stabilizing an actual component

The topological inputs are the [Artin action on punctured-disk meridians](https://winterbraids.math.cnrs.fr/archives/winterbraids7/entrepot/DR_III.pdf#page=4), the [closed-braid Wirtinger presentation](https://murakami.w.waseda.jp/slides/Waseda2019handout.pdf#page=3) and [Birman and Brendle on Markov moves, Figure 7 and Theorem 2](https://arxiv.org/pdf/math/0409205#page=18). We fix our crossing convention explicitly. The calculations with the two words, projections, and update checks are deductions here.

Given a free word on $r$ punctures, realize the traveler by a strand moving around stationary strands. Deleting the traveler leaves the unlink. Its complement has free meridians, also given directly by the identity stationary braid presentation. The traveler gives a conjugacy class of loops in that complement. An isotopy respecting the distinguished component and the orientations takes each other meridian to a conjugate of the corresponding meridian, possibly permuted. This supplies the geometric domain for the first-homogeneous transport argument. It covers arbitrarily many changes of presentation when those conditions hold. It does not keep a chosen puncture spelling fixed or extend the construction to an arbitrary sublink with additional relations.

The [crossing implementation](fiftythree/_markov.py) uses the update $(l,r)\mapsto(lrl^{-1},l)$ at a positive crossing and its inverse at a negative crossing. Project away the moving component's meridians. A traveler undercrossing records the conjugator on the left. To realize a letter, take the moving strand over all intervening strands, use the signed double crossing with the specified strand and retrace the overpasses. The positive double crossing records its generator and the negative one its inverse. Compose the bands in reverse word order for this left-product convention. The code checks that the original word and identity permutation are recovered in both choices of starting side.

Append $\sigma_m$ or $\sigma_m^{-1}$ on a new last strand when the old count is $m$. The old last and the new strand are on the same closed component. If this is the traveler, follow both strands before closing its word. If it is stationary, impose the closure relations on its two meridians. The unmodified stabilization identifies these generators. Following a conjugation the test solves actual relators by eliminating a letter appearing once in a relation, substituting everywhere, freely reducing and repeating. Verify that every remaining relator vanishes and exactly one free meridian per stationary component remains. The [experiment](fiftythree/stabilize.py) also conjugates across the new strand and adds a second stabilization of opposite sign. It starts the traversal at every occurrence of the traveler in the top row.

| Extra strands | Traveler cycle size | Eliminated stationary generators | Paired presentations |
|---:|---:|---:|---:|
| 1 | 1 | 1 | 72 |
| 1 | 2 | 0 | 72 |
| 2 | 1 | 2 | 24 |
| 2 | 3 | 0 | 24 |

All 192 pairs retained the transported leading difference on every start. In 240 paired starts a free word changed and 320 individual seventh-degree arrays changed. Each eighth-degree individual leading array was preserved after transport. The stabilized tests compute the loop from crossings and closure relators. They do not model stabilization by appending an unused variable to the original Magnus series.

## 5. When presentations can change independently

If $D=0$, the individual degree-eight parts are leading or zero and the anonymous templates apply separately. For $D\ne0$, a change tangent to the identity can alter the seventh-degree reading of one closed component. To degree two each based meridian $x$ changes by $x+[v_x,x]$, with $v_x$ a linear combination of letters. Denote by $\partial_{xy}$ the derivation replacing an occurrence of $x$ by $[y,x]$ and summing over occurrences. The change to degree seven is the corresponding derivation of the sixth-degree reading $\langle D^2\rangle$. These derivations descend to the cyclic quotient. In particular any projection to words with exactly one stem occurrence kills the entire change because $D^2$ has at least two. The marked stem set can travel without preserving the individual names within it. In this model the table in Section 2 remains valid on that projected part.

**One stem even without colors.** Take the shared-letter design and suppose $D$ uses only one stem letter $s$. The coefficient of the anonymous pattern $K=$ `0010123` is unchanged under arbitrary independent meridian basing changes. It detects $-2G$ in the difference. To check the cancellation it suffices to apply $\partial_{xy}$ to
\[
  \langle [s,T_i][s,T_j]\rangle
\]
for $i=j$ and $i\ne j$. The result can use only the displayed letters and at most one new one. With $s,h,b_i,b_j$ named $0,1,2,3$ and one additional letter 4, exhaust all 25 ordered choices in each case. The [integer coefficient test](fiftythree/necklaces.py) obtains zero at $K$ every time. For $i=j$ the starting multiplicities $(2,2,2)$ cannot even reach $(3,2,1,1)$. The enumeration includes all choices of the two private indices and uses distinct rotations in every sum. Thus this scalar applies separately to these closed links. The single-stem hypothesis is on the leading cubic, which is itself transported by renaming.

**Two stems and no colors.** There is an obstruction even to using a different invariant linear combination. Use the same five names, with 4 a second stem $t$. Write $F_s=[s,T_1-T_2]$ and similarly $F_t$. For $H$ one of $s,t,s+t$ let $J_{ij}(H)$ be the anonymous change to the individual seventh-degree reading for cubic $F_H$ under a full positive twist on $i,j$. The sign of the cubic is immaterial. On these degrees a full twist contributes precisely $(\partial_{ij}+\partial_{ji})\langle F_H^2\rangle$. This follows by composing the two adjacent half twists, or by conjugating the adjacent case along the intervening punctures. All three cubics occur up to sign for the two-position swap with first stem $s,t,st$ respectively and the second empty. The unused stem is allowed as a fifth puncture.

The following identity holds **on every necklace pattern** after forgetting.
\[
 8A=-J_{01}(s)-6J_{02}(s)+4J_{04}(s)-6J_{12}(s)
       +2J_{01}(t)-2J_{01}(s+t).
\]
The finite check computes all six changes both from the actual words acted on by positive and inverse half twists and by the indicated derivations. As a smaller intermediate identity, $\partial_{01}\langle F_s F_t\rangle$ projects to $-2A$. The second half of a full twist can contribute additional patterns. Keeping only the multiplicity class of $A$ in that intermediate calculation would miss them. For the last full twist the fixed scalar $K$ itself changes by four. Any linear integer or rational observation of the anonymous seventh part invariant for *independently* chosen presentations on this whole family annihilates all six changes and therefore $A$. This rules out the entire leading line for this model. It leaves colored, nonlinear and joint lower-degree observations open.

## 6. Changing the first position and testing an actual incoming word

There is a separate change of root involving the order of the positions, as opposed to a permutation of puncture **names**. Move the first position to the end and carry $p$ with it. If the first position is fixed, $R$ is unchanged. Otherwise the only two displacements whose lengths can change are the incident ones, and
\[
                 R'-R=2n(n-G_0),\qquad G_0=p(0)+r_0 .
\]
Thus the single-stem seventh-degree measurement at the first position gives exactly the correction to the eighth-degree displacement measurement. Use empty stems for $R$. At a fixed first position $G_0=0$ and the seventh reading is zero. This also follows from the one-stem invariant of Section 5.

Apply this to a shortcut parity word $w$ of length $n$ and weight $s$. Define $p$ to cycle its one-positions in their forward circular order and fix the other positions. This is a new choice of observer on a finite history. Every test word is checked on a positive integer start by solving $3^s u+B(w)\equiv0\bmod 2^n$ and actually executing the shortcut. No convergence or first-visit conclusion follows from this finite test.

For $s\ge2$ the bit $[G_0\ne0]$ equals the first parity bit. For $s=0$ it is zero. For $s=1$ the ordinary permutation is the identity. Add one designated extra occupied position at the end in this case and the same test works. It gives the missing mark for the [forward offset transport](campaign53_collatz.md#rotating-the-mark). The backward problem differs. Even keeping $s$, the rotated residue, the first bit, $R$ and $G_0$ fails at length ten. Words `1100000011` and `1110000001` both give $(4,29,1,132,10)$ with old residues 29 and 2 modulo 81. The extra trit from the offset proof still suffices.

**Recovery from the eighth readings alone at all roots.** Write $R_i$ for the reading at position $i$. At an occupied position let the incoming and outgoing circular gaps be $u,v$. Then $G_0=n-u+v$ when moved and $(R_{i+1}-R_i)/(2n)=u-v$. At a zero position the difference vanishes. The singleton case has identical gaps. Thus every nonzero difference identifies a location of changed gap and specifies the change. Between consecutive such locations the distance $m_j$ along the circle is a multiple of the common gap $g_j$. The changes specify all $g_j$ up to an additive constant. The known weight
\[
                           s=\sum_j m_j/g_j
\]
is strictly decreasing in that constant over positive gaps. Hence there is a unique solution, and stepping by those gaps reconstructs every occupied position.

If all differences vanish and $s>0$, all gaps are equal. The ambiguity is exactly the $d=n/s$ phases of that periodic pattern. At $s=0$ the word is determined. Including the incoming residue $B(w)\bmod 3^s$ reduces the worst number of remaining phases to
\[
                \left\lceil d/(2\cdot3^{s-1})\right\rceil .
\]
Indeed at phase $t$, $0\le t<d$, the offset equals $2^t\sum_{j=0}^{s-1}3^{s-1-j}2^{jd}$, with the sum a unit at three. The powers of two repeat modulo $3^s$ with period $2\cdot3^{s-1}$. Odd exponents cannot give one modulo three. Starting with $4=1+3$, cubing increases the valuation of the difference from one by exactly one, while raising to a positive exponent prime to three leaves it unchanged.

The [decoder](fiftythree/rootmarks.py) checks every word through length 16, including direct Magnus measurements through length five. At length 16 there are 65,510 distinct profiles together with weight. Exactly 65,506 words are unique. The other 30 lie in four phase families of sizes 16,8,4,2. With the residue included, the largest remaining sizes at weights one and two are eight and two. Every larger weight is then resolved. These are exact sufficiency statements for this fixed set of readings. The repeated observation cost has not been optimized.
