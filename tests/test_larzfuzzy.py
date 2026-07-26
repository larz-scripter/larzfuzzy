"""larzfuzzy test suite — pure stdlib unittest, zero dependencies."""

import unittest

from larzfuzzy import (
    extract,
    extract_one,
    jaro_winkler,
    levenshtein,
    partial_ratio,
    ratio,
    token_sort_ratio,
)


class TestLevenshtein(unittest.TestCase):
    def test_known(self):
        self.assertEqual(levenshtein("kitten", "sitting"), 3)
        self.assertEqual(levenshtein("flaw", "lawn"), 2)
        self.assertEqual(levenshtein("", "abc"), 3)
        self.assertEqual(levenshtein("same", "same"), 0)


class TestRatio(unittest.TestCase):
    def test_identical(self):
        self.assertEqual(ratio("hello", "hello"), 100)

    def test_similar(self):
        self.assertGreater(ratio("apple", "aple"), 80)

    def test_different(self):
        self.assertLess(ratio("apple", "xyzzy"), 40)

    def test_partial(self):
        self.assertEqual(partial_ratio("york", "new york city"), 100)

    def test_token_sort(self):
        self.assertEqual(token_sort_ratio("new york", "york new"), 100)


class TestJaroWinkler(unittest.TestCase):
    def test_known(self):
        # classic example
        self.assertAlmostEqual(jaro_winkler("MARTHA", "MARHTA"), 0.961, places=2)
        self.assertAlmostEqual(jaro_winkler("DWAYNE", "DUANE"), 0.84, places=1)

    def test_identical(self):
        self.assertEqual(jaro_winkler("abc", "abc"), 1.0)

    def test_prefix_boost(self):
        self.assertGreater(jaro_winkler("prefix", "prefiy"),
                           jaro_winkler("xrefix", "yrefiy"))


class TestExtract(unittest.TestCase):
    def test_extract_one(self):
        choice, score = extract_one("new yrok", ["New York", "New Jersey", "Newark"])
        self.assertEqual(choice, "New York")
        self.assertGreater(score, 70)

    def test_extract_ranked(self):
        results = extract("aple", ["apple", "maple", "grape", "car"], limit=2)
        self.assertEqual(len(results), 2)
        self.assertEqual(results[0][0], "apple")

    def test_extract_empty(self):
        self.assertIsNone(extract_one("x", []))

    def test_custom_scorer(self):
        c, s = extract_one("marhta", ["martha", "other"], scorer=lambda a, b:
                           int(jaro_winkler(a, b) * 100))
        self.assertEqual(c, "martha")


if __name__ == "__main__":
    unittest.main()
