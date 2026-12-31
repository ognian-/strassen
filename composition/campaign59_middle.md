# LIX · A pentagon at the minimum integer price

[Forecast](fiftynine/middle.md) · [Calculation](fiftynine/middle.py) · [Orbit and minor enumeration](fiftynine/_middle.c) · [Record](../artifacts/campaign59/middle.json) · [Checks](../test_composition59_middle.py)

## One missing coordinate from a fresh start

Use the [eight-label middle incidence kernel](campaign58_horizons.md#a-first-nonintegral-coordinate-receiver). Read any of its 35 complementary coordinate pairs. Charge a pair once and work in its representative containing label zero. An integer receiver must recover all 35 coordinates by integral linear maps. The loss is announced, with the entire list fixed before it occurs.

**Fifteen positions are necessary and sufficient. The best fifteen form a pentagon and a triple.** On five of the labels choose an undirected pentagon. For each of its five edges read the coordinate on its endpoints together with any two of the other three labels. These fifteen readings tolerate deletion of any one with every inverse entry zero or a sign. They are the only lists at this height. Using representatives containing zero throughout, one such pentagon runs $0,1,7,5,2$ and the triple is $3,4,6$.

Here are all types surviving the binary test, with worst costs over the fifteen deletions. Costs use the full signed return matrix $|\det| C C_A^{-1}$ for surviving positions $A$, where $C$ is the [integral noncrossing diagram basis](campaign58_horizons.md). Division by the determinant is unnecessary in an integral case.

| Labelled lists | Maximum index | Height | Sum of absolute coefficients | Worst column sum | Positive mass on each side |
|---:|---:|---:|---:|---:|---:|
|10,080|3|3|420|30|100|
|672|1|1|152|14|84|
|20,160|1|2|192|20|90|
|10,080|1|2|188|20|90|
|2,016|1|2|188|20|90|

For each column restore its complementary coordinates, split into positive and negative parts, and add the unit population at every position to both sides. The kernel sum is zero, so these two positive populations each cost 70 plus the representative column sum. There is one common placement of the 70 coordinates. Only the return matrix changes with the announced address. Even adding a baseline separately at every position keeps the best worst price below the old 100 on the index-two witness. These are unit response experiments. Arbitrary linear combinations can cost more.

**Completeness.** The rank is fourteen, giving the lower bound. Duplicates at size fifteen cannot work. For a square surviving panel, the existence of an integer receiver implies integral inversion of $C_A$ because $C$ contains a unit minor. Thus over the binary field the selected rows must have rank fourteen, with the sole dependence involving every position. Conversely those two conditions imply all surviving panels are nonsingular modulo two. Compute the 21-dimensional binary null space of $C^t$ and traverse the $2^{21}$ combinations in reflected Gray order. Of 195,916 words of weight fifteen, 43,008 have rank fourteen on their support. The orbit traversal applies the seven adjacent label swaps on the supports and uses the independent free coordinates as keys. Permutations act by integral automorphisms of the incidence kernel. Representative changes are complementary and sign-free at this level. Thus the spectrum of fees including all losses is constant on an orbit. Fraction-free elimination on each representative, checked back against all 35 rows, gives the table. There are **32,928 successful labelled lists**. Requiring the old fourteen positions unchanged would still need sixteen readings.

The pentagon prescription gives precisely $56\cdot12=672$ different lists. Count how often two labels occur on the same side of a read cut. Among the five they coincide nine times on an edge, three on a diagonal. Among the triple they coincide five times. Across the two groups they coincide seven times. This recovers the partition and each edge. Checking the named pentagon in the table therefore certifies the whole construction and its uniqueness at height one. No selected reading singles out a preferred side of its cut.

### Which new indices appear under four replacements?

Use the old index-two panel $I$. If four slots are dropped and four replacements made, the new absolute determinant is the corresponding absolute four-row minor of $2 C C_I^{-1}$ divided by **eight**, by expansion on the unchanged positions. Enumerating all choices gives

|Index, zero for singular|0|1|2|3|
|---|---:|---:|---:|---:|
|Count|4,496,644|1,474,666|19,581|94|

In particular replace $0,1,2,3$ with $11,13,14,30$. The index is three. Each nontrivial finite cokernel here is cyclic. Binary success need not survive the first odd test even this close to $I$. This classifies the exact four-replacement neighbourhood, without classifying every fourteen-position panel.

## Taking the test back to signed Catalan bins

Use [the two installed entrants and their binary relations](campaign59_binboth.md#what-must-remain-independent). Retain both entrants, delete four old square readings and add two further physical spares. On the dropped positions, if the first two relation bits all lie on one binary line their rank is at most one. Two further columns cannot raise it to four. With $z$ zero signatures and nonzero counts $a,b,c$ on the old square alone, the number of such drop sets is exactly
\[
  \sum_{v\in\{a,b,c\}}\binom{z+v}{4}-2\binom z4,
\]
where the three terms are counted with multiplicity. For the square population subtract one entrant from each unit class. Both original entrants give independent unit signatures when the square determinant is odd.

| Square | Drop sets ruled out | Four replacements ruled out, including the two entrants | Necessary further spares against any four losses |
|---:|---:|---:|---:|
|132|2,078,371|10,705,689,021|12|
|429|275,396,646|503,975,862,180|15|
|1,430|108,764,447,166|5,691,208,462,408,116|19|

The final column changes the decision. Stock spares **before** learning which four of the original square and two entrants will disappear. In the augmented binary relation signature, all sums of zero, one or two original addresses must be distinct. A collision, after deleting common addresses, is a dependence on at most four, and conversely. This is a Sidon condition with the empty and singleton sums included. Group these sums by their first two bits. With the entrants restored, group zero needs $1+z+\sum_v\binom{n_v}2$ suffixes where $n_v$ are the four group sizes. Each other $w$ needs $n_w+\sum_{v<u,\ v+u=w} n_v n_u$. The largest demands are 2,283, 23,320 and 396,816. Each spare supplies one bit. These bounds leave open the actual optimum with restricted physical spares and odd indices. A count of drop sets alone would miss this extra common commitment.

## When a second effective elliptic motion is unusable

Use the [common integral installation](campaign57_jointlifts.md#what-is-held-in-common), $2p$ signed legs, $M=2^p$, $k$ disjoint quartets as there, and the same odd character $\chi=s^tL$ on each lift. Write $H$ for the binary span of the constant word and all difference columns, $T=H+\operatorname{im} L_0$, $r=\dim T-\dim H$. Call $x$ balanced if it selects equal numbers of positive and negative legs. Let $T_0$ be the even-weight part of $T$.

**For $r=2$, with no further dimension hypothesis, the common price is**
\[
 \begin{cases}
 2^{2k-2} M &\text{if some balanced } x\in H^\perp\text{ is nonzero on }T_0,\\
 2^{2k-1} M &\text{otherwise.}
 \end{cases}
\]
Here nonzero means that the pairing with some element is one. The second case forces the price of staying inside the measured plane even though the ordinary binary quotient has a second direction.

Project any common synthesis column to one degree-one contribution per elliptic leg as in the [divisibility proof](campaign57_jointlifts.md#divisibility). Diagonalize over the complex numbers in the two eigenlines of each leg. Starting at the word $U+iV$, reverse the choices on $x$. Type $(p,p)$ is exactly balance. Compared with $U+iV$ the eigenvalue ratio on winding $w$ is $(-1)^{x\cdot w}$. Difference motions fix every common column and fix the measured plane pointwise. Thus every occurring $x$ annihilates $H$. If each such $x$ kills $T_0$, every even-character element acts on all projected columns by the same sign as on the plane. On a contributing reference orbit of size $4^k$ the signs on analysis and synthesis cancel. Return contributions repeat in groups of $2^{2k-1}$, forcing that divisor in addition to $M$ by the integral slot argument. The plane construction attains it.

If there is a separating $x$, match positive and negative legs bijectively within its support, then outside. Under paired addition $\pi$, the functional $x$ factors through the pairs, as does total parity. Both annihilate $\pi H$, and on $\pi T$ they are independent by testing first an even vector and then an odd one. Hence $\dim\pi T-\dim\pi H=2$. This is precisely the hypothesis needed by the [integral construction](campaign57_jointlifts.md#construction-with-integral-columns). In the real part of the paired divisor product keep one coset of $\pi H$ in each coset of the even subspace of $\pi T$ among even subsets. The common sum is fixed by difference motions, and transport over the kernel of the character covers every term equally. The old lower bound is attained without a full-rank matching on $T$.

For a concrete test let $p=k=2$, signs $+,-,+,-$ and $L_0$ turn legs one and two separately. Change the first generator by unit turns at a chosen pair, with signs chosen to keep $\chi$ fixed. Binary masks $5,10$ give $r=2$ but only the empty and full balanced words survive. They cost 32. Masks $6,9$ also have $r=2$ and $\dim T-1=3>p$, yet cost 16. Masks $3,12$ have $r=1$ and cost 32. The placement of signs decides whether the extra direction can be used. For $r>2$ separate balanced witnesses need not immediately give **one** common pairing. The next test is to separate that restriction from integrality of a more general synthesis.

## A criterion for arbitrary lifts

There is a way past the pairing restriction. It uses precisely the **same unsigned incidence kernel** as the first experiment. It also distinguishes a sum of integral representatives from one pairing of all terms.

Let $E\subset\mathbf F_2^{2p}$ be the even words. Form the lattice $\mathcal L$ of **integer-valued** functions on $E$ whose rational Walsh expansion uses only the characters $(-1)^{x\cdot S}$ for balanced $x\in H^\perp$. Complementary $x$ give the same character. Require equality of functions on the actual words. Define
\[
           (Nf)(S)=\sum_{t\in T_0/H} f(S+t).
\]
Functions in the lattice are $H$-invariant, so the sum has no choice of representatives. Write $d$ for the least positive integer with $d\mathbf1\in N\mathcal L$. Then **for arbitrary common lifts under the LVII contract, the exact price is**
\[
                          M\,2^{2k-r}d .
\]
This is a finite integer lattice criterion. Take the integer kernel of the rows of the forbidden Walsh characters on $E$, then solve for the primitive positive constant in the image of the sum map. The constant function gives $d\mid 2^{r-1}$. In particular the allowance of rational coefficients in the *Walsh expansion* is different from allowing rational physical coordinates.

### Why the incidence kernel supplies the missing representatives

Use the tensor product Künneth summand with one degree-one contribution on each leg. Let $e_S$ choose $b_i$ at the positions of $S$ and $a_i$ elsewhere. The coefficient $U_S$ of the measured real part is a sign on every even $S$ and zero otherwise. On the even part a rational class $\sum_{S\in E}U_S f(S)e_S$ is of type $(p,p)$ exactly when the characters present in $f$ are balanced. Indeed changing the signs of the formal imaginary terms on $x$ multiplies the coefficient of $e_S$ by its Walsh character. The two conjugate eigenwords of this real part have type $(p,p)$ exactly at balance. The difference motions fix this class precisely when every occurring character kills $H$, by the same eigenvalue calculation as for rank two.

Every integral tensor in this summand fixed by simultaneous circle rotation has an integral algebraic representative in the CM product. To see the integrality, start at its least nonzero number $j$ of $b$ letters. The infinitesimal rotation sends $a\mapsto-b,b\mapsto a$. At degree $j-1$ its vanishing says exactly that the $j$-subset vector lies in the kernel of ordinary unsigned deletion $D$. There is no contribution from degree $j-2$. For $j>p$ the kernel is zero. At $j\le p$ it has an integral basis made of products of $j$ disjoint contrasts
\[
                     \prod_{i=1}^{j}(X_{v_i}-X_{u_i}).
\]
Here the vectors are square-free coefficients. For completeness, choose each increasing subset $v_1<\cdots<v_j$ with $v_i\ge2i$ in one-based indexing and pair its elements successively with distinct smaller unused labels outside the subset. Each product is killed by deletion and has distinct largest term $X_{v_1}\cdots X_{v_j}$ of coefficient one. Their number is $\binom{2p}j-\binom{2p}{j-1}$ by reflecting the first prefix with more selected than unselected letters. This equals the rational nullity. Indeed for inclusion $D^t$, the commutator $DD^t-D^tD$ on level $i$ is $(2p-2i)I$ by counting, proving injection of inclusion below the middle and the complementary deletion statement above it. The triangular leading minor makes the basis integral.

Realize each contrast as $a_{u_i} b_{v_i}-b_{u_i}a_{v_i}$ and match the remaining legs arbitrarily using $a_s a_t+b_s b_t$. These are precisely the two [integral cross divisors](campaign57_jointlifts.md#construction-with-integral-columns), up to signs, and each product is rotation-invariant. Its least-degree part in the $b$ letters is the required vector. Subtract and continue in increasing degree. Thus a saturated integer kernel at **every** level supplies actual integral synthesis, even if a single pairing fails.

### Why the constant has this price

A contributing orbit has $4^k$ positions, and its initial analysis row on the plane is $M(a,b)$ with integral $a,b$. Project its initial synthesis column to the one-per-leg summand and retain its even part. Taking the even part preserves type, since it is the average with simultaneous conjugation, and preserves integrality because it simply selects coordinates. Difference motions have even total parity and preserve that projection.

Evaluate the return on $U$. On the four cosets of $\ker\chi$ the analysis weight is respectively $Ma,\pm Mb,-Ma,\mp Mb$. Two turns separated by two can be matched by twice any generator. Its action on this entire summand is minus the identity, since that generator's total parity is odd. Group the first and third cosets and the second and fourth. After absorbing one fixed odd transport into the column in the second pair, the result on even coordinates is $2M$ times the sum over $\ker\chi$ of one integral signed combination of transported columns. Its even part is still fixed by differences because the motions commute.

Divide the even coordinates by the known signs $U_S$. A zero-character motion then acts by translation on $E$, since it fixes $U$ and permutes the signed basis by its parity word. The map $\ker\chi\to T_0/H$ is onto. Any parity representative of even turn can be corrected by twice a generator. Thus each translation occurs $4^{k-1}/2^{r-1}$ times. Summing over the contributing orbits gives exactly the asserted necessity. Conversely take $f$ attaining $d$, install the integral representative above on a free orbit with the $M U^*$ row, and transport as in LVII. It is common on all lifts. Its return on $U$ is the desired multiplier with no odd part. Equivariance gives the same return on $V$. This also proves sufficiency.

## An eight-leg failure of the best single pairing

Take $p=4,\ k=r=3$. Assign four-bit tags to the eight legs as follows, reordering whole legs to put positive signs first.

| Signs | Tags |
|---|---|
|Positive|0000, 1110, 1101, 1111|
|Negative|0100, 1000, 1100, 1100|

Write $A,B,C,D$ for the four tag columns. Take $H^\perp=\langle\mathbf1,A,B,C,D\rangle$. These independent columns are all even, so $H$ contains $\mathbf1$. Let $T_0$ be the even words killed by $C,D$. On $T_0/H$ the two coordinates are $A,B$. This data comes from actual lifts. Take any odd word $z$ and representatives $g,h$ of the two coordinate units of $T_0/H$. Use base columns $z,z+g,z+h$ modulo two. For a generating set of $H$, include the alternatives obtained by adding each generator to the first column and keeping the others fixed. Lift each such change modulo four with total signed turn zero by adding twice a leg if necessary. The three base turns are all odd and the resulting difference span is $H$.

Only $A$ up to complement is balanced among $A+\langle C,D,\mathbf1\rangle$. Any nonzero combination of $C,D$ flips two selected positive legs and no negative ones. The same holds for $B$. But $A+B$ selects two negative and no positive legs. Hence no pairing can make both required characters constant on its pairs. Indeed the pair-sum map could preserve both effective directions only if each dual character on $T_0/H$ extended to a linear combination of the pair indicators annihilating $H$. Such a word is balanced, and the two extensions would have a balanced sum. A pairing compatible with $A$ alone retains one of the directions. Thus the best single pairing has effective rank two including total parity. Its price is **256** by the LVII paired construction and the sign lower bound on the kernel of paired motion. In that construction any parity killing the paired quotient is a difference plus turns constant on pairs. Such turns act by the plane sign on every product of those two cross divisors.

Yet all three words $A+B+C,A+B+D,A+B+C+D$ are balanced. Write $a,b,c,d'$ for evaluation of the four tag columns as signs on a word. The integer-valued table
\[
       f=\frac{1+a+b-ab(c+d'+cd')}{4}
        =\frac{(1+a)(1+b)}4-ab\,\mathbf1_{c=d'=1}
\]
has precisely allowed Walsh support. All its nonconstant characters have nontrivial restrictions to $T_0/H$, so $Nf=\mathbf1$. This gives the full lower price **128**, with genuine integral representatives. The [check](../test_composition59_middle.py) verifies all 24 matchings, the 128 even entries and four translations, and all odd derivative equations. This is a return from measurement to construction. The parity and sign restrictions that revealed a hidden integer index in the middle kernel also control when a denominator in a harmonic description can disappear on every actual coordinate.

## At effective rank three, affine spans are exact

There is a structural answer at $r=3$ for all sizes. Split $E/H=G\oplus Q$ with $G=T_0/H$ of dimension two. For each of the three nonzero characters $\rho$ of $G$, let $B_\rho\subset Q^*$ consist of the extensions on the other factor which together with $\rho$ give an allowed balanced character. The integer $d$ in the general criterion is

* **one** if one element of each binary affine hull $\operatorname{aff} B_\rho$ can be chosen with their sum zero,
* **two** otherwise when at least one $B_\rho$ is nonempty,
* **four** if all are empty.

To prove necessity at one, suppose $Nf=1$. The three signed sums $W_\rho(z)=\sum_{g\in G}(-1)^{\rho(g)} f(g,z)$ are odd at every $z\in Q$, and their spectra are supported on the corresponding $B_\rho$. In particular these sets are nonempty. The product of the three residues modulo four is one. Indeed each sum equals $1-2\sum_{\rho(g)=1} f(g,z)$ and each nonzero $g$ occurs twice. If zero is absent from the sum of the three affine hulls, a linear functional separates that affine space from zero. Thus some $u\in Q$ evaluates to a constant on each $B_\rho$, with the three constants summing to one. Translation by $u$ reverses the product, impossible.

Conversely choose the prescribed three elements $h_\rho$ of sum zero. Write $h_\rho$ as a sum of an odd number $n$ of elements of $B_\rho$. Sum their characters on $Q$ with first coefficient $2-n$ and all others one. This integer-valued $W_\rho$ has allowed support and is congruent to $(-1)^{h_\rho(z)}$ modulo four. Indeed the coefficients sum to one and are all odd. Now
\[
           f(g,z)=\tfrac14\left(1+\sum_{\rho\ne0}(-1)^{\rho(g)}W_\rho(z)\right)
\]
is integral because the three signs multiply to one. It has $Nf=1$. For any available nontrivial character, its sum with one divided by two gives $Nf=2$. No nonconstant $G$ frequency at all forces the orbit sum divisible by four. This proves the classification, independently of the splitting.

In the eight-leg example the third set consists of the three nonzero words on $C,D$. Its affine hull contains zero although the set does not. This is the exact step missed by single-pairing constructions. Conversely, testing individual extensions alone is too weak. Give three positive legs tags 000,000,111 and three negative legs 001,011,101. Set $H^\perp=\langle\mathbf1,A,B,C\rangle$ and $T_0=E\cap\ker C$ as above. All required columns are even, and the same three-generator construction supplies the lifts. Among the two choices differing by $C$, the balanced ones are exactly $A$, $B$, $A+B+C$. Each extension exists but these three singletons cannot sum to zero. The price is $2\cdot8\cdot 2^3=128$ instead of the relaxed 64.

## When a higher congruence matters

For all $m,j\ge2$ there is an example of rank $r=m+1$ where a choice through the affine hulls always exists and yet
\[
                         d=\begin{cases}1&j\ge m,\\2&j<m.\end{cases}
\]
Thus **rank four already sees modulus eight**. Take $E/H=G\oplus Q$ with dimensions $m,j$, prescribe $B_\rho=\{0\}$ at all nonzero $\rho$ except one $\rho_*$, and prescribe $B_{\rho_*}=Q^*\setminus\{0\}$. The latter set has full affine span. The corresponding signed sum $W_{\rho_*}(z)$ must have mean zero. Every other signed sum is constant when $Nf$ is constant. By Fourier inversion at $g=0$, all the values of $W_{\rho_*}$ are therefore congruent modulo $2^m$. At price one they would be odd, so their sum over $2^j$ addresses cannot vanish when $j<m$. A hyperplane of $G^*$ avoiding $\rho_*$ gives price two by taking the indicator of its two-element annihilator in $G$. For $j\ge m$, choose a codimension-$m$ subspace $D\subseteq Q$. The integer table
\[
                \mathbf1_{g=0}-(-1)^{\rho_*(g)}\mathbf1_{z\in D}
\]
has orbit sum one and cancels exactly the forbidden constant coefficient of the exceptional frequency.

These prescriptions are realizable on the signed legs. Use every tag $t\in\mathbf F_2^{m+j}$. Let $n(t)$ be the sum of the binary sign characters indexed by **all forbidden** pairs $(\rho,\xi)$ with $\rho\ne0$ and $\xi\notin B_\rho$. Use $|n(t)|$ copies of the tag, each with sign that of $n(t)$. The number of summands is $(2^m-2)(2^j-1)+1$, odd, so every tag is present with odd multiplicity. There are equally many positive and negative legs by orthogonality. Take $H^\perp$ spanned by the constant word and all tag columns. They are even and independent. Exactly the desired characters are balanced, again by orthogonality. Each nonconstant evaluation has equally many selected positive and negative legs precisely when its signed Walsh sum vanishes. Take $T_0$ to be the even words killed by the last $j$ columns, and install the odd base word and its sums with $m$ coordinate representatives as above. There are enough legs since $p\ge2^{m+j-1}$. The smallest rank-four test in this family has $m=3,j=2$, giving the doubled price even though all affine hulls contain zero. The next question is how few physical legs can realize this difference, and whether a second modular test on the extension sets gives a complete rank-four classification.

### Fourteen physical legs are sharp for that rank-four pattern

Specialize to $m=3,j=2$. Here is a smaller realization of exactly the prescribed extension sets. Write each five-bit tag as $(b,t,z)$, $b$ one bit and $t,z$ two bits each. Use the first bit for the exceptional frequency $\rho_*$. Let $B$ be the invertible linear map cycling the three nonzero two-bit words.

* For each $t$ take a negative leg $(1,t,t)$.
* Use a positive leg $(0,0,0)$. For every nonzero $t$ take two positive legs $(0,t,Bt)$ and one negative leg $(0,t,Bt+t)$.

This gives $p=7$. The five columns are even. Differences between tags with the same $b,t$ span the two last positions, and all $b,t$ occur, so the five columns and the constant are independent. At frequency zero on $z$, the signed totals for each $b,t$ are exactly $(-1)^b$. For nonzero frequency $\xi$ on $z$, multiply the signed totals weighted by $(-1)^{\xi\cdot z}$ also by $(-1)^b$. On $b=1$ the response is the character $\xi$ on $t$. On $b=0$ it is
\[
                 (-1)^{\xi\cdot Bt}(2-(-1)^{\xi\cdot t}).
\]
Its two frequencies are $B^t\xi$ and $B^t\xi+\xi$, the two nonzero frequencies different from $\xi$. Thus both halves have mean zero, and their transforms have disjoint support covering all three remaining $t$ frequencies. Taking their sum or difference gives precisely the required six nonzero coefficients. The exact price here is $2\cdot 128\cdot 2^4=4096$.

For necessity suppose $p<7$ realizes this same pattern. The signed totals on $g=(b,t)$ have only one Walsh frequency and hence equal $c(-1)^b$ for a nonzero integer $c$. Since $2p\ge8|c|$, we have $|c|=1$. At most two extra cancelling pairs of legs occur within the eight $g$ addresses. Choose $\xi\ne0$ on $z$ killing the difference of the two tags in one extra pair, if present. At most one extra pair now affects the signed totals weighted by $(-1)^{\xi\cdot z+b}$. These eight totals are odd, with squared norm 8 or 16. Their sum is zero by the exceptional restriction. Every Walsh coefficient is divisible by four by subtracting twice the sum over a four-element half. After division by four their squared norm is 4 or 8 by Parseval. At least six must be nonzero, but there are at most seven because the mean vanishes. Neither 4 nor 8 is a sum of six or seven positive integer squares. This proves sharpness within the specified pattern. Other patterns of affine compatibility at rank four are still open.

For a general next test write $W_\rho(z)$ for each signed sum, including $W_0=d$. These integer-valued functions need their permitted spectra. The additional exact congruence for every set $A$ of the $m$ frequency bits is
\[
           \sum_{B\subseteq A}(-1)^{\#A-\#B}W_B(z)\equiv0\pmod {2^{\#A}}.
\]
Indeed this sum is $(-2)^{\#A}$ times the sum of $f(g,z)$ over all $g$ containing $A$, and ordinary inclusion-exclusion inverts those sums integrally. This gives a direct route from the Boolean incidence calculation to the higher CM divisibility tests.
