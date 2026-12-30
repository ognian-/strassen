"""Trace value-only, type-only and mixed paths in a pinned lean4export environment.

Use reach.cpp on the TSV written by terms.cpp. The Python step labels the
paths and the counts. It does not import any code from the clone.
"""

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

from .source_scan import BASE, REVISION, inspect_targets

MODES = ("value", "type", "first_value", "first_type", "any")
PATH = {"v": "value", "a": "first_value", "t": "first_type"}
ARCHIVE = BASE / "artifacts/campaign57_pilot"
SUPPORT = [
    "propext",
    "Quot.sound",
    "Classical.choice",
    "Quot",
    "Quot.mk",
    "Quot.lift",
    "Quot.ind",
    "Nat.add",
    "Nat.sub",
    "Nat.mul",
    "Nat.pow",
    "Nat.gcd",
    "Nat.div",
    "Nat.mod",
    "Nat.beq",
    "Nat.ble",
    "Nat.land",
    "Nat.lor",
    "Nat.xor",
    "Nat.shiftLeft",
    "Nat.shiftRight",
    "String.ofList",
    "Char.ofNat",
    "List",
    "eagerReduce",
    "Nat",
    "String",
    "String.mk",
    "Char",
    "optParam",
    "autoParam",
    "semiOutParam",
    "outParam",
]
GF = "GaussianFoundations."
MC = "MainClauses.ArithmeticGeometry."
SC = "SectionsAndComplements.Close."
FC = "FiniteCoverTheory."
AX = set(SUPPORT[:3])
CONTROLS = {
    "classical": GF + "Main.riemann",
    "weil": GF + "Join.weilBound",
    "charged": GF + "Cube.initialChargedBitModelsExist_of_seedClaim",
    "seed": GF + "Seed.claim",
    "cost": GF + "Cost.nonempty_complexityMeasureFamily",
    "small_test": GF + "WeilBound.residue_eq_zero",
    "primes": GF + "Curve.weilInequality",
    "points": GF + "Points.main",
    "covers": FC + "Cost.legsAreBounded_of_hasRate",
    "entropy": FC + "Entropy.Model.info_le_pair_flag",
    "pascal": "GaussianVarieties.Pascal.check_lucas",
    "jets": "PCurvatureTheory.Zero.estimate",
    "curvature": "GrothendieckKatz.grothendieck",
    "section": "SectionsAndComplements.sectionConjecture",
    "models": MC + "models",
    "assembly": MC + "IsobaricReciprocityDirectSums.glue",
    "realization": MC + "AllSums.s_core",
    "holomorphic": SC + "FunctorialLifts.a_liftsL",
    "satake": SC + "Gq.a_lawsB",
    "induction": MC + "Rest.TensorInduction₂.character",
    "twists": "FunctorialityAllFields.P.step",
    "separation": "SolubleTowers.algebraicTwistSeparation_holds",
    "pair_order": "SolubleTowers.S1.exists_heckePair_ratio_orderOf_gt",
    "sato_tate": SC + "Gb.satoTate",
    "periods": MC + "Ring.periodRingsComparison_holds",
    "arthur": "ArthurParameters.ramanujan_conjecture_arthur_form",
    "iwahori": "ArthurParameters.generic_tempered_of_iwahori_fixed",
}
PROBES = {
    **CONTROLS,
    "classical_type": "RiemannHypothesis",
    "seed_type": GF + "Seed.Claim",
    "theta": GF + "Theta.weilBound",
    "flow": GF + "Theta.weilBound_of_flows",
    "code": GF + "Theta.exists_code",
    "orbit": GF + "Curve.exists_orbit",
    "graph": GF + "codesGiveWeil",
    "dirichlet": GF + "WeilBound.dirichlet",
    "zeta": GF + "WeilBound.zeta",
    "identity": GF + "HeckeCharacters₂.zeta",
    "bit_models": GF + "Main.chargedBitModelWithMatricesExists_holds",
    "round": GF + "Seed.Round.claim_of",
    "surface": GF + "Seed.surfaceClaim",
    "circuit": GF + "Seed.Circ.machineClaim",
    "sort": GF + "Seed.sortClaim",
    "packing": GF + "Seed.packClaim",
    "prices": GF + "Cost.Sizes.complexityMeasureFamilyOfSizes",
    "crossing": GF + "Crossings.κ_spec",
    "entropy_split": FC + "Entropy.Model.d2_flag_add_flag",
    "pascal_index": "GaussianVarieties.Pascal.lucas_mul",
    "frames": "PCurvatureTheory.Zero.Effective",
    "ordinary_equations": "PCurvatureTheory.grothendieck",
    "cofinite": "MainClauses.AnabelianReciprocity.AnabelianReciprocityLaw.onePlaceCriterion",
    "asymmetric": "MainClauses.AnabelianReciprocity.AnabelianReciprocityLaw.bothCasesOccur",
    "open_sections": "SectionsAndComplements.witness_exists_smooth_proper_curve_two_le_genus",
    "wd_complete": "WeilDeligneTheory.P.par_ext",
    "wd_primitive": "WeilDeligneTheory.P.prim_of_par",
    "wd_orientation": "WeilDeligneDictionary.WeilDeligneLFactor.rho_agree",
    "wd_factors": "LocalCorrespondence.WD.WeilDeligneLFactorInv",
    "cuspidal_cover": "FormsAsCovers.Statement.IsCover",
    "every_place": MC + "CoverRepresentations.CoverEveryPlace.result",
    "grand": MC + "grand_riemann_hypothesis_holds",
    "shtukas": "AbelianMotives.shtukas",
    "word_comparison": MC + "Ring.wordsAgree",
    "full_projector": MC + "Projector.result",
    "late_projector": MC + "Projector.Separate.exists_value",
    "motive_law": MC + "Projector.Endomorphisms",
    "maass_algebraic": MC + "MaassFormsAdelic.algebraic",
    "maass_coefficient": MC + "MaassFormsAdelic.Integral.isIntegral",
    "maass_integrality": MC + "MaassFormsAdelic.s_integral",
    "translation": GF + "Code.Faithful.injective",
    "translation_distance": GF + "Code.dist_mul",
    "finite_kernel": GF + "Flow.Lie.exists_finset",
    "entropy_join": FC + "Entropy.Model.d2_add_sq_le",
    "higher": "PCurvatureTheory.higher",
    "zero_curvature": "PCurvatureTheory.ZeroCurvature",
    "tower_lift": "MainClauses.AnabelianReciprocity.Tower.Lifting.exists_lift",
    "tower_unique": "MainClauses.AnabelianReciprocity.Tower.Lifting.isomorphic",
    "ihara": "MainClauses.AnabelianReciprocity.Forms.HyperbolicCurveLGroup.Ihara.surjectiveForSomeMarking",
    # Operations used by the local examples, alongside their actual clients.
    "hecke_action": "AutomorphicRepresentation.Rep.HasSatakeParameters",
    "euler_polynomial": "GeneralLinearForms.SatakeSystemBackground.eulerFactorPolynomial",
    "matching": SC + "FunctorialLifts.IsLiftAt",
    "symmetric_power": MC + "FunctorialOperations.IsSymmetricPower",
    "local_law": "LocalCorrespondence.LLC",
    "wd_pair": "LocalCorrespondence.WD",
    "wd_unramified": "LocalCorrespondence.WD.Unr",
    "wd_intertwiner": "LocalCorrespondence.WD.Iso",
    "wd_product": "LocalCorrespondence.WD.IsTensorProductWD",
    "wd_relation": "LocalCorrespondence.WD.rel",
    "cup_law": GF + "Points.H1.IsCup",
    "zeta_orders": GF + "Points.H1.ZerosArePoints₂",
    "code_value": GF + "Code.A",
    "support": "ArthurParameters.HasArthurForm",
    "generic_law": "ArthurParameters.GenericIwahoriTemperedness",
    "ihara_type": "MainClauses.AnabelianReciprocity.Forms.HyperbolicCurveLGroup.IharaIsomorphism",
}
BATCH_A = 1 << 62
BATCH_K = 1 << 63


