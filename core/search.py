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
        max_ger_len = 20
        i = 0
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
            
            # Bei gleichem Score: kürzere Einträge bevorzugen
            matches.append((score, len(k), key, entry))

            i += 1
            max_ger_len = min(max(len(entry["ger"]), max_ger_len), 50)

            if i >= limit:
                break
        
        matches.sort(key=lambda x: (x[0], x[1]))
        return max_ger_len, [m[3] for m in matches[:limit]]