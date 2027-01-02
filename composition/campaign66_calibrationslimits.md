# LXVI · An obstruction for every vanishing fifth slice

[Forecast](campaign66_calibrations.md) · [Graph and projection](campaign54_lifts.md#proof-using-every-branch) · [Three readings](campaign61_calibrationschart.md#a-bounded-second-input) · [Earlier finite certificates](campaign65_calibrationslimits.md#a-finite-certificate-and-a-recovered-polynomial)

**On the independent polynomial graph at budgets $(5,4,10)$, $J'_5$ cannot vanish.** Here $J$ is the formal fifth readout and the prime means restricting its homogeneous degree-five part to $a=y=0$ in the seven-input model. This covers the square as well as nonsquare second slice, zero or nonzero first slope, and every higher vanishing order on the initial branch. It leaves the budget with $J'_5\ne0$ open.

The key move is to measure a coefficient in the variable $1/a_0$. Two different global input polynomials isolate that same coefficient. Their extra factors are relatively prime. A second move is to choose a single polynomial adapted to **all** the unresolved conjugate branches before taking the limit.

## The exact hypotheses

Use an algebraically closed constant field $k$ of characteristic zero, for instance the algebraic closure of the finitely generated coefficient field. The independent physical inputs on the slice are $a_0,e_0,r_0,n_0,d_0,u_0,Y$. The two names $F,G$ are polynomial functions of those inputs. The formal readings in the inputs and names must return
$$
 e_0^3(e_0+2)(a_0+1)^2+1,\quad
 16r_0^2 Y^4(a_0^2-1)+1-u_0^2,\quad
 ((a_0+u_0^4-a_0u_0^2)^2-1)(n_0+4d_0Y)^2+1.
$$
Scale $(a_0-e_0,r_0,n_0,d_0-Y,u_0-Y,F,G)$ to $t\mathbf s$ with $\mathbf s=(a,r,n,d,u,f,g)$ algebraically independent over $k$. Write $D=k[\mathbf s]$, $K=k(\mathbf s)$. The sign of the first base element has been chosen for convenience.

The [finite projection](campaign54_lifts.md#proof-using-every-branch) applies without change. Indeed eliminating $e_0,d_0,u_0$ with the base coordinates gives monic reductions at $a_0^6,Y^{12}$ with lower total degree in these two unknowns. Thus the original ring is finite over the base, and the base quantities are independent. Along this generic scaling take all embeddings of its fraction field over the base field into algebraic Puiseux series in $t^{-1}$ over $\overline K$. Orders of growth below are formal orders. If a physical polynomial has growth at most $t^j$ for every embedding, for $j$ an integer, every value of its normalized limit is integral over $D$. In fact the base is normal, so the monic minimal polynomial has polynomial base coefficients. Bounding all conjugates bounds the coefficient at distance $i$ from the leading term by degree $ij$, since the directions are independent. Taking leading terms gives the assertion.

To recall why fractional powers suffice, over an algebraically closed residue field of characteristic zero translate a monic polynomial to remove the penultimate term, and choose a rational power rescaling giving at least one lower coefficient of order zero with all others integral. Unless already a pure power, the reduction cannot have only one distinct root since its penultimate coefficient vanishes. Split the coprime reduced factors, lifting recursively by the Bézout identity one coefficient at a time, and induct on degree. This gives a common finite denominator for each finite set of algebraic elements. Replacing the parameter by any nonzero series of order one is allowed by formal inversion after extracting its unit root.

## Two different ways to suppress large branches

Under the contrary hypothesis $J'_5=0$ the embeddings have the following bounds.

* All inputs are $O(t)$ by the monic reductions. On large branches $Y$ has order $t$, and $a_0^2-1=O(t^{-2})$ by reading seven. Moreover $u_0d_0=O(t^{7/4})$ by reading eleven. To see the latter, if $u_0$ or $d_0$ has order at most $t^{3/4}$ the result follows. Otherwise the leading product gives $u_0^4 d_0=O(t^4)$ and $d_0=O(t)$.
* Else $Y=o(t)$, so $u_0,d_0$ have order $t$. Reading eleven forces $Y=O(1)$. Reading five forces either $e_0=o(t)$ with $a_0/t\to a$ (I), or $a_0=o(t)$ with $e_0/t\to-a$ (II). On II, $J'_5=0$ bounds the fifth polynomial by $O(t^4(1+|a_0|))$ in growth notation. Hence $a_0=O(1)$. On I we need only boundedness of $Y$.

There must be an I since otherwise $(a_0^2-1)Y^2$ would be bounded in every embedding, forcing this independent nonconstant polynomial to be constant by its monic equation.

**Lemma.** For any polynomial $B(a_0,Y)$ over $k$ bounded on every I, its limits there belong to $k$.

Indeed $B$ is automatically bounded on II. If its degree in $Y$ is $l$, consider
$$
              (a_0^2-1)^p B,\qquad (u_0d_0)^m B.
$$
Use $4p\ge l,\ m\ge4l$. Their growth exponents on the large branches are at most $l-2p,\ l+7m/4$, hence at most $2p,2m$. On I and II the latter bounds also hold. At any I limit $\beta$ the two normalized limits are
$$
                    a^{2p}\beta,\qquad (ud)^m\beta .
$$
Both are integral. Thus $\beta$ itself is integral over $D$. For example, the coefficients of its minimal polynomial over $K$ become polynomials after clearing the corresponding power of either factor. The coprimality in $D$ removes all denominators.

There is a slight point about degree here. The monic equation supplied by the first test has coefficients homogeneous of degrees $2pi$ at distance $i$, some possibly zero. Dividing by the appropriate powers of $a$ shows that $\beta$ is algebraic over the field of direction **ratios**. Adjoining $a$ to that field is purely transcendental, so its minimal polynomial over $K$ still has degree-zero coefficients. These also belong to $D$, hence are constants. This proves the lemma, including algebraic rather than rational limits.

## A common polynomial probing all unresolved coefficients

On each I use $z=1/a_0$ as local parameter. Its order in $t^{-1}$ is one. Write $Y$ as a series in $z^{1/N}$ for a common positive integer $N$, with nonnegative exponents. Each series has some coefficient outside $k$. Otherwise it would be algebraic over $k(z)$, which would violate independence of $a_0,Y$ in the actual graph. To justify descent, $Y$ is algebraic over $K(z)$ since this branch lies in a finite extension of $K(t)$ and $z$ is nonconstant over $K$. Clear denominators in a polynomial relation and expand the finitely many coefficients in a $k$-basis of their span in $K$. If the series has coefficients in $k$, each component gives a relation separately, at least one of which is nontrivial.

For each I truncate its series just before its first nonconstant coefficient. Multiply the factors $Y-$truncation, including each rotation of each truncation by $N$th roots of unity on the parameter. This gives
$$
           H(z,Y)=\prod_i\prod_{\zeta^N=1}
                    (Y-T_i(\zeta z^{1/N}))\in k[z,Y].
$$
Multiplicity and coincident truncations are allowed. On each I the product has finite order and **nonconstant** leading coefficient. Indeed, writing $c\notin k$ for the branch's first nonconstant coefficient, every factor has a nonzero constant leading coefficient if there was an earlier discrepancy, or leading coefficient $c-b$ for some $b\in k$ otherwise. At least the factor from this very branch is of the second kind. Their product is a nonconstant polynomial in $c$, hence outside $k$.

Take the minimum order $q$ of $H$ among all I. Discard its terms of $z$-degree above $\lfloor q\rfloor$, obtaining $H_0$. This retains the leading coefficient on every minimizing I and leaves order at least $q$ everywhere on I because $Y$ is bounded. Now
$$
               B=a_0^{Nq}H_0(1/a_0,Y)^N
$$
is a polynomial. It is bounded on every I and its limit on any minimizer lies outside $k$, contradicting the lemma. This argument imposes no separation or transversality hypothesis on the I roots.

## Controls and return

The [degree 11 and 15 witnesses](campaign65_calibrationslimits.md#a-finite-certificate-and-a-recovered-polynomial) remain explicit shorter tests for the two nonsquare balances. The new proof does not give a universal truncation length. It targets the first missing direction on the **whole family**. For example let the two series be $Y=z+c z^{3/2}$ and $Y=2z+d z^2$, with $c,d$ independent parameters. Testing just the former with $z^{-3}(Y-z)^2$ gives a pole on the latter. The rotation product $(Y-z)^2(Y-2z)^2$ has orders five and six. After dropping terms above degree five and dividing by $z^5$ one reads $c^2$ on the first and zero on the other. Conversely, if only the first multiplier of the lemma is available, a limit $n/a$ would survive every sufficiently high power. If the vanishing fifth restriction is dropped then $a_0$ may have order $\sqrt t$ on II, so neither normalization need bound the proposed test there. Controlling exactly that population is the next question.

This gives a common lifting test for local answers with different orders of contact. The [gadget](campaign66_calibrationsedge.md) uses the same requirement of testing every surviving lift before charging a common question. In the graph proof a product clears the competing histories simultaneously and two independent price bounds remove poles. The gadget permits only linear readout after installation. Even when a product would separate the candidates, that operation must be independently authorized and paid for.
