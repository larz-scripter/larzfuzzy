"""larzfuzzy — fuzzy string matching in pure Python. Zero dependencies.

Edit distance, a 0-100 similarity ratio, Jaro-Winkler, and best-match extraction
from a list of choices — the fuzzywuzzy/thefuzz surface, standard library only.

    from larzfuzzy import ratio, extract_one, jaro_winkler
    ratio("apple", "aple")                                  # 89
    extract_one("new yrok", ["New York", "Newark"])         # ('New York', 88)

Part of the Larz stack — https://github.com/larz-scripter/larzfuzzy
"""

from .fuzzy import (
    extract,
    extract_one,
    jaro,
    jaro_winkler,
    levenshtein,
    partial_ratio,
    ratio,
    token_sort_ratio,
)

__version__ = "0.1.0"
__all__ = ["ratio", "partial_ratio", "token_sort_ratio", "levenshtein", "jaro",
           "jaro_winkler", "extract", "extract_one", "__version__"]
