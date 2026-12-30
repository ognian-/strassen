# Turning a signed relation between three Hecke readings into positive lists

[Global question and conventions](conjugate.md) · [Cofactor computation](thin.md) · [Implementation](positive_probes.py) · [Checks](../../../artifacts/campaign57_pilot/gln_positive_probes.json)

Start with **any** three tests in the [Gaussian input and probe group](conjugate.md#the-question-and-the-range-settled-here). Normalize them by absorbing the first twists into the unknowns. Undo this absorption at the end. [Repeated coordinates and the four-group exception](conjugate.md#a-degeneracy-that-matters-if-the-twists-are-arbitrary) already give a counterexample at every rank. In every other case some evaluation of the normalized rows
\[
  (1,s,t,st),\qquad (s,t)=(1,1),(X,Y),(Z,W)
\]
has rank three. Work over the integral group ring before evaluating. Write $v$ for the four signed maximal minors with sign $(-1)^i$ on deleting column $i$, starting at zero. Put $V=XYZW$. Write $\xi,\eta$ for the two normalized base twists in the second row, so $\xi^\sigma=X\xi$, $\eta^\sigma=Y\eta$. The products $L,R$ of the two noninitial twists on the respective axes obey $L^\sigma=XZL$, $R^\sigma=YWR$. Write $M=LR$. Reversing the four columns is even, giving
\[
            M^\sigma=VM,\qquad Vv_i^\sigma=v_{3-i}.
\]

A rank lower bound here requires **two positive lists on each side**. We must actually change one of $AB,A^\sigma B,AB^\sigma,A^\sigma B^\sigma$ while preserving all three readings. Producing a signed kernel vector alone would leave this step open.

## A general integral construction

If a signed relation $D$ has $D_0^\sigma=D_3$, $D_1^\sigma=D_2$ and $\sum D_i=0$, then $D_0+D_1$ is skew under $\sigma$. Write it as $P-P^\sigma$ integrally by selecting a representative of every two-element orbit with its signed coefficient. Fixed positions have coefficient zero. With $Q=D_0-P$,
\[
   D=(P+Q,-P^\sigma-Q,-P-Q^\sigma,P^\sigma+Q^\sigma).
\]
There is no division by two.

Take a fresh quadratic ray character $\delta$ such that $e=\delta^\sigma/\delta$ has order two, as in [the supply of characters](conjugate.md#reading-characters-and-choosing-the-probes). Then $e^\sigma=e$. For any formal signed sum $F$ let $[F]$ replace each negative occurrence $-m$ by the **positive** entry $em$. Expand before specialization, retaining coincidences. We have
\[
            (1-e)[F]=(1-e)F,\qquad (1-e)(1+e)=0.
\]
Use the two candidates, indexed by $\epsilon=1,e$,
\[
           A_\epsilon=\delta(\epsilon+[P]),\qquad
           B_\epsilon=\delta^{-1}(\epsilon+[Q]).
\]
Their four product differences in order are $(1-e)D$. For example, the common product of the two bracketed sums cancels, leaving $(1-e)(P+Q)$. Conjugating the first factor contributes $e$, reversing the sign on multiplication by $1-e$. This construction works for any system with a normalized unmarked reading and such a conjugation-compatible relation. Moving an invariant signed sum from $P$ to $Q$ preserves the difference and changes the two support budgets.

### Five and five

For $D=Mv$ take
\[
       P=MX(Z-1)(Y-W),\qquad Q=MY(Z-X)(W-1).
\]
Direct expansion gives $P+Q=Mv_0$ and $P-P^\sigma=M(X-1)(Z-1)(Y-W)=M(v_0+v_1)$. Each expression has four signed slots. Thus the two input lengths are five. A rank-three evaluation extends with $e=-1$ by choice of the fresh conductor, so some label really changes. The rows annihilate the entire difference as a group-ring identity. This costs just **one changed entry on each side**.

For the specified formal cofactor and this one-entry construction, the sizes are optimal. The coefficient norms of $M(v_0+v_1)$ and $M(v_0+v_2)$ are eight, the latter from $M(Y-1)(W-1)(Z-X)$. Therefore each of $P,Q$ needs at least four terms before specialization. There is no lower bound here on the costs of other lifts.

## Shorter asymmetric inputs

In each formula below the two candidates agree when $e=1$. At $e=-1$ it suffices to check their first two product differences are $2M(v_0,v_1)$. The final two follow by conjugation. This proves the integral identity since the decomposition into $e=\pm1$ is injective on the integral group ring with the auxiliary involution. Equivalently, expand using $(1-e)[F]=(1-e)F$. The identity specializes even when some old twists satisfy extra relations.

**Two and eight.** Set $z=\xi^{-1}$, so $z^\sigma=z/X$. Use
\[
 U=(Z-X)Y(W-1),\qquad J=(1-Z)(W-Y).
\]
Then $v_0=U+XJ$, $v_1=-U-J$. Put
\[
 \begin{aligned}
 A&=\delta(1+z), & A'&=\delta(1+ez),\\
 B&=(M/\delta)[U+(X/z)J], & B'&=(M/\delta)[-U+(X/z)J].
 \end{aligned}
\]
The cross terms cancel. The two conjugate first inputs contribute $-\delta(1\pm z/X)$ at $e=-1$, giving the second identity.

**Three and six, or four and four.** Put
\[
 T=\delta LZ(1-X),\quad S=(W-Y)/(\delta L),\quad D=(Z-X)W(Y-1).
\]
At $e=-1$ we have $T^\sigma=\delta L(1-X)$. Direct expansion gives $D+TS=v_0$ and $-D-T^\sigma S=v_1$. For the first size take $F=1,J=D$. For the second use
\[
            F=\delta\eta(1-Y),\qquad J=-(Z-X)W/(\delta\eta).
\]
In each case $F^\sigma=F$ and $FJ=D$ in this component. Use
\[
 \begin{aligned}
 A&=\delta([F]+[T]), & A'&=\delta([F]+e[T]),\\
 B&=(M/\delta)[J+S], & B'&=(M/\delta)[-J+S].
 \end{aligned}
\]
Multiplication gives the two required identities. In each of these constructions the same nonvanishing argument as at five and five applies.

## Which ranks can be added?

A common pair $\{1,e\}$ can pad either side arbitrarily. Its product with the opposite input difference, also after conjugation, vanishes. Thus five and five covers **every pair of odd ranks at least five**. The three asymmetric constructions give every even pair starting at $4,4$, rank two against all even ranks starting at eight, and every odd rank at least three against even ranks starting at six.

**Four and nine.** In the two-by-eight construction take an independent cubic norm character $o$. Multiply both first inputs by $\{1,eo\}$. In both second inputs replace one common occurrence $m$ from the $J$ part by $\{meo,meo^2\}$. The correction vanishes in every difference because
\[
                 (1+eo)(eo+eo^2-1)=(1+e)o^2.
\]
The original discrepancy is multiplied by $1+eo$, nonzero at $e=-1$ with $o$ primitive. This gives every even rank at least four against every odd rank starting at nine.

All these are **four-reading** cases by the [upper bound](conjugate.md#reading-characters-and-choosing-the-probes). The signed identities use the given tests to construct new input characters and keep the conjugate entries dependent on them. They hold for entire global character multisets. They do not require a place simultaneously realizing arbitrary complex evaluations of the test symbols.

## Checks

The [program](positive_probes.py) builds both positive inputs in an abelian group with the stated action of $\sigma$. It recomputes all four labels by products, all three measurements and all four signed differences against the independently expanded minors. It checks every parity extension used here. Padding or combining signed witnesses before enforcing the two conjugations would be insufficient. This is the utility of keeping an actual representative of an involution orbit in the [incidence and fold comparison](connections.md).
