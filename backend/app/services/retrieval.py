"""
Knowledge-base search (BM25), pure Python - no paid embeddings needed.

BM25 scores an article higher when it contains the question's words, especially
rare words (like "Class M") and especially in the title. The top articles are
given to the AI as its ONLY allowed context (retrieval-augmented generation).
"""
import math
import re
from collections import Counter

STOPWORDS = set(
    "a an the and or of to in on for is are be can do does i my we our you your it this that with as at by from "
    "how what when where who which should need needs must will if not have has their they he she them there any "
    "about into than then so me us was were am get getting got like also just want know tell please would could".split()
)

# Map common phrasings to the words used in the articles.
SYNONYMS = {
    "permit": ["work"], "classm": ["permit"], "classr": ["eac"], "pin": ["pin", "kra"], "tax": ["tax", "paye"],
    "salary": ["salary", "pay", "payroll"], "pension": ["nssf"], "health": ["shif", "sha"], "nhif": ["shif", "sha"],
    "mpesa": ["mobile", "money", "sim"], "bank": ["bank", "account"], "id": ["refugee", "id"],
    "asylum": ["asylum", "seeker"], "contract": ["contract", "written"], "degree": ["qualifications", "recognition"],
    "nurse": ["regulated", "licence"], "doctor": ["regulated", "licence"], "court": ["court", "ruling"],
    "kakuma": ["designated", "movement"], "dadaab": ["designated", "movement"], "travel": ["movement"],
    "burundi": ["eac", "classr"], "rwanda": ["eac"], "uganda": ["eac"], "tanzania": ["eac"], "drc": ["eac"],
    "somalia": ["eac"], "sudan": ["eac"], "congo": ["eac"], "housing": ["housing", "levy"], "privacy": ["data", "protection"],
}


def tokenize(text: str) -> list[str]:
    words = re.findall(r"[a-z0-9]+", text.lower().replace("class m", "classm").replace("class r", "classr").replace("m-pesa", "mpesa"))
    out = []
    for w in words:
        if w in STOPWORDS or len(w) < 2:
            continue
        w = re.sub(r"(ing|es|s)$", "", w) if len(w) > 4 else w  # light stemming
        out.append(w)
    return out


def _expand(tokens: list[str]) -> list[str]:
    expanded = list(tokens)
    for t in tokens:
        expanded += [re.sub(r"(ing|es|s)$", "", s) if len(s) > 4 else s for s in SYNONYMS.get(t, [])]
    return expanded


class KBIndex:
    def __init__(self, articles: list[dict], k1: float = 1.4, b: float = 0.75):
        self.articles = articles
        self.k1, self.b = k1, b
        # Title words count three times: a match in the title is a strong signal.
        self.docs = [
            Counter(tokenize(a["title"]) * 3 + tokenize(a.get("summary", "")) * 2 + tokenize(a["body"]) + tokenize(a.get("category", "")))
            for a in articles
        ]
        self.lengths = [sum(d.values()) for d in self.docs]
        self.avg_len = (sum(self.lengths) / len(self.lengths)) if self.lengths else 1
        n = len(self.docs)
        df = Counter(term for d in self.docs for term in d)
        self.idf = {t: math.log(1 + (n - f + 0.5) / (f + 0.5)) for t, f in df.items()}

    def search(self, query: str, top_k: int = 3, min_score: float = 0.5) -> list[tuple[dict, float]]:
        terms = _expand(tokenize(query))
        if not terms:
            return []
        scored = []
        for article, doc, length in zip(self.articles, self.docs, self.lengths):
            score = 0.0
            for t in set(terms):
                tf = doc.get(t, 0)
                if tf:
                    score += self.idf[t] * tf * (self.k1 + 1) / (tf + self.k1 * (1 - self.b + self.b * length / self.avg_len))
            if score >= min_score:
                scored.append((article, round(score, 3)))
        scored.sort(key=lambda x: -x[1])
        return scored[:top_k]