def configure(gln):
    header = inspect_targets(gln)
    names = json.loads((gln / "comparator.json").read_bytes())["theorem_names"]
    public = list(header["public"])
    primary = [
        n for n, entry in header["public"].items() if not entry["reuses_public_types"]
    ]
    aux = names[len(public) :]
    assert len(primary) == 24 and len(public) == 29 and len(aux) == 3829
    return public, primary, aux


def requests(public, aux, control=CONTROLS, probes=PROBES):
    groups = {
        "R": public,
        "A": aux,
        "K": SUPPORT,
        "C": list(control.values()),
        "P": [*probes.values(), *public],
    }
    assert len(set(public + list(control.values()))) == len(public) + len(control) <= 62
    assert len(groups["P"]) == len(set(groups["P"]))
    return "".join(f"{key}\t{n}\n" for key, B in groups.items() for n in B)


def parse(lines):
    direct = {}
    D = {}
    counts = {}
    masks = {}
    axioms = set()
    missing = set()
    hist = {key: {} for key in MODES}
    paths = {}
    rows = {}
    G = None
    P = set()
    for line in lines:
        k, *a = line.rstrip("\n").split("\t")
        if k == "D":
            i, tag, n = a
            assert int(i) not in D
            D[int(i)] = (tag, n)
        elif k == "Z":
            axioms.add(int(a[0]))
        elif k == "P":
            P.add(int(a[0]))
        elif k == "G":
            G = dict(
                zip(
                    (
                        "declarations",
                        "type_refs",
                        "value_refs",
                        "later_refs",
                        "self_refs",
                        "passes",
                        "probe_passes",
                    ),
                    map(int, a),
                    strict=True,
                )
            )
        elif k == "C":
            counts[a[0]] = int(a[1])
        elif k == "X":
            missing.add(a[0])
        elif k == "M":
            i, *bits = map(int, a)
            assert len(bits) == len(MODES)
            assert bits[-1] == bits[0] | bits[1] | bits[2] | bits[3]
            masks[i] = bits
        elif k == "F":
            j, m, c = map(int, a)
            hist[MODES[j]][m] = c
        elif k == "R":
            j, x, t, v = map(int, a)
            rows[j] = (x, t, v)
            direct[j] = {"t": [], "v": []}
        elif k == "I":
            j, e, x = a
            direct[int(j)][e].append(int(x))
        elif k == "W":
            i, mode, y, *seq = a
            i, y = int(i), int(y)
            assert (
                seq
                and int(seq[-1][1:]) == y
                and seq[0][0] == ("t" if mode == "t" else "v")
            )
            if mode == "v":
                assert all(s[0] == "v" for s in seq)
            paths[i, mode, y] = seq
        else:
            raise ValueError(k)
    assert G and sum(counts.values()) == G["declarations"]
    assert all(sum(items.values()) == G["declarations"] for items in hist.values())
    assert set(masks) == set(D)
    for i, (x, t, v) in rows.items():
        assert t == len(direct[i]["t"]) and v == len(direct[i]["v"])
        for y in P - {x}:
            for m, name in PATH.items():
                assert bool(masks[y][MODES.index(name)] & (1 << i)) == (
                    (i, m, y) in paths
                )
    return G, counts, D, masks, axioms, missing, rows, hist, direct, paths


