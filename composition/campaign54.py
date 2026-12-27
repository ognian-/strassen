"""Reproduce one Campaign LIV panel, keeping measurements separate."""

import argparse
from graphlib import TopologicalSorter
from importlib import import_module
from pathlib import Path
from time import perf_counter

from .campaign6 import report_json
from .campaign28 import render

ARCHIVE = Path(__file__).resolve().parents[1] / "artifacts" / "campaign54"
PANELS = tuple(
    sorted(
        f.stem
        for f in Path(__file__).with_name("fiftyfour").glob("*.py")
        if not f.stem.startswith("_") and f.stem != "common"
    )
)

# Earlier campaign archives remain read-only. These dependencies refer
# specifically to the LIV --inputs directory for a fresh run.
REQUIRES = {
    "pascalstates": ("twosizes", "pascaldata", "passages"),
    "walkorders": ("walkfaces",),
    "filereport": ("bookfiles", "filetrial", "motionfiles"),
    "fieldprice": ("tuplepolicy",),
    "patchglobal": ("patchclosure",),
    "patchclosure": ("thirdpatch",),
    "thirdfull": ("thirdpatch",),
    "poleadaptive": ("polemenus",),
    "polemenus": ("polecuts",),
    "poleprices": ("principal",),
    "forestreads": ("forestcover",),
    "stars": ("intact",),
    "starcounts": ("intact",),
    "ordertrace": ("orderpeak", "blockexposure"),
    "orderpeak": ("blockexposure",),
    "blockexposure": ("intact", "twoheight"),
    "twoheight": ("exposure", "intact"),
    "exposure": ("fourteen", "intact"),
    "involutions": ("framepairs",),
    "writeroutes": ("writecensus", "writeplans", "onerow"),
    "writecensus": ("writeplans", "projectbills"),
    "wordclosure": ("writeplans",),
    "splitmultiples": ("splitduals", "splitratio"),
    "splitduals": ("splitratio",),
    "signgap": ("foursquare", "fourbases"),
    "doubleheight": ("fourbases",),
    "foursquare": ("fourbases", "fourcolumns"),
    "fourcolumns": ("fourbases",),
    "mixedheight": ("ternary", "mixedbases"),
    "mixedbases": ("ternary",),
    "cuberoutes": ("ternary", "framegraphs", "heights"),
    "heightaudit": ("signheight", "heightpaths"),
    "heightpaths": ("signheight",),
    "heights": ("ternary", "framegraphs"),
    "framegraphs": ("ternary",),
    "chartbillcheck": ("chartlearn", "screenstacks", "chartstream", "chartalternating"),
    "chartlimits": ("screenstacks",),
    "charttariff": ("screenstacks",),
    "screenstacks": ("chartlearn",),
    "chartstream": ("chartlearn",),
    "chartalternating": ("chartlearn",),
    "orderflips": ("chartlearn",),
    "chartfresh": ("chartlearn",),
    "chartlearn": ("chartmasks",),
    "rulerharmonics": ("rulers",),
    "rulers": ("rootprices",),
    "cutsaudit": ("incomingcuts", "rootprices"),
    "twopositions": ("incomingcuts", "rootprices"),
    "eighthreturns": ("basingmoves",),
    "basingaudit": ("basingmoves",),
    "essentialslots": ("priorityclauses", "withdrawals"),
    "binaryswap": ("priorityclauses", "pairaccess"),
    "pairaccess": ("priorityclauses",),
    "swaphistories": ("priorityclauses",),
    "pathaudit": ("priorityclauses",),
    "withdrawals": ("priorityclauses",),
    "pathmemory": ("priorityclauses",),
    "jointlists": ("secondreturns",),
    "chainroles": ("secondreturns",),
    "exitlayers": ("exitmeter",),
    "exitmeter": ("legprices",),
    "tollgap": ("billstates",),
    "billstates": ("secondreturns",),
    "doublepay": ("legprices",),
    "legprices": ("secondreturns",),
    "nestcost": ("returnflats", "returnadvice"),
    "returnadvice": ("returnflats",),
    "returnmenus": ("returnflats",),
    "returnflats": ("returnbanks",),
    "phaseinputs": ("phaseflags", "phasepairs"),
    "phaseflags": ("phasesets",),
    "phaseschedule": ("phasesets",),
    "clocklow": ("clockcaps",),
    "clockprivate": ("clockcaps",),
    "clockflags": ("clockcaps",),
    "clockcaps": ("independent",),
    "widthguards": ("trianglepath",),
    "widthproof": ("widthguards",),
    "slackpaths": ("trianglepath", "widthguards", "takeover"),
    "gainchoice": ("gainbanks",),
    "gainbanks": ("takeover",),
    "namepolicies": ("allnames",),
    "renamed": ("smoothcuts", "later"),
    "pivotpaths": ("fivepairs",),
    "fivepairs": ("flats", "basiswalk"),
    "basiswalk": ("release",),
    "signedorder": ("stock",),
    "oneport": ("cubics", "rightgaps"),
    "portmoves": ("gapprices", "rightgaps"),
    "gapprices": ("cubics", "rightgaps"),
    "cubics": ("vertexwidth", "rightgaps"),
    "blockorder": ("vertexwidth",),
    "endprice": ("paidends",),
    "paidends": ("portcuts", "serialcuts"),
    "signedcuts": ("portcuts", "serialcuts", "paidcuts"),
    "portcuts": ("serialcuts",),
    "cutmasks": ("paidcuts",),
    "paidcuts": ("serialcuts",),
    "armcontrol": ("armchoices",),
    "heatcheck": ("changes", "partitions", "feeplanes"),
    "feeproof": ("changes", "partitions", "feeplanes"),
    "editmonitor": ("changes",),
    "feeplanes": ("changes", "partitions"),
    "armfaults": ("armchoices",),
    "armquotes": ("armchoices",),
    "armcheck": ("armchoices",),
    "slotcounts": ("twoblocks",),
    "countpanels": ("twoblocks",),
    "twoblocks": ("rangebook", "rangevalid", "overlap"),
    "rangevalid": ("rangebook",),
    "overlap": ("rangebook", "rangevalid"),
    "fivecuts": ("hubreads",),
    "silentor": ("hubreads",),
    "dirtyor": ("hubreads",),
    "cleanor": ("hubreads",),
    "hubreads": ("hubfaces",),
    "poolorders": ("packing",),
    "countpeak": ("countsets",),
    "sixbits": ("countpeak",),
    "latecounts": ("countsets",),
    "forests": ("cores",),
    "sevennames": ("cores", "forests"),
    "rainbow": ("cores", "forests"),
    "specbits": ("cores", "forests"),
    "sectors": ("unsigned",),
    "frequencies": ("sectorcheck", "sectors"),
    "otherchart": ("sectors",),
    "signbills": ("sectors",),
    "latepilot": ("strides",),
    "datefront": ("dateadvice",),
    "partial": ("steertapes",),
    "baskets": ("pricebook",),
    "firstcap": ("pricebook",),
    "native38": ("founders",),
    "blockfees": ("twosizes", "twotariffs", "passages"),
    "namedcuts": ("reassign", "shortshelf", "shelves"),
    "onceonly": ("reassign", "timingwords", "quotedates"),
    "farswap": ("shelves", "shortshelf"),
    "shufflecap": ("reassign",),
    "latecodes": (
        "timingwords",
        "thirdlie",
        "namedcuts",
        "shortshelf",
        "shelves",
        "reassign",
    ),
    "reassign": ("shelves",),
    "timingwords": ("reassign",),
    "quotedates": ("reassign",),
    "dualdates": ("reassign",),
    "threedates": ("reassign",),
    "thirdlie": ("reassign",),
    "shortshelf": ("shelves",),
    "twosizes": ("pascaldata",),
    "passages": ("pascaldata", "twosizes", "twotariffs"),
    "twotariffs": ("pascaldata",),
    "repurchases": ("baskets", "pricebook"),
    "margin": ("pricebook",),
    "retrofit": ("pricebook",),
    "installs": ("direct", "arrivals", "obligations"),
    "lifetimes": ("restarts",),
    "obligations": ("silence",),
    "lastletter": ("lookahead",),
    "lookahead": ("obligations", "silence", "separations"),
    "anglebound": ("unsigned",),
    "markcells": ("markcones",),
    "survivor": ("offers", "resale"),
    "freepairs": ("offers", "resale"),
    "branchsales": ("offers", "resale"),
    "resale": ("offers",),
    "lanefees": ("laneprices",),
    "repairs": ("laneprices",),
    "shortlist": ("sourcegroups", "pairpatch", "pairfloor"),
    "loan": ("stages",),
    "ownerpaths": ("stages",),
    "rdcheck": ("pairpatch",),
    "chartprices": ("exteriors",),
    "wordjets": ("sourcebits",),
    "outage": ("siteprices",),
    "readerfront": ("readers",),
    "redirect": ("fibrecost",),
    "compatible": ("centroid",),
    "filtering": ("centroid",),
    "refunds": ("centroid",),
    "axes": ("stock",),
    "interchange": ("stock",),
    "restore": ("spares",),
    "feedback": ("public", "rereads", "sourcebits", "circuits"),
}
ORDER = tuple(
    TopologicalSorter({k: REQUIRES.get(k, ()) for k in PANELS}).static_order()
)
if set(ORDER) != set(PANELS) or not REQUIRES.keys() <= set(PANELS):
    raise ValueError("A panel listed in the LIV dependency graph is missing")


def run(panel, times, inputs=ARCHIVE):
    if panel not in PANELS:
        raise ValueError(panel)
    module = import_module(".fiftyfour." + panel, package=__package__)
    return module.run(times, inputs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("panel", choices=PANELS)
    parser.add_argument(
        "--inputs",
        type=Path,
        default=ARCHIVE,
        help="read the prerequisite panels from this directory",
    )
    parser.add_argument("--seconds", type=Path)
    opt = parser.parse_args()
    times = {}
    start = perf_counter()
    report = run(opt.panel, times, opt.inputs)
    times["total"] = perf_counter() - start
    print(render(report))
    if opt.seconds:
        opt.seconds.write_text(report_json(times) + "\n")


if __name__ == "__main__":
    main()
