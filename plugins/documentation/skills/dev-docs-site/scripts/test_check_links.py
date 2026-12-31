import tempfile
import unittest
from pathlib import Path

from check_links import check_site, classify

BASE = "https://owner.github.io/repo/"


def run(pages: dict[str, str]):
    with tempfile.TemporaryDirectory() as folder:
        for name, body in pages.items():
            Path(folder, name).write_text(body, encoding="utf-8")
        return check_site(Path(folder), BASE)


class LinkCheckTest(unittest.TestCase):
    def test_valid_navigation_under_publication_path(self):
        broken, external, checked = run({
            "index.html": '<a href="usage.html#g%C3%A9rer">a</a><a href="/repo/usage.html">b</a>'
                          f'<a href="{BASE}usage.html">c</a><a href="#">d</a><a href="https://example.com/x#y">e</a>',
            "usage.html": '<section id="gérer"></section><a href="index.html">home</a>',
        })
        self.assertEqual(broken, [])
        self.assertEqual(list(external), ["https://example.com/x"])
        self.assertEqual(checked, 5)

    def test_missing_page_anchor_and_path(self):
        broken, _, _ = run({
            "index.html": '<a href="missing.html">a</a><a href="usage.html#nope">b</a>'
                          '<a href="/usage.html">c</a><a href="Usage.html">d</a>',
            "usage.html": "<h2 id='yes'></h2>",
        })
        self.assertEqual(len(broken), 4, broken)
        for expected in ("'missing.html' points to a missing page", "missing anchor in usage.html",
                         "'/usage.html' leaves the publication path", "'Usage.html' points to a missing page"):
            self.assertTrue(any(expected in line for line in broken), expected)

    def test_external_classification(self):
        def status(code):
            return lambda url, timeout: code

        def offline(url, timeout):
            raise OSError("blocked")

        url = "https://example.com/x"
        self.assertEqual(classify(url, [], 1, status(404))[0], "broken")
        self.assertEqual(classify(url, ["https://Example.com/"], 1, status(404))[0], "inconclusive")
        self.assertEqual(classify("https://github.com/o/r/settings/pages", [], 1, status(404))[0], "inconclusive")
        self.assertEqual(classify(url, [], 1, status(403))[0], "inconclusive")
        self.assertEqual(classify(url, [], 1, offline)[0], "inconclusive")

    def test_invalid_url_is_reported(self):
        broken, _, _ = run({"index.html": '<a href="http://[your-host]/">a</a>'})
        self.assertEqual(len(broken), 1, broken)


if __name__ == "__main__":
    unittest.main()
