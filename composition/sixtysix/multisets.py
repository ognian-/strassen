"""Pay only maximal positions. Independently test saturated fourth powers at nine."""

from collections import Counter
from itertools import combinations as choose
from string import ascii_lowercase as alphabet

from ._write import emit

STEPS = """abfi cgk dhj el
aek bhi cfj dm gl
acgj bdhi el fk
ack bn dei fm gl hj
ack bn dei fm gl hj
acegi bdfhj
acegi bdfhj
adl bfk cgi em hj
afgj bdk cehi""".splitlines()
PURE = """
adgl beik cfhj
abel cfik dghj
abcl defj ghik
abcl degk fhij
abdl cehk fgij
abcl deik fghj
abcl dfhk egij
abdl cejk fghi
abdl cejk fghi
abdl cfjk eghi
abcl dfgk ehij
abdl cfik eghj
abcl dfik eghj
abdl cfik eghj
abdl cgik efhj
abcl dgik efhj
abdl cghk efij
abdl cgjk efhi
abdl cfjk eghi
abcl dgjk efhi
abdl cgjk efhi
abdl cfjk eghi
abdl chik efgj
abdl chjk efgi
abcl dijk efgh
acfl beik dghj
abel cfhk dgij
abcl dfhk egij
acdl bfik eghj
abfl cdik eghj
abfl cdik eghj
acel bgik dfhj
abgl cdik efhj
acdl bgik efhj
abgl ceij dfhk
acel bgik dfhj
abhl cfgk deij
adel bfhk cgij
abel cfhk dgij
adik bcfl eghj
afik bdel cghj
aeik bcfl dghj
abil cdgk efhj
abhl cdgk efij
abjl cdgk efhi
abil cegk dfhj
afik bdel cghj
abjl cdhk efgi
agik bcfl dehj
abil cehk dfgj
abgl cfij dehk
acil behk dfgj
abjl cehk dfgi
abil cegk dfhj
acel bgik dfhj
abgl ceik dfhj
abil cfhj degk
afjk bdel cghi
abjl cdhk efgi
abjl cdhk efgi
achl bejk dfgi
abhl ceik dfgj
acel bgik dfhj
abdl cgik efhj
abel cfjk dghi
abdl cgjk efhi
adfl bejk cghi
aghk bcel dfij
aghk bdel cfij
aghk bcfl deij
adel bghk cfij
abfl cgik dehj
adfl bgij cehk
agik bcfl dehj
abil cfgk dehj
acil behk dfgj
abil cegk dfhj
acel bgik dfhj
acgl bejk dfhi
afjk bdel cghi
abjl cdhk efgi
abjl cdhk efgi
achl bfik degj
adel bghk cfij
acgl bfjk dehi
abjl cehk dfgi
abjl cehk dfgi
adfl bghj ceik
acil bfhk degj
achl bejk dfgi
adfl bgij cehk
abjl cehk dfgi
achl bfik degj
acil bfgk dehj
acik begl dfhj
adhl beij cfgk
adgl behk cfij
abij cegl dfhk
aegl bdhk cfij
adgl behk cfij
abgl cehk dfij
adel bfhk cgij
adjk bcfl eghi
afik bdel cghj
agij bcfl dehk
abgl ceij dfhk
acjk bdfl eghi
aehk bdfl cgij
abhl cefk dgij
aghk bdel cfij
agij bdfl cehk
acjk bdfl eghi
aegl bcik dfhj
achl beij dfgk
acgl beij dfhk
adgl bcik efhj
adjk bcgl efhi
aegl bcik dfhj
afik bghj cdel
afij begl cdhk
aehl bdij cfgk
adhl bfij cegk
ahij bdfl cegk
aejk bcgl dfhi
aghk beij cdfl
achl bfij degk
adjk begl cfhi
afik bdgl cehj
afik bcgl dehj
aegl bcik dfhj
abjl cdgk efhi
adgl bcik efhj
acil bdgk efhj
adil bghj cefk
adhl begk cfij
aehk bdfl cgij
acjk bdfl eghi
abjl cegk dfhi
aehl bcjk dfgi
abkl cdij efgh
adhl bfij cegk
abkl cfgj dehi
adil bfhj cegk
adhl bfij cegk
aehl bfij cdgk
adil bfhj cegk
ackl bfij degh
aeil bcgk dfhj
aefl bdhk cgij
abil cdgk efhj
abil cdfk eghj
abjl cdgk efhi
afil bdek cghj
aejl bdgk cfhi
adil bghj cefk
abkl cehj dfgi
afil bdhk cegj
afjk bchl degi
agij bdhl cefk
aehl bcjk dfgi
abkl cdij efgh
adil bfhj cegk
adil bfhj cegk
adil bghj cefk
abjl cegk dfhi
abjl cegk dfhi
aeil bdhk cfgj
aehl bcjk dfgi
aehl bfij cdgk
ackl bfij degh
aejl bdgk cfhi
agik bdfl cehj
adjk befl cghi
ackl behj dfgi
afil behj cdgk
afil bdhk cegj
adjl bghi cefk
agil befk cdhj
aejl bfhi cdgk
adil bfhj cegk
agij behk cdfl
aehl bdij cfgk
abjl cdhk efgi
adij bfhk cegl
abjl cdhk efgi
adjk befl cghi
afhk beij cdgl
adjk bchl efgi
aeik bfhj cdgl
aeik bdgl cfhj
abjl cdhk efgi
abjl cdhk efgi
adjk bchl efgi
aejk bchl dfgi
aehl bcjk dfgi
acjl bdik efgh
abjl cdhk efgi
afij bdhl cegk
aejl bchk dfgi
adjk begl cfhi
agjk bdfl cehi
afjl begk cdhi
afil bdhk cegj
afij bdhl cegk
afjl bdik cegh
afjk bdgl cehi
aehl bcjk dfgi
abkl cdij efgh
adil bcjk efgh
adjl begk cfhi
aeik bdhl cfgj
aeil bdhk cfgj
acjl behk dfgi
aeik bghj cdfl
aehl bdjk cfgi
afgl bdik cehj
aejl bdgk cfhi
acjl bdhk efgi
adil begk cfhj
adil begk cfhj
ackl behj dfgi
afjl bcik degh
agik bdhl cefj
ackl bfhj degi
afjl bcik degh
aeil bfhj cdgk
afik bdhl cegj
acjl beik dfgh
aehl bfgk cdij
adjk begl cfhi
aghj bdik cefl
adhl bcjk efgi
aegl bfhj cdik
aehl bfgj cdik
afhj begl cdik
afij bdhl cegk
adik bfhj cegl
acil behk dfgj
acjk bdhl efgi
acjl behk dfgi
adik bfhj cegl
afhk bdij cegl
acil behk dfgj
acjk bdhl efgi
acjl bdik efgh
adhl beij cfgk
acjl bfgk dehi
adjl bfhi cegk
adil bfhj cegk
adjl behk cfgi
ackl bghi defj
aehl bfgj cdik
aghj befl cdik
afgj bdil cehk
adil bfhj cegk
adjk behl cfgi
aeil bfgk cdhj
aghk bfij cdel
acil bfhj degk
adjk begl cfhi
abjl cdhk efgi
abjl cehk dfgi
acjl bdik efgh
aghj beik cdfl
aghj beik cdfl
aghk befl cdij
abjl cdhk efgi
adjk begl cfhi
adjk begl cfhi
abjl cehk dfgi
abjl cdhk efgi
achl bdjk efgi
acjl beik dfgh
abjl cfhi degk
adjk begl cfhi
agij bdhk cefl
acjl behk dfgi
acil bfhk degj
adgl bejk cfhi
aegl bfij cdhk
adgl bfik cehj
abjl cdhk efgi
achl bdjk efgi
acjl bdhk efgi
acjl beik dfgh
adhl bfik cegj
achl bejk dfgi
acjl behk dfgi
afhl beij cdgk
acjl behk dfgi
aejk bghi cdfl
aejk bghi cdfl
adil bfgj cehk
aejl bfhi cdgk
agik befl cdhj
afil bdhk cegj
aejl bchk dfgi
ackl behj dfgi
adjl bcik efgh
afjl bcik degh
adjl bghi cefk
aghk bfij cdel
abjl cfgk dehi
adjk begl cfhi
adhl bfik cegj
aejl bcik dfgh
aghk bdij cefl
ahij bdfl cegk
afil bdhk cegj
adjl behk cfgi
aehl bcjk dfgi
aejl bchk dfgi
aejl bfhk cdgi
aejl bfhk cdgi
acjl bfik degh
aehl bfik cdgj
afhl beij cdgk
aejk bdhl cfgi
agij behk cdfl
acjl behk dfgi
aehl bcjk dfgi
acjl behk dfgi
aehl bfik cdgj
agij behk cdfl
aejl bdik cfgh
aegl bdjk cfhi
aghk beij cdfl
afgl beij cdhk
afjl bchk degi
agjk bdhl cefi
afjl bghk cdei
aghl beik cdfj
ahil bejk cdfg
""".strip().splitlines()


