"""LX double-run evidence, experiment interfaces and handoffs."""

import ast
import re
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.parse import unquote, urlsplit

from composition import campaign60 as campaign
from composition import frontier
from composition.sixty import _receipt

ROOT = frontier.ROOT
REPORT = ROOT / "campaign60.md"
NEXT = ROOT / "campaign61_plan.md"
SCOPE = ROOT / "campaign60_plan.md"
INDEX = ROOT / "campaign60_index.md"


class Replays(unittest.TestCase):
    def test_inventory(self):
        names = campaign.tables()
        self.assertEqual(campaign.verify(), len(names))
        self.assertNotIn("cuts_witness", names)
        self.assertIn("cuts", names)
        self.assertIn("clients", names)
        self.assertEqual(set(campaign.inventory()), {"a", "b", "sha256", "inputs"})

    def test_commands(self):
        flags = {}
        for name in campaign.tables():
            with self.subTest(table=name):
                jobs = campaign.invocation(name, ROOT, ROOT, ROOT)
                cmd = jobs[-1]
                module = cmd[3].removeprefix("composition.sixty.")
                self.assertEqual(cmd[-2:], ["--out", str(ROOT / (name + ".json"))])
                if module not in flags:
                    tree = ast.parse((campaign.PACKAGE / (module + ".py")).read_bytes())
                    flags[module] = {}
                    # Several panels share the parser and serializer. Trace
                    # only a local helper actually called from this module.
                    calls = {
                        node.func.id
                        for node in ast.walk(tree)
                        if isinstance(node, ast.Call)
                        and isinstance(node.func, ast.Name)
                    }
                    for imp in list(ast.walk(tree)):
                        if not isinstance(imp, ast.ImportFrom) or imp.level != 1:
                            continue
                        for helper in imp.names:
                            if helper.name not in {"emit", "publish", "save"}:
                                continue
                            if (helper.asname or helper.name) not in calls:
                                continue
                            source = campaign.PACKAGE / (imp.module + ".py")
                            tree.body.extend(
                                n
                                for n in ast.parse(source.read_bytes()).body
                                if isinstance(n, ast.FunctionDef)
                                and n.name == helper.name
                            )
                    for call in ast.walk(tree):
                        if (
                            isinstance(call, ast.Call)
                            and getattr(call.func, "attr", "") == "add_argument"
                            and call.args
                        ):
                            options = {kw.arg: kw.value for kw in call.keywords}
                            required = getattr(options.get("required"), "value", False)
                            flag = getattr(call.args[0], "value", None)
                            if flag:
                                flags[module][flag] = required
                required = {k for k, v in flags[module].items() if v}
                passed = {f for f in cmd if f.startswith("--")}
                self.assertLessEqual(required, passed, name)
                self.assertLessEqual(passed, set(flags[module]), name)
                if len(jobs) == 2:
                    self.assertTrue(Path(jobs[0][-3]).is_file())
                    self.assertEqual(cmd[cmd.index("--bin") + 1], jobs[0][-1])
                if module in ("observations", "horizons"):
                    self.assertTrue((campaign.PACKAGE / (name + ".py")).is_file())

    def test_isolation(self):
        with tempfile.TemporaryDirectory() as t:
            out = Path(t)
            with self.assertRaises(ValueError):
                campaign.invocation("clients", out, out, None)
            for name in ("../cuts", "cuts_witness", "unknown"):
                with self.assertRaises(ValueError):
                    campaign.reproduce([name], out)
            with self.assertRaises(ValueError):
                _receipt.build(out, out)
            dest = out / "cuts.json"
            dest.write_text("unchanged")
            with self.assertRaises(FileExistsError):
                campaign.reproduce(["cuts"], out)
            self.assertEqual(dest.read_text(), "unchanged")

    def test_receipt_rejects_repeated_file(self):
        with tempfile.TemporaryDirectory() as t:
            a, b, c = (Path(t) / s for s in "abc")
            for d in (a, b, c):
                d.mkdir()
            (a / "cuts.json").write_text("{}")
            (b / "cuts.json").hardlink_to(a / "cuts.json")
            (c / "cuts_witness.json").write_text("{}")
            (c / "cuts.json").write_text("{}")
            with patch.object(_receipt, "ARCHIVE", c):
                with self.assertRaisesRegex(ValueError, "one copy"):
                    _receipt.build(a, b)
                (b / "cuts.json").unlink()
                (b / "cuts.json").hardlink_to(c / "cuts.json")
                with self.assertRaisesRegex(ValueError, "reuses the archive"):
                    _receipt.build(a, b)
                (b / "cuts.json").unlink()
                (b / "cuts.json").write_text("[]")
                with self.assertRaisesRegex(ValueError, "mismatch"):
                    _receipt.build(a, b)


class Handoff(unittest.TestCase):
    def test_index(self):
        chapters = set(ROOT.glob("campaign60_*.md")) - {INDEX, SCOPE}
        found = re.findall(
            r"^- .*?\]\((campaign60_.*?\.md)\)$", INDEX.read_text(), re.MULTILINE
        )
        self.assertCountEqual([p.name for p in chapters], found)

    def test_registers(self):
        ids = frontier.identifiers(SCOPE)
        self.assertEqual(len(ids), 58)
        self.assertIn("irreducibility", ids)
        for doc in (REPORT, NEXT):
            self.assertEqual(frontier.identifiers(doc), ids)
        for line in REPORT.read_text().splitlines():
            if (m := frontier.ROW.fullmatch(line)) and m[1] in ids:
                self.assertIn("](", m[3])

    def test_references(self):
        for doc in [
            REPORT,
            SCOPE,
            NEXT,
            INDEX,
            *ROOT.glob("campaign60_*.md"),
            *campaign.PACKAGE.glob("*.md"),
            *(ROOT / "context").rglob("*.md"),
        ]:
            for link in re.findall(r"\]\(([^()\s]+)\)", doc.read_text()):
                url = urlsplit(link)
                if url.scheme or url.netloc or not url.path:
                    continue
                target = doc.parent / unquote(url.path)
                self.assertTrue(target.exists(), f"{doc.name} -> {link}")
