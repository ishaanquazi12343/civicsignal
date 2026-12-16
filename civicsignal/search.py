"""Keyword search with BM25 ranking. Every hit carries its source reference and the exact passage text."""
import math
import re
from collections import Counter

STOP = set("a an and are as at be but by for if in into is it no not of on or such that the their then there these they this to was will with".split())


def tokenize(text):
    return [t for t in re.findall(r"[a-z0-9]+", text.lower()) if t not in STOP]


class Index:
    def __init__(self, passages, k1=1.5, b=0.75):
        self.passages, self.k1, self.b = passages, k1, b
        self.tf = [Counter(tokenize(p.text)) for p in passages]
        self.len = [sum(c.values()) for c in self.tf]
        self.avg = sum(self.len) / max(1, len(self.len))
        df = Counter(t for c in self.tf for t in c)
        n = len(passages)
        self.idf = {t: math.log(1 + (n - d + 0.5) / (d + 0.5)) for t, d in df.items()}

    def search(self, query, top=5):
        q = tokenize(query)
        scored = []
        for i, c in enumerate(self.tf):
            s = 0.0
            for t in q:
                if t in c:
                    f = c[t]
                    s += self.idf[t] * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * self.len[i] / self.avg))
            if s > 0:
                scored.append((s, self.passages[i]))
        scored.sort(key=lambda x: -x[0])
        return scored[:top]


def highlight(text, query):
    terms = set(tokenize(query))
    return re.sub(r"[A-Za-z0-9]+", lambda m: f"**{m.group(0)}**" if m.group(0).lower() in terms else m.group(0), text)
