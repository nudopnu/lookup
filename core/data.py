from pathlib import Path
import html
import csv
import pickle

CACHE = "data/entries.pkl"

def _proxy(skip_lines = 0, limit=None):
    i = 0
    with open("data/cnnmbkccks-1439324973-79uee6.txt", "r", encoding="utf8") as f:
        for _ in range(skip_lines):
            next(f)
        for line in f:
            yield html.unescape(line)
            i += 1
            if limit is not None and i == limit:
                break


def _load_from_csv(limit=None):
    file = _proxy(skip_lines=9, limit=limit)
    reader = csv.DictReader(file, delimiter='\t',fieldnames=["ger", "eng", "type", "info"])
    entries = {}
    for idx, entry in enumerate(reader):
        eng = entry["eng"]
        entries[eng] = entry
    return entries


def load_entries():
    if Path(CACHE).exists():
        with open(CACHE, "rb") as f:
            return pickle.load(f)
    
    # Erster Lauf: CSV parsen und cachen
    entries = _load_from_csv()
    with open(CACHE, "wb") as f:
        pickle.dump(entries, f)
    return entries