"""Compare two documents passage by passage.

Pairing uses cosine similarity of word counts (a mechanical measure). Differences within a matched pair are
shown with difflib so a person can read exactly what changed. The software does NOT judge what a change means.
"""
import difflib
import math
from collections import Counter

from .search import tokenize

MATCH_THRESHOLD = 0.5


def _cos(a, b):
    num = sum(a[t] * b.get(t, 0) for t in a)
    den = math.sqrt(sum(v * v for v in a.values())) * math.sqrt(sum(v * v for v in b.values()))
    return num / den if den else 0.0


def compare(old, new, threshold=MATCH_THRESHOLD):
    """Returns dict with lists: unchanged, changed, removed, added. Each item keeps the Passage objects."""
    vo = [Counter(tokenize(p.text)) for p in old]
    vn = [Counter(tokenize(p.text)) for p in new]
    pairs = sorted(((_cos(a, b), i, j) for i, a in enumerate(vo) for j, b in enumerate(vn)), reverse=True)
    used_o, used_n, matched = set(), set(), []
    for sim, i, j in pairs:
        if sim < threshold:
            break
        if i in used_o or j in used_n:
            continue
        used_o.add(i), used_n.add(j)
        matched.append((sim, old[i], new[j]))
    out = {"unchanged": [], "changed": [], "removed": [], "added": []}
    for sim, o, n in matched:
        if o.text == n.text:
            out["unchanged"].append((sim, o, n))
        else:
            out["changed"].append((sim, o, n, word_diff(o.text, n.text)))
    out["removed"] = [p for i, p in enumerate(old) if i not in used_o]
    out["added"] = [p for j, p in enumerate(new) if j not in used_n]
    return out


def word_diff(a, b):
    """List of (op, text) with op in {'same','del','ins'}."""
    sm = difflib.SequenceMatcher(None, a.split(), b.split(), autojunk=False)
    res = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            res.append(("same", " ".join(a.split()[i1:i2])))
        else:
            if i2 > i1:
                res.append(("del", " ".join(a.split()[i1:i2])))
            if j2 > j1:
                res.append(("ins", " ".join(b.split()[j1:j2])))
    return res
