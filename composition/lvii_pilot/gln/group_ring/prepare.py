"""Materialize the pinned gln sections for the separate Langlands experiment."""

import argparse
from hashlib import sha256
from pathlib import Path

SOURCE = "Functoriality/SmallRank/AutomorphicForms/SolubleTransfers/GroupRingCancellation.lean"
HASH = "9942a0889c2025bb33e17204c3dc65c30f6ec1b6ead3dc922e1c3432155b5fea"
PREFIX = "089d1509b3ccbf284e591ddb195a45909723d940ca2ea316e8d284c59074d8ef"


def prepare(gln, lab):
    raw = (gln / SOURCE).read_bytes()
    if sha256(raw).hexdigest() != HASH:
        raise ValueError(
            "This recipe requires the GroupRingCancellation source at 9924a35"
        )
    lines = raw.decode().splitlines(keepends=True)

    def cut(a, b):
        return "".join(lines[a - 1 : b])

    prefix = cut(1, 1) + cut(12, 573)
    assert sha256(prefix.encode()).hexdigest() == PREFIX
    # Keep the actual definitions of the coefficient rings and their actions.
    # Repeat only the input data and derived lemmas that use h1 through h8.
    reduced = cut(204, 209) + cut(238, 256) + cut(260, 403)
    assert all(f"h{i} :" in reduced for i in range(1, 9))
    assert "h9" not in reduced and "h10" not in reduced
    core = "import TwistPrefix\n\n" + reduced.replace(
        "SeparationHypotheses₂", "Readings"
    )
    lab.mkdir(exist_ok=True, parents=True)
    statement = (
        "import TwistPrefix\nopen Filter\nnamespace SolubleTowers\n"
        + cut(1225, 1236)
        + "end SolubleTowers\n"
    )
    original = "import OriginalClaim\n" + cut(1558, 1579)
    # Specialize the order request inside the original derivation. No imported
    # module or theorem in the source checkout is edited.
    key = cut(507, 544)
    for old, new in (
        ("theorem key :", "theorem linearKey :"),
        ("2 ^ (Finset.univ.erase i₀).card * ", ""),
        ("eq_zero_of_prod_one_sub_mul_eq_zero", "LVII.Twists.linear_order"),
    ):
        assert key.count(old) == 1
        key = key.replace(old, new)
    linear = "import PowerPanel\n" + cut(404, 411) + key + cut(571, 573)
    for name, text in [
        ("TwistPrefix", prefix),
        ("Readings", core),
        ("LinearKey", linear),
        ("OriginalClaim", statement),
        ("OriginalProof", original),
    ]:
        path = lab / (name + ".lean")
        if not path.exists():
            with path.open("xb") as f:
                f.write(text.encode())
        if path.read_bytes() != text.encode():
            raise ValueError(f"{path} differs")
        print(sha256(text.encode()).hexdigest(), name)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("gln", type=Path)
    p.add_argument("lab", type=Path)
    a = p.parse_args()
    prepare(a.gln, a.lab)