def summarize(graph, public, primary, aux, control=CONTROLS, probes=PROBES):
    G, counts, D, masks, axioms, missing, rows, hist, direct, paths = graph
    assert not missing.intersection([*public, *aux, *SUPPORT])
    assert {D[j][1] for j in axioms} == AX
    root_names = public + list(control.values())
    labels = [s.removeprefix("Results.") for s in public] + list(control)
    labels_at = {n: lab for lab, n in zip(labels, root_names)}
    a_mask = sum(1 << j for j, n in enumerate(public) if n in primary)
    p_mask = (1 << len(public)) - 1
    totals = {}
    for name, g in hist.items():

        def reach(mask, g=g):
            return sum(c for m, c in g.items() if m & mask)

        totals[name] = {
            "primary": reach(a_mask),
            "all_public": reach(p_mask),
            "requested": reach(p_mask | BATCH_A),
            "exported_seeds": reach(p_mask | BATCH_A | BATCH_K),
            "only_one_public": sum(
                c for m, c in g.items() if (m & p_mask).bit_count() == 1
            ),
            "all_primary_roots": sum(c for m, c in g.items() if (m & a_mask) == a_mask),
        }
    selected = {}
    for j, (x, t, v) in rows.items():
        assert D[x][1] == root_names[j]
        selected[labels[j]] = {
            "declaration": D[x][1],
            "kind": D[x][0],
            "id": x,
            "direct_type": t,
            "direct_value": v,
            "value_excluding_direct_type": len(
                set(direct[j]["v"]) - set(direct[j]["t"])
            ),
            "axioms": sorted(D[y][1] for y in axioms if masks[y][-1] & (1 << j)),
            "closure": {
                n: sum(c for m, c in h.items() if m & (1 << j)) for n, h in hist.items()
            },
        }
    assert len(selected) >= len(public)
    missing_probes = {k: v for k, v in probes.items() if v in missing}
    requested_probes = {n: k for k, n in probes.items() if n not in missing}
    requested_probes.update({n: labels_at[n] for n in public})
    ids = {requested_probes[n]: i for i, (_, n) in D.items() if n in requested_probes}
    assert ids.keys() == set(requested_probes.values())
    clients = {}
    for label, x in ids.items():
        A = {"declaration": D[x][1], "kind": D[x][0], "id": x}
        for mode, mask in zip(MODES, masks[x]):
            A[mode] = [lab for j, lab in enumerate(labels) if mask & (1 << j)]
        clients[label] = A
    # Keep one copy of each actual path, with an edge type per hop.
    records = {}
    used = set()
    stats = Counter()
    for (i, m, y), seq in paths.items():
        start = rows[i][0]
        used.add(start)
        end = requested_probes[D[y][1]]
        X = records.setdefault(labels[i], {}).setdefault(end, {})
        stats[PATH[m]] += 1
        used.update(int(s[1:]) for s in seq)
        if m == "a" and seq == paths.get((i, "v", y)):
            X[PATH[m]] = "value"
        else:
            X[PATH[m]] = " ".join(seq)
    path_data = {
        "terms": {str(x): D[x] for x in used},
        "routes": records,
        "roots": {k: str(v["id"]) for k, v in selected.items()},
    }
    summary = {
        "revision": REVISION,
        "solution_sha256": "c3072ccce91fe4e6e9cd4019a5508ec39d721cca6058f24f0f20f2fb586dc5c7",
        "counts": G,
        "by_kind": counts,
        "closure": totals,
        "unreached": G["declarations"] - totals["any"]["exported_seeds"],
        "primary": [labels_at[n] for n in primary],
        "public": labels[: len(public)],
        "controls": list(control),
        "other_export_requests": SUPPORT,
        "absent_probes": missing_probes,
        "roots": selected,
        "clients": clients,
        "path_counts": dict(stats),
    }
    return summary, path_data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("gln", type=Path)
    parser.add_argument("--requests", type=Path)
    parser.add_argument("--graph", type=Path)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--names", type=Path, help="also check the published name list")
    args = parser.parse_args()
    if not __debug__:
        parser.error("assertions required")
    public, primary, aux = configure(args.gln)
    if args.names:
        assert args.names.read_text().splitlines() == public + aux + SUPPORT
    if args.requests:
        args.requests.write_text(requests(public, aux))
    if args.graph:
        with args.graph.open() as f:
            s, p = summarize(parse(f), public, primary, aux)
        if args.out:
            assert args.out.resolve() != ARCHIVE.resolve()
            args.out.mkdir(exist_ok=True, parents=True)
        for tag, data in [("terms", s), ("paths", p)]:
            b = (
                json.dumps(data, sort_keys=True, ensure_ascii=False, indent=2) + "\n"
            ).encode()
            name = "gln_" + tag + ".json"
            if args.out:
                (args.out / name).write_bytes(b)
            else:
                assert b == (ARCHIVE / name).read_bytes()
            print(name, len(b), hashlib.sha256(b).hexdigest())
        print(s["counts"], s["closure"]["any"], s["absent_probes"])


if __name__ == "__main__":
    main()
