# Can orientation survive the loss of a multiplication frame?

[Earlier reflected pair](campaign62_atc_context.md) · [Prediction](campaign63_forecasts.md) · [Basis verification](sixtythree/frame.py) · [Matrices](../artifacts/campaign63/frame.json) · [Angular laws](campaign63_sharedangle.md)

## Two separate multiplication frames

Take the historical Cayley–Dickson table used by the [three integral orders](sixty/lieorders.py). On the four planes $(1,e_1),(e_2,e_3),(e_4,e_5),(e_6,e_7)$ put rotations by $120^\circ$ times the weights $(0,1,1,-1)$. The last minus is required by this convention, since $e_1e_6=-e_7$. This is an automorphism. The checker verifies the product on all 64 ordered basis pairs by equating rational and $\sqrt3$ parts after multiplying by four.

Use [Paper X's local model](campaign62_atc_context.md#1-orientation-can-cost-one-anonymous-reading), with weights $(a,b,a+b,a-b)$ modulo three, and a second model negating the first weight. At each of $X=(1,0),Y=(0,1),Z=(2,2)$ precisely one plane is fixed. Move the historical fixed plane there, permute the others and reflect to match the required signs. A reflection in the fixed plane repairs the transport determinant. The saved six signed permutation matrices $F$ give actual products $F(F^t u\cdot F^t v)$. The common unit would have to belong to two distinct fixed planes, so two different inputs already preclude a single unital law.

This corrects a prediction. A transported multiplication preserving **one** observation can always be chosen with positive orientation on either model. Its orientation alone cannot predict a sign on an unrelated neighbor. The observable that works uses one simultaneous ambient orientation. With $B(M)=M-M^\top$, the coefficient
$$
 [x^3 y]\operatorname{Pf}(xB(U)+yB(V))
$$
uses the unique fixed plane of $U$ for the $V$ contribution. It is $+9$ on $XY,YZ,ZX$, $-9$ on the reversals and zero on repeated letters, up to simultaneous reflection. In contrast $[x^2 y^2]$ vanishes for this family. The sign follows by multiplying the four skew blocks. One factor comes from the fixed plane and the other three from the moving planes. With independent changes of ambient coordinates, even infinitely many individual conjugacy classes would fail.

## Recover the missing position too

The [earlier prices](campaign62_atc_context.md) for identifying orientation with one matrix deletion are three if named and four if hidden. Requiring the actual lost position raises four to **five**, using only the single coefficient above on ordered pairs of survivors.

Indeed reversing all signs is precisely an odd permutation of the three colors. Equality of observed patterns up to that reversal is therefore equality of the partition of positions into identical colors. Consecutive duplicates in a probe word make their loss indistinguishable. At length four a repeated color is unavoidable. With all three colors in use, deleting either occurrence of the repeated color yields three different colors, hence identical partitions. On two colors without consecutive duplicates the word alternates and loss of either endpoint likewise gives identical partitions. Shorter words already fail orientation or its joint recovery. Conversely `XYXZY` gives the five equality patterns
$$
 1231,\quad1123,\quad1232,\quad1212,\quad1213 .
$$
Each contains distinct letters, so after identifying the position one nonzero entry determines the orientation. The [enumeration](sixtythree/frame.py) tests all words up to length five. If only a scalar is erased *after* joint measurement, two separately stored copies of a single nonzero oriented reading protect the orientation. They do not identify which copy was erased. In each comparison matrix preparation, scalar storage and naming a lost address are separate resources.

## A gain after the first command

On the [tied Jones contact](campaign62_irreducibility.md) fix the sum of the commanded weights. It determines both $P,Q$ to the working precision and $v_2(P)=v_2(Q)=10$. Let $A,B$ denote left multiplication by $e_4,e_6$. The assignment chooses $(a,b)=(P,Q)$ or $(Q,P)$, on axes $A,B$. A hidden odd gain $g$ acts on the increment of the chronologically first command. Read the actual ordered composite modulo $2^e$.
$$
 I+\alpha A+\beta B+\sigma\alpha\beta AB,\quad
 (\alpha,\beta,\sigma)=
 \begin{cases}(ga,b,-1)&A\text{ first},\\(a,gb,+1)&B\text{ first}.\end{cases}
$$
This defines the gain experiment. A common scalar multiplying the output would be revealed by its identity coefficient on the unit in the coordinate basis.

The three coefficients after subtracting the identity are recoverable on all three lattices. The images of the unit are $e_4,e_6,\pm e_2$. Any nonempty subset sum has norm square one, two or three, ruling out membership in twice any of these integral norm orders. Divide any putative relation by the lowest two-adic order and reduce modulo two. The checker also verifies independence directly on Graves, double and octaves.

* At precision $e\ge22$ the sign of the product is determined by the two observed linear coefficients and the mixed coefficient, since $2\alpha\beta$ has valuation 21. The ungained axis now identifies the assignment exactly when $P\ne Q\bmod 2^e$. Below precision 22 the order can be hidden even with gain one.
* With the order fixed the same assignment criterion holds at every precision. With opposite orders, changing the assignment gives a collision exactly when $ga=b$ and $g'a=b$ modulo $2^e$, and $e\le21$, starting with $A$ first and commanded $a$ there. Taking $g=g'=b/a$ as a two-adic unit works even if the gain is subsequently revealed. Thus a late gain label alone cannot repair the ambiguity. When $P,Q$ differ, the two coincident linear coefficients identify this type of ambiguity. One early bit naming which axis was acted on first resolves it. With arbitrary unknown odd gains, the first uniform assignment date becomes $\max(22,1+v_2(P-Q))$.
* Restrict the gain to a hidden sign. Then the opposite-order obstruction with different commanded weights requires $P+Q=0\bmod 2^e$. The two isometries of LXII now let us put either the difference or the sum at an arbitrarily high valuation, though only one at a time. For $e>11$ an assignment is guaranteed identifiable exactly when $P-Q$ is visible and either $e\ge22$ or $P+Q$ is visible. This retains both possible orders of the two decisions. With unrestricted gains the earlier assignment advantage disappears.

For the physical reverse test run the [two-channel pentagon](sixtyone/lifts.py) keeping both distinct inputs. The balanced prefix and the final selections still incur all the charges in the archived tape. To learn which of the two identical gained coefficients was commanded first requires the temporal label, even when both branches remain producible. A measurement of the actual first increment on its labelled axis supplies that bit if the increment survives the working precision. Issuing extra Jones spares is separately tested on the [physical inventories](campaign63_survive.md). Recovering their values cannot distinguish histories already identical on the entire composite.
