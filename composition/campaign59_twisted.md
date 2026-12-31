# LIX · A binary carry on eight chambers

[Forecasts](fiftynine/twisted.md) · [Local assessment §3](context/liu-local.md#3-a-return-can-erase-the-rational-trace-and-retain-integral-information) · [Calculation](fiftynine/twisted.py) · [Results](../artifacts/campaign59/twisted.json) · [Independent checks](../test_composition59_twisted.py)

**The split and historical actions have identical integral return quotients. Only the historical one needs a bit about the starting chamber to report every intermediate sign.** In four of the twelve cheapest choices of lifts that bit is precisely the low bit of a sum modulo four. In the other eight the two orders of the generators give opposite signs. The same calculation gives a physical coefficient that recovers the missing direction in characteristic two even though the two historical trace characters agree there.

## Which action was used?

[Theory 230](file:///home/ogi-agent/poly_complex/poly_complex/theory230-inertial-weil.json) gives the order-32 normalizer matrices, products and eight permutations in the selected apartment of the symplectic building, with repeated permutations on different elements. The [Theory 231](file:///home/ogi-agent/poly_complex/poly_complex/theory231-hecke-receiver.json) map to sixteen labels divides out the two elements acting trivially on the integral cycle module. The [Theory 232 record](file:///home/ogi-agent/poly_complex/poly_complex/theory232-parahoric-shadow.json) uses those sixteen on eight chambers. It reports the stabilizers, two simple trace rows, and effective eight-element action. The [LVII reconstruction](lvii_pilot/gln/sp4.md#the-exact-chambers-and-the-correction-to-the-historical-comparison) corrects a split-extension description in Theory 233 and identifies the basis of cycles used below.

The calculation retains the first $4\times4$ matrix over $\mathbf F_3$ for each of the sixteen labels and the exact 32-to-16 map. The other representative is its negative. Multiply these matrices on column vectors. The eight chamber indices in source order are the lexicographically ordered pairs $(i,j)$ of coordinate lines, $0\le i,j<4$, $i\ne j$ and $i+j\ne3$. The flag is the point $i$ inside the span of $i,j$. Applying the monomial permutations gives the complete labelled action. An independent source check compares every original product, permutation and quotient label, the recorded inertia readings and the double cosets. It also checks the three SHA-256 file digests recorded in the archive. From the repository root with the historical checkout, use

~~~sh
python -B -m composition.fiftynine.twisted /home/ogi-agent/poly_complex/poly_complex
~~~

The standard replay uses the retained matrices and needs no external checkout. Denote the order-16 group by $G$. Its identity has label 0. Every chamber has stabilizer $\{1_G,h\}$ with $h$ labelled 1, central in $G$. The effective action of $G/\langle h\rangle$ is regular. Here $S,T$ have historical labels 11 and 6. They project to the two neighbouring reflections. Direct products give
\[
 S^2=1_G,\qquad T^2=h,\qquad (ST)^2=(TS)^2=\text{label }3,\qquad (ST)^4=1_G.
\]
Together with $h$ central of order two these relations present $G$. Indeed after dividing by $h$ the presentation has at most eight elements, and the matrices give all sixteen before division. In particular every lift of the second reflection squares to $h$.

## All ordered products before the fold

An arrow $(g,i)$ goes from $i$ to $g i$. Multiply composable arrows in matrix order and declare every other product zero. Choose lifts $s_i$ from chamber zero to $i$, fixing $s_0=1_G$. Put
\[
 s_{g i}^{-1}g s_i=h^{c(g,i)},\qquad
 \sigma(g,i)=(-1)^{c(g,i)}(g,i).
\]
The rule $c(gk,i)=c(g,ki)+c(k,i)\bmod 2$ makes this an algebra automorphism. This sign change is the **imposed** return of the assessment. On the chosen lifts it is trivial. On $h$ it exchanges the two rational character labels. Use either $\tau=1$ or $\tau=\sigma$ at the seam. The observation asked for is the additive quotient by all $ab-b\tau(a)$.

Among $128^2$ ordered pairs, both products are zero on 12,544, precisely one is defined on 3,584 and both are defined on 256. The checker works directly with the resulting signed identifications of arrows. In each connected component, propagate signs from a root. A connection to zero kills the component. A contradictory sign leaves a single element killed by two, since its sign becomes consistent modulo two. Otherwise the root is free.

| Carrier and rule | Arrows | Unit pivots | Pivots 2 | Free |
|---|---:|---:|---:|---:|
| Historical, ordinary |128|126|0|2|
| Historical, signed |128|126|2|0|
| Independent central bit, ordinary |128|126|0|2|
| Independent central bit, signed |128|126|2|0|
| Bare chambers, ordinary |64|63|0|1|

Here is a second proof using individual generators. Taking $a$ the target identity kills each of the 112 nonloops separately. For any two objects, take an arrow of grade zero between them and an opposite arrow of grade $b$. The relation identifies the grade-$b$ loops there. Both grades together cost another fourteen pivots. A grade-one first loop followed by either grade doubles one surviving generator under the sign rule. Conversely projecting nonloops to zero and loops to their grade basis vectors kills all relations over the integers for the ordinary rule and modulo two for the sign rule. Thus the results are exact over both $\mathbb Z$ and $\mathbb Z[1/3]$. Even powers of the return restore two free coordinates and odd powers leave two independent parity bits.

Forgetting the lift takes both loops to the same identity. The ordinary quotient becomes a single coefficient. The signed return fails to descend to the folded algebra whenever $2\ne0$, already on $h$. In characteristic two it does descend and both rules agree, leaving the sum of the two loop coefficients. The kernel is the line $1+h$, square-zero in the characteristic-two isotropy algebra. A **single extra parity** recovers it. Multiply by the sum of the eight $h$ loops and read the sum of identity coefficients. This gives the previous $h$ coefficient. The two inputs $1,h$ have the same fold but yield zero and one on this extra test. Evaluating the two simple characters modulo two cannot perform this repair.

## The physical coefficient and the price of trace precision

Write $x,y$ for the sums of loop coefficients at the identity and $h$ respectively. These are measurements of the pooled loops. The bare fold gives $x+y$. At precision modulo $2^k$ the remaining ordinary coefficient takes all $2^k$ values, so $k$ more bits are necessary and sufficient. The choice of loop at a given chamber is itself binary and can be installed once. The previous signed quotient needs just one further bit at every $k\ge1$. Exact ordinary recovery over arbitrary integers has no fixed bit bound.

On the [81 apartment cycles](lvii_pilot/gln/sp4.md#the-integral-cycle-basis) the action of $h$ is conjugation by $\operatorname{diag}(-1,1,1,-1)$. It permutes the basis indexed by $(a,b,c,d)\in\mathbf F_3^4$ by
\[
                  (a,b,c,d)\mapsto(-a,-b,c,d).
\]
This follows by conjugating each of the four columns of the unipotent matrix. There are nine fixed cycles and 36 transpositions, hence $h-I$ has 36 unit pivots even in characteristic two. Use the apartment indexed by $(1,0,0,0)$ and read the coefficient at the opposite chamber of $(2,0,0,0)$. On $xI+yh$ it gives **exactly $y$** because each opposite chamber occurs in one basis cycle with coefficient one. Starting instead at a fixed apartment and observing its own opposite chamber repeats $x+y$.

With every reading supplied modulo $2^k$, measure how many classes look like zero. This also counts the class size at every reachable answer.

| Two readings | Matrix rows | Size of kernel | Extra binary precision per reading sufficient and sharp for a common precision |
|---|---|---:|---:|
| Two ordinary characters | $(1,1),(1,-1)$ | $2$ | 1 |
| Fold and cycle trace | $(1,1),(81,9)$ | $2^{\min(k,3)}$ | 3 |
| Cycle trace and translated cycle trace | $(81,9),(9,81)$ | $2^{\min(k,4)}$ | 4 |
| Fold and the moving coefficient | $(1,1),(0,1)$ | 1 | 0 |

An odd entry is a unit. Elimination leaves the binary valuation of the determinant, respectively $1,3,4,0$. This proves both the kernel count and the sharp extra precision to recover inputs modulo $2^k$ from lifts of the two readings on arbitrary integral coefficients. The panel enumerates every coefficient pair through seven binary levels. In particular a larger trace on an 81-dimensional space can cost more precision than the original two characters. One matrix coefficient selected by the action removes the loss completely.

## The smallest message about the hidden chamber

A lift is now public and the initial chamber is private. Send one message **before** the next group element is chosen. Every chosen element will be public. The observer must report the sign of each successive arrow, without learning its chamber directly. A return to the initial chamber would only need the resulting element $1_G$ or $h$. Quoting the signs before return is harder.

The minimum alphabet at fixed lifts equals the number of distinct rows $c(-,i)$. A differing column can be asked first. Conversely if two rows agree, then after motion $k$ they still agree, because
\[
 c(g,ki)=c(gk,i)-c(k,i).
\]
Thus one row name serves arbitrarily many future motions. Over all $2^7$ lift choices the prices are

| Group | One | Two | Four | Eight |
|---|---:|---:|---:|---:|
| Historical |0|12|20|96|
| Independent bit over the same chamber action |4|8|36|80|

Taking the least element label over each chamber costs four messages historically. One optimal lift list is $(0,6,11,4,13,14,9,3)$, with row labels $(0,1,0,1,1,0,1,0)$. A single real sign depending only on the group element cannot work. It would be a character carrying $h$ to minus one, impossible since $T^2=h$. In the split comparison the new element $T$ squares to the identity, and the independent bit gives a character which works. The groupoid table after choosing arrows between all objects did not record this distinction.

**A general price law.** Let $G$ act transitively with common central stabilizer $H=C_2$. Let $A$ be the set of chosen lifts, one from each $H$-coset. Write $K=\{x:A x=A\}$. Row $i$ has grade zero precisely on $A s_i^{-1}$. Thus rows $i,j$ agree iff $s_i^{-1}s_j\in K$. All classes have size $|K|$, and $K\cap H=1$. Conversely, given any subgroup $K$ disjoint from $H$ except at the identity, partition $G$ into left cosets of $HK$. Each consists of two sets $xK,xhK$. Select one in each, including $K$ at the identity. Their union is a transversal with right stabilizer containing $K$. Optimizing over sections therefore costs exactly
\[
 \frac{[G:H]}{\max\{|K|:K\le G,\ K\cap H=1\}}.
\]
Here the order-four subgroup generated by $ST$ avoids $h$. A disjoint order-eight subgroup would split the extension. This recovers the binary price without counting all sections.

## Four carry rules and eight order-sensitive rules

Over a field of odd characteristic or characteristic zero a scalar character $\chi$ with $\chi(h)=-1$ must have $\chi(T)^2=-1$ and $\chi(S)=\pm1$. The presentation proves these are the only constraints. Hence four choices over the complex numbers or $\mathbf F_5$, none over the reals or $\mathbf F_7$. On the split control there are four already over the reals. Such a character reproduces the **marked** arrow sign only with both endpoint factors,
\[
              (-1)^{c(g,i)}=\chi(s_{g i})^{-1}\chi(g)\chi(s_i).
\]
Select lifts so each $\chi(s_i)$ equals $1$ or $\mathrm i$. Write $\chi(s_i)=\mathrm i^{u_i}$ for $u_i\in\{0,1\}$, $\chi(g)=\mathrm i^{a_g}$ with $0\le a_g<4$. The decoder is ordinary digit addition,
\[
 u_{g i}=(u_i+a_g)\bmod 2,\qquad
 c(g,i)=\left\lfloor(u_i+a_g)/2\right\rfloor\bmod2 .
\]
This gives a concrete harmonic observation whose cheapest real online state is the low digit of a phase.

For **every** two-state solution order the states from the initial chamber zero. Each element acts by a signed permutation on their two basis vectors. Since $h$ acts as $-I$, the only possibilities for $T$ are $\pm J$, the two quarter-turns. For $S$ the six possibilities are $\pm I$, $\pm\operatorname{diag}(1,-1)$ and the two signed swaps with equal signs. Conversely all twelve assignments satisfy the presentation. Choose the unique lift of each chamber taking the first basis vector to a positive basis vector. This is possible since changing a lift by $h$ negates the result. The two states occur and are distinguished by $T$. Recovering the state action from these lifts recovers the chosen pair of matrices, so there are exactly twelve sections. Four commute and realize precisely the carry choices. The other eight anticommute. Swapping the order of the two steps then reverses the signed answer while leaving the final **two-state label** unchanged. The physical chambers of those two endpoints can differ.

For a direct return test, apply $T$ twice. On every two-state solution changing the initial bit reverses **both** signs. Their product remains negative. The two steps close at the same chamber as the empty path, but return the loop $h$, so their opposite-chamber coefficient is one against zero for the empty path. In the split group the same word returns the identity. After reducing modulo two, even the negative sign agrees with the positive one. The moving coefficient still distinguishes the historical return.

In a subdivided arrow changing both intermediate identifications by $h$ cancels. Changing just one identification at chamber zero reverses 256 of 2,048 composable products, exactly those through zero. This finite check implements the matched-lift precaution of [Liu §8.3.27, p.171](https://srliu.com/math_papers/categorical_local_langlands.pdf#page=171). Theorem 8.3.28 also requires central sheaves, tensor and half-braiding compatibility with specified lifts. The calculation here supplies none of those categorical assertions.

## Four observations calibrate a moving reader

Now keep the actual optimal section hidden and observe one sign per **physical step** with no resets. Set $u$ equal to the initial binary state, and measure from it by a relative state $v$ initially zero. In these relative coordinates $T$ emits $t(-1)^v$ and switches the state. The action $S$ emits $s(-1)^{bv}$ and changes $v$ to $v+a\bmod2$. Here $s,t$ are signs and $(a,b)$ is one of $(0,0),(1,0),(0,1)$, corresponding respectively to scalar, swapping and nonscalar diagonal $S$. The observed letters in time order $T,S,T,S$ give
\[
           t,\qquad s(-1)^b,\qquad -t(-1)^a,\qquad s .
\]
They recover all four parameters. The state returns to its initial value. The physical chamber in general has moved, here by label 3. Reversing the word gives $s,t(-1)^a,s(-1)^b,-t$, equally sufficient. The product of the four signs is minus one exactly in the commuting case. Thus the longest-word sign recovers a single classification even though both reduced expressions agree.

**Four readings are minimal even with feedback** for reporting every future sign without additional observations. There are twelve distinct starting behaviours. Two cannot merge along the same word. Applying its inverse recovers the original behaviour by the sign composition rule. Equivalently, relative to the final state the parameters $a,b$ are unchanged and $t,s$ are multiplied by $(-1)^v,(-1)^{bv}$, with $v$ determined by the word and $a$. Thus every leaf must identify the starting behaviour. Three answers give at most eight leaves.

With initial state known this identifies the section as well. If it is hidden, interchanging the states reverses $t$ and multiplies $s$ by $(-1)^b$ in the absolute table, leaving all relative observations unchanged. This gives exactly two possible absolute tables even after arbitrary continuations. One initial bit resolves them. The [independent motion check](../test_composition59_twisted.py) reads the actual group products at all eight starts under all twelve sections in both orders, then compares predictions on all sixteen possible next actions.

## What are the new deep connections between the recurring lines that the past campaigns revealed?

* A section with four-valued phases supplies literal binary addition and its carry. A different section with **the same memory cost** instead supplies a quarter-turn and an anticommuting reflection. In the [square experiment](campaign59_gocstep.md#multiplication-and-the-held-half-turn) the relation with linear reflection obstructed a scalar repair. Here, if the client demands $S T S=T^{-1}$ on the signed state, the eight noncommuting choices meet it and the four scalar constructions fail. Conversely the sign at the longest word predicts which family could pass that reflection test. The requested matrix relation is an additional client. It need not already hold in the order-16 group.
* The [two moving factors](campaign59_galleries.md#interchanging-two-measurements) and these opposite-chamber coefficients give a way to challenge a proposed fold before pricing its outputs. Ask whether two joined names can be changed independently. One mismatch reverses the sign here even though changing both cancels. In reverse test the two-factor comparison by asking to reconstruct the relative translation only after composing with a marked second factor. A fixed factor and a jointly translated pair should have different recovery costs. Keep the order-two coefficient and the original signed action as separate controls.

## Scope

These are degree-zero additive quotients, finite group actions, and a specified linear probe on the cycle module. The split group is an artificial control. The historical central bit is apartment isotropy. No identification with wild inertia, geometric Frobenius or the categorical trace is asserted. The hidden object prices charge one message about a starting chamber and presuppose a known lift policy. The calibration separately charges one binary reading per step with the policy unknown. No optimum is claimed under noisy calibration or arbitrary unsigned changes of the physical action.
