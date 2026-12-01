"""Tests for utm_tag. Run: python3 -m unittest discover -s tests"""

import contextlib
import io
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utm_tag import main, slug, tag, tag_text  # noqa: E402

D = ["example.com"]


class TagTest(unittest.TestCase):
    def test_tags_our_link(self):
        self.assertEqual(
            tag("https://example.com/customers", D, "linkedin", "social",
                "Daily 2026-11-01"),
            "https://example.com/customers?utm_source=linkedin&utm_medium="
            "social&utm_campaign=daily-2026-11-01")

    def test_root_gets_a_slash_and_https(self):
        self.assertTrue(tag("http://example.com", D, "x", "social", "a")
                        .startswith("https://example.com/?utm_source=x"))

    def test_www_counts_as_ours(self):
        self.assertIn("utm_source", tag("https://www.example.com/a", D, "x",
                                        "social", "a"))

    def test_subdomain_lookalike_is_not_ours(self):
        url = "https://example.com.evil.test/a"
        self.assertEqual(tag(url, D, "x", "social", "a"), url)

    def test_rewrite_legacy_host(self):
        out = tag("http://www.example.in/blog/x", D, "email", "email", "b",
                  rewrite={"example.in": "example.com"})
        self.assertTrue(out.startswith("https://example.com/blog/x?"))

    def test_keeps_query_and_fragment(self):
        out = tag("https://example.com/talk?request=crm#form", D, "email",
                  "email", "c", "cta-2")
        self.assertEqual(out, "https://example.com/talk?request=crm&utm_source="
                         "email&utm_medium=email&utm_campaign=c&utm_content="
                         "cta-2#form")

    def test_leaves_tagged_and_foreign_links(self):
        self.assertEqual(tag("https://example.com/?utm_source=x", D,
                             "linkedin", "social", "d"),
                         "https://example.com/?utm_source=x")
        self.assertEqual(tag("https://other.test/a", D, "linkedin", "social",
                             "d"), "https://other.test/a")

    def test_empty_value_rejected(self):
        with self.assertRaises(ValueError):
            tag("https://example.com/", D, "  ", "social", "d")

    def test_slug(self):
        self.assertEqual(slug(" Launch Day #2 "), "launch-day-2")


class TextTest(unittest.TestCase):
    def test_tags_urls_keeps_bare_and_punctuation(self):
        body = ("Read https://example.com/customers/a. Or visit example.com, "
                "or https://other.test.")
        out = tag_text(body, D, "linkedin", "social", "e")
        self.assertIn("https://example.com/customers/a?utm_source=linkedin&"
                      "utm_medium=social&utm_campaign=e.", out)
        self.assertIn("Or visit example.com,", out)
        self.assertIn("https://other.test.", out)

    def test_lookalike_host_in_text_untouched(self):
        body = "see https://example.com.evil.test/x now"
        self.assertEqual(tag_text(body, D, "x", "social", "f"), body)

    def test_idempotent(self):
        once = tag_text("https://example.com/a", D, "x", "social", "f")
        self.assertEqual(tag_text(once, D, "linkedin", "social", "g"), once)

    def test_cli_text(self):
        out = io.StringIO()
        sys.stdin = io.StringIO("Go to https://example.com/pricing!\n")
        try:
            with contextlib.redirect_stdout(out):
                main(["text", "--domain", "example.com", "--source", "email",
                      "--medium", "email", "--campaign", "Oct"])
        finally:
            sys.stdin = sys.__stdin__
        self.assertEqual(out.getvalue(), "Go to https://example.com/pricing?"
                         "utm_source=email&utm_medium=email&utm_campaign=oct!\n")


if __name__ == "__main__":
    unittest.main()
