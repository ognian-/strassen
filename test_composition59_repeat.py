"""Cross-check the LIX receipt, driver interfaces and three handoffs."""

import ast
import re
import unittest
from urllib.parse import unquote, urlsplit

from composition import campaign59 as campaign
from composition import frontier
from composition.fiftynine import _repeat

ROOT = frontier.ROOT
REPORT = ROOT / "campaign59.md"
NEXT = ROOT / "campaign60_plan.md"
SCOPE = ROOT / "campaign59_plan.md"
INDEX = ROOT / "campaign59_index.md"


class CampaignHandoff(unittest.TestCase):
    def test_inventory(self):
        data = _repeat.check()
        for collection in ("a", "b"):
            self.assertEqual(data[collection]["missing"], [])
            self.assertEqual(data[collection]["staged"], [])
            self.assertEqual(data[collection]["matched"], list(campaign.PANELS))

    def test_driver_contract(self):
        # Check the calling convention without importing every solver.
        for name in campaign.ORDER:
            path = ROOT / "fiftynine" / (name + ".py")
            with self.subTest(panel=name):
                f = next(
                    child
                    for child in ast.parse(path.read_bytes()).body
                    if isinstance(child, ast.FunctionDef) and child.name == "run"
                )
                args = f.args.posonlyargs + f.args.args
                self.assertEqual([a.arg for a in args[:2]], ["times", "inputs"])
                self.assertLessEqual(len(args) - len(f.args.defaults), 2)
                self.assertNotIn(None, f.args.kw_defaults)

    def test_study_index(self):
        chapters = set(ROOT.glob("campaign59_*.md")) - {INDEX, SCOPE}
        names = re.findall(
            r"^- .*?\]\((campaign59_.*?\.md)\)$", INDEX.read_text(), re.MULTILINE
        )
        self.assertCountEqual(names, [p.name for p in chapters])

    def test_frontier(self):
        planned = frontier.identifiers(SCOPE)
        self.assertEqual(len(planned), 57)
        self.assertEqual(frontier.identifiers(REPORT), planned)
        self.assertEqual(frontier.identifiers(NEXT), planned | {"irreducibility"})
        frontier.check_disclosure(REPORT)

    def test_outcomes_are_results_with_evidence(self):
        chapters = (
            "observations",
            "calibrations",
            "choices",
            "rightsets",
            "movement",
            "horizons",
        )
        outcomes = {}
        for chapter in chapters:
            path = ROOT / f"campaign59_{chapter}.md"
            for line in path.read_text().split("## Next", 1)[0].splitlines():
                if match := frontier.ROW.fullmatch(line):
                    name, result, _ = match.groups()
                    self.assertNotIn(name, outcomes)
                    outcomes[name] = result
        self.assertEqual(set(outcomes), frontier.identifiers(SCOPE))
        for line in REPORT.read_text().splitlines():
            if match := frontier.ROW.fullmatch(line):
                name, result, references = match.groups()
                self.assertEqual(result, outcomes[name], name)
                self.assertIn("](", references, name)

    def test_local_references(self):
        for doc in (
            REPORT,
            SCOPE,
            NEXT,
            INDEX,
            ROOT / "fiftynine/protocol.md",
            *sorted(ROOT.glob("campaign59_*.md")),
            *sorted((ROOT / "fiftynine").glob("*.md")),
            *sorted((ROOT / "context").rglob("*.md")),
        ):
            for link in re.findall(r"\]\(([^()\s]+)\)", doc.read_text()):
                url = urlsplit(link)
                if url.scheme or url.netloc or not url.path:
                    continue
                target = doc.parent / unquote(url.path)
                self.assertTrue(target.exists(), f"{doc.name} -> {link}")