def segment(n, k):
    return ["".join(t) for t in choose(alphabet[:n], k)]


def shadow(a, b):
    return len(b) >= len(a) and all(
        x <= y for x, y in zip(a, b[-len(a) :], strict=True)
    )


def run():
    roots = [
        t
        for j in range(6)
        for t in segment(16 if j < 2 else 20 - 2 * j, j)
        if all(ord(x) - 96 >= 2 * i for i, x in enumerate(t, 1))
    ]

    def certificate(F, steps, q, kit=False):
        tests = iter(steps)
        bounds = []
        records = []

        def visit(F):
            bound = len(F)
            if q == 9 and not kit:
                count = sum(t[-1] == "l" for t in F)
                bound = min(bound, 296 + count)
            if bound < 300:
                bounds.append(bound)
                return
            S = next(tests).split()
            assert sum(len(t) - 1 for t in S) == q and len(set("".join(S))) == q + len(
                S
            )
            if kit:
                assert all(
                    2 <= len(t) <= 3 and t[-1] < alphabet[22 - 2 * len(t)] for t in S
                )

            elif q == 8:
                assert all(
                    2 <= len(t) <= 5 and t[-1] < alphabet[20 - 2 * len(t)] for t in S
                )
            else:
                assert all(len(t) == 4 and t[-1] <= "l" for t in S)
            records.append([len(F), " ".join(S)])
            for a in S:
                visit([t for t in F if not shadow(a, t)])

        visit(F)
        assert next(tests, None) is None
        return {"records": records, "bounds": sorted(Counter(bounds).items())}

    # Restrict the second-largest block before forming any shadows.
    small = [
        "ahl bij cem dfk gn",
        "adm bel cp fo gn hj ik",
        "abk cem dfl gn ho ij",
        "afl bij cdk eo gn hm",
        "ael bgk cdj fo hn im",
        "aem bn chl dik fgj",
    ]
    shortroots = [
        t
        for j in range(4)
        for t in segment(18 if j < 2 else 22 - 2 * j, j)
        if all(ord(x) - 96 >= 2 * i for i, x in enumerate(t, 1))
    ]
    # Common block of twelve with 298 identical singleton names in every channel.
    W = segment(11, 5)[:300]
    B = [
        (set("a" + t.translate(str.maketrans(alphabet[:11], alphabet[1:12]))),)
        for t in W
    ]
    B = [(s, set(alphabet[:12]) - s) for (s,) in B]
    assert all(len(s) == len(t) == 6 for s, t in B)
    assert all(len(i | j) < 12 for a, b in choose(B, 2) for i in a for j in b)
    reverse = []
    for t in [9, 10]:
        K = [z for j in range(2, 6) for z in segment(t, j)]
        Z = K[:300]
        reverse.append(
            [
                t,
                len(K),
                sum(not any(set(z) < set(w) for w in Z) for z in Z),
                len(segment(t, 5)),
            ]
        )
    return {
        "eight": certificate(roots, STEPS, 8),
        "small": certificate(shortroots, small, 9, True),
        "pure": certificate(segment(12, 4), PURE, 9),
        "reverse": reverse,
        "surviving": W,
        "nine_other": len(segment(11, 4)),
    }


if __name__ == "__main__":
    emit(run)
