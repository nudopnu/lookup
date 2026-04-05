from core import data
from functools import cache
import sys
import textwrap
import shutil
import itertools

# --- Plattformabhängiges getch ---
if sys.platform.startswith("win"):
    import msvcrt
    def getch():
        return msvcrt.getwch()
else:
    import tty, termios
    def getch():
        fd = sys.stdin.fileno()
        old = termios.tcgetattr(fd)
        try:
            tty.setraw(fd)
            ch = sys.stdin.read(1)
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old)
        return ch

# --- Daten ---
entries = data.load_entries()

from collections import defaultdict

penalty = defaultdict(int)
penalty[""] = 3
penalty["verb"] = -2
penalty["noun"] = -1
penalty["ad"] = -1

@cache
def search(query, limit=10):
    if not query:
        return 0, []
    q = query.lower()
    matches = []
    max_ger_len = 20
    i = 0
    for key, entry in entries.items():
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
        
        score += penalty[entry["type"]]
        
        # Bei gleichem Score: kürzere Einträge bevorzugen
        matches.append((score, len(k), key, entry))

        i += 1
        max_ger_len = min(max(len(entry["ger"]), max_ger_len), 50)

        if i >= limit:
            break
    
    matches.sort(key=lambda x: (x[0], x[1]))
    return max_ger_len, [m[3] for m in matches[:limit]]

def clear():
    # simple terminal clear
    print("\033[H\033[J", end="")

def main():
    query = ""
    print("Echtzeit-Suche (ESC zum Beenden)\n")

    while True:
        clear()
        print(f"Suche: {query}")

        max_ger_len, results = search(query)
        term_width = shutil.get_terminal_size().columns
        eng_width = max(20, term_width - max_ger_len - 1)
        for r in results[:10]:
            ger_lines = textwrap.wrap(r['ger'], width=max_ger_len) or ['']
            eng_lines = textwrap.wrap(r['eng'], width=eng_width) or ['']
            first = True
            for g, e in itertools.zip_longest(ger_lines, eng_lines, fillvalue=''):
                if first:
                    print(f"- {g.ljust(max_ger_len)}- {e}")
                    first = False
                else:
                    print(f"  {g.ljust(max_ger_len)}  {e}")

        ch = getch()

        if ch == "\x1b":  # ESC
            break
        elif ch in ("\x7f", "\b"):  # Backspace
            query = query[:-1]
        elif ch == "\r":  # Enter ignorieren
            pass
        else:
            query += ch

if __name__ == "__main__":
    main()