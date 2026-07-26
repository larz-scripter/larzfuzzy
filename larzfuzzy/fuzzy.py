"""Fuzzy string matching — distance, similarity, and best-match extraction.

Compare strings that aren't exactly equal: edit distance, a 0-100 similarity
ratio, Jaro-Winkler (great for names), and — most useful — pick the best match
for a query from a list of choices. Pure standard library, no C extension.

    from larzfuzzy import ratio, extract_one

    ratio("apple", "aple")                 # 89
    extract_one("new yrok", ["New York", "New Jersey", "Newark"])
    # ('New York', 88)
"""

import difflib
import re


def levenshtein(a, b):
    """Edit distance: the number of insert/delete/substitute operations."""
    if a == b:
        return 0
    if not a:
        return len(b)
    if not b:
        return len(a)
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1,
                           prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def ratio(a, b):
    """Similarity as an integer 0-100 (100 == identical)."""
    return int(round(difflib.SequenceMatcher(None, a, b).ratio() * 100))


def partial_ratio(a, b):
    """Best ratio of the shorter string against any equal-length window of the
    longer — good when one string is contained in the other."""
    shorter, longer = (a, b) if len(a) <= len(b) else (b, a)
    if not shorter:
        return 100 if not longer else 0
    best = 0
    for i in range(len(longer) - len(shorter) + 1):
        best = max(best, ratio(shorter, longer[i:i + len(shorter)]))
    return best


def token_sort_ratio(a, b):
    """Ratio after sorting the whitespace tokens of each string — order-insensitive."""
    def norm(s):
        return " ".join(sorted(re.findall(r"\w+", s.lower())))
    return ratio(norm(a), norm(b))


def jaro(s1, s2):
    if s1 == s2:
        return 1.0
    l1, l2 = len(s1), len(s2)
    if l1 == 0 or l2 == 0:
        return 0.0
    max_dist = max(l1, l2) // 2 - 1
    m1 = [False] * l1
    m2 = [False] * l2
    matches = 0
    for i in range(l1):
        start = max(0, i - max_dist)
        end = min(i + max_dist + 1, l2)
        for j in range(start, end):
            if not m2[j] and s1[i] == s2[j]:
                m1[i] = m2[j] = True
                matches += 1
                break
    if matches == 0:
        return 0.0
    t = 0
    k = 0
    for i in range(l1):
        if not m1[i]:
            continue
        while not m2[k]:
            k += 1
        if s1[i] != s2[k]:
            t += 1
        k += 1
    t /= 2
    return (matches / l1 + matches / l2 + (matches - t) / matches) / 3


def jaro_winkler(s1, s2, prefix_weight=0.1):
    """Jaro-Winkler similarity 0.0-1.0 — boosts strings sharing a prefix (names,
    typos)."""
    j = jaro(s1, s2)
    prefix = 0
    for a, b in zip(s1, s2):
        if a != b:
            break
        prefix += 1
        if prefix == 4:
            break
    return j + prefix * prefix_weight * (1 - j)


def extract(query, choices, scorer=ratio, limit=5, processor=None):
    """Rank ``choices`` by similarity to ``query``; return up to ``limit`` as
    ``(choice, score)`` pairs, best first. By default both sides are lowercased
    before scoring (pass ``processor=lambda s: s`` for case-sensitive matching);
    the original choice string is returned."""
    if processor is None:
        processor = lambda s: s.lower()
    q = processor(query)
    scored = [(c, scorer(q, processor(c))) for c in choices]
    scored.sort(key=lambda cs: -cs[1])
    return scored[:limit] if limit else scored


def extract_one(query, choices, scorer=ratio, processor=None):
    """The single best ``(choice, score)`` match, or ``None`` for no choices."""
    results = extract(query, choices, scorer=scorer, limit=1, processor=processor)
    return results[0] if results else None
