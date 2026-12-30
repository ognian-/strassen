"""LVII. Prospective decisions and controls after the reboot.

Historical controls and pre-existing LVII outcomes remain evidence in their own
right. These are predictions for the subsequent work in calibrations*.py.

* Jets. After purchase of the tree, two active nodes should only help if
  admission changes, not merely the identity of a customer. Test the maximum
  length shared by two markets on every already delivered walk.
* Packing. Unequal priors make a scan hide costly minority receipts. A charged
  binary response should first pay on an incompatible split, if at all.
  Keep all paid controls, installation and the compulsory absence signal.
* Wires. A common optimal prefix need not preserve single-loss recovery.
  Test actual physical matrices under the delayed promise.
* Wire recovery. Checkpoints with shrinking final blocks should improve the
  3/4 exponent. A transverse cut must not be paid for as a cylinder.
* Fox. Holding one arm fixed makes the other gain useless after two losses
  if that other arm is erased cheaply. Look for an obstructing *common* loss.
  For pole codes, tied clean prices can hide a change of loss signature.
* Clocks. Expect three quote classes to persist immediately outside each
  certified window. Test physical contacts with both adjacent rational caps.
* Phase. A single width threshold on the uncertainty should suppress sign
  calibration. Reprice the paid bank bit at every intermediate disclosure.
* Variations. The pre-third spare should affect physical failures before
  it affects residual communication. Test actual minors at all eight starts.
* Representations. The last unequal cubic case should fail by leading
  cancellation. Test mixed directions as a control on slice arguments.
* Pascal. Pruning by address should beat a second unpruned miss tree.
  Count one copy of each comparison but pay the pruning rule.

These predictions are not required outcomes of the verification.
"""

from fractions import Fraction as Q

from ..fortyseven.common import get, past

REQUIRES = (
    "calibrations_clock",
    "calibrations_flags",
    "calibrations_markets",
    "calibrations_packets",
    "calibrations_pascal",
    "calibrations_poles",
    "calibrations_spares",
    "calibrations_wires",
    "calibrations_fox",
)


def run(times, inputs):
    z = {k.removeprefix("calibrations_"): get(k, inputs) for k in REQUIRES}
    old = past(56, "missbranch")
    reports = z["pascal"]
    M = [
        (w, t)
        for j, file in enumerate(reports)
        for w, t in zip(file, old[j // 4][j % 4]["rows"], strict=True)
    ]
    assert len(M) == 240
    assert all(Q(w["cost"][1]) < Q(w["cost"][0]) < Q(t[0][3]) for w, t in M)
    assert all(w["samples"][i][1] < t[3][i][3] for w, t in M for i in (0, 1))
    first = [sum((x["first"][i][0] or 10**10) <= 4096 for x, y in M) for i in range(3)]
    both = sum((x["first"][0][1] or 10**10) <= 4096 for x, y in M)
    measured = [
        sum(w["samples"][i][2] + len(w["codes"][0]) < w["samples"][i][1] for w, t in M)
        for i in range(3)
    ]
    assert [first, both, measured] == [[182, 163, 96], 170, [151, 162, 159]]
    assert all(
        [x[:3] for x in g] == [x[:3] for x in z["spares"]["fronts"][0]]
        for g in z["spares"]["fronts"]
    )
    return {
        "clocks": [
            [x["cap"], x["swallow"]["plateaus"], x["swallow"]["silent"]]
            for x in z["clock"]["experiments"]
        ],
        "jets": [
            sum(w[0][2][j]["regret"][1][0] > 0 for w in z["markets"]["jets"][:24])
            for j in (0, 1)
        ],
        "phase": z["markets"]["dates"][1][:4],
        "packing": [x["packet"][0] for x in z["packets"]["panels"]],
        "pascal": {
            "costs": first,
            "both": both,
            "measured": measured,
            "first cold": [min(w["cold"] for w, t in M), max(w["cold"] for w, t in M)],
        },
        "wires": [len(group["counts"]) - 1 for group in z["wires"]["common"].values()],
        "wire-recovery": z["wires"]["envelopes"][-1],
        "variations": [x[:3] for x in z["spares"]["fronts"][0]],
        "representations": z["flags"]["remaining"],
        "fox": {
            "threshold": z["fox"]["threshold"],
            "gains": z["fox"]["gains"],
            "covered": {j: [x[4] for x in v] for j, v in z["poles"].items()},
        },
    }
