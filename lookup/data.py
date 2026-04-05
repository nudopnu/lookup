from pathlib import Path
import sys
import logging
import html
import csv
import pickle


logger = logging.getLogger(__name__)
CACHE = "data/entries.pkl"


def _proxy(skip_lines = 0, limit=None):
    i = 0
    import_file = Path.home() / Path("lookup/cnnmbkccks-1439324973-79uee6.txt")
    if not import_file.exists():
        logger.error(f"Missing import file: {import_file.absolute()}")
        sys.exit()

    with import_file.open("r", encoding="utf8") as f:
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
    for entry in reader:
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