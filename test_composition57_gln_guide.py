from unittest import TestCase

from composition.lvii_pilot.gln import guide


class TestGuide(TestCase):
    def test_published(self):
        old = guide.PAGE.read_text()
        self.assertEqual(guide.render(old), old)

    def test_relations(self):
        data = guide.package()
        studies = {v["id"]: v for v in data["study"]}
        self.assertEqual(len(studies), 15)
        self.assertEqual(data["crystal"]["projection_changed"]["4"], 256)
        self.assertEqual(data["crystal"]["intersection_changed"]["8"], 16)
        for t in data["claim"]:
            for link in t["studies"]:
                self.assertIn(int(t["id"]), studies[link]["claims"])
        for t in data["line"]:
            self.assertTrue(t["studies"])
            for link in t["studies"]:
                self.assertIn(t["id"], studies[link]["lines"])

    def test_text_safety(self):
        with self.assertRaises(AssertionError):
            guide.inline("[link](javascript:bad)")
        with self.assertRaises(AssertionError):
            guide.inline("[link](no-such-source.md)")
        self.assertEqual(guide.inline("<x> $t^2$"), "&lt;x&gt; <i>t²</i>")
