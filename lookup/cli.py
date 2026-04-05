import sys
import textwrap
import shutil
import itertools

from lookup import data
from lookup.search import Search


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


def clear():
    # simple terminal clear
    print("\033[H\033[J", end="")


def run():
    entries = data.load_entries()
    query = ""
    s = Search(entries)

    while True:
        clear()
        print(f"Search: {query}")

        max_ger_len, results = s.search(query)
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
