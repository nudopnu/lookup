from functools import cache
from collections import defaultdict


class Search:

    def __init__(self, entries: dict[str, dict]):
        self.penalty = defaultdict(int)
        self.penalty[""] = 3
        self.penalty["verb"] = -2
        self.penalty["noun"] = -1
        self.penalty["ad"] = -1
        self.entries = entries

    @cache
    def search(self, query: str, limit=10):
        if not query:
            return 0, []
        q = query.lower()
        matches = []
        for key, entry in self.entries.items():
            k = key.lower()
            if q not in k:
                continue

            # Scoring: niedrigere Zahl = besser
            if k == q:
                score = 0            # exakter Treffer
            elif k.startswith(q):
                score = 1            # "encompass..."
            elif (" " + q) in k:
                score = 2            # "to encompass"  (Wortanfang)
            else:
                score = 3            # irgendwo drin

            score += self.penalty[entry["type"]]

            # Excess length: how many characters beyond the query
            # Shorter matches (closer to query length) rank higher within same score
            excess = len(k) - len(q)
            matches.append((score, excess, key, entry))

        matches.sort(key=lambda x: (x[0], x[1]))
        top = matches[:limit]
        max_ger_len = 20
        for m in top:
            max_ger_len = min(max(len(m[3]["ger"]), max_ger_len), 50)
        return max_ger_len, [m[3] for m in top]