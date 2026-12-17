"""Sudoku Grove | Python 3 desktop and terminal game. Keep engine.py in the same directory.

Start in a terminal with
    python SudokuGrove.py
    python SudokuGrove.py --terminal
    python SudokuGrove.py g1-e-1gr

A shared game URL also works in place of the short code. The desktop version
uses tkinter. The terminal version works on machines without a display.
No pip packages, network requests or accounts are needed.
"""
from random import randrange
import argparse
import re
from time import monotonic

from engine import hint, new_game, play, related, undo

SITE = "https://sudoku-grove-play.umberbraid17.chatgpt.site/"
LEVELS = ("Easy", "Medium", "Hard")


def puzzle_link(game):
    number = game["seed"]
    text = ""
    while number:
        number, rem = divmod(number, 36)
        text = "0123456789abcdefghijklmnopqrstuvwxyz"[rem] + text
    return SITE + "#g1-" + "emh"[game["level"]] + "-" + text


def parse_puzzle(value):
    token = value.strip().lower().split("#")[-1]
    match = re.fullmatch(r"g1-([emh])-([0-9a-z]{1,7})", token)
    if match and 0 < int(match[2], 36) < 2147483647:
        return "emh".index(match[1]), int(match[2], 36)
    raise ValueError("Paste a Sudoku Grove link or a code such as g1-e-1gr.")


def other_game(level):
    return new_game(level, randrange(1, 2147483647))


def clock(seconds):
    m, s = divmod(int(seconds), 60)
    return f"{m:02d}:{s:02d}"


def terminal(g):
    print("Sudoku Grove    |    Play offline or share the puzzle with friends")
    print("Use 1 to 9 once in each row, column and 3 x 3 box.")
    print("Enter row, column, digit (5 5 9). Use 0 to erase.")
    print("Other commands: hint, undo, restart, easy, medium, hard, link, quit")
    start = monotonic()
    while True:
        print("\n     1 2 3   4 5 6   7 8 9")
        for row in range(9):
            if row % 3 == 0:
                print("   +-------+-------+-------+")
            digits = []
            for i in range(row * 9, row * 9 + 9):
                v = g["cells"][i]
                digits.append("." if not v else str(v) if g["answer"][i] == v else "!")
            blocks = [" ".join(digits[j:j+3]) for j in (0, 3, 6)]
            print(f" {row+1} | " + " | ".join(blocks) + " |")
        print("   +-------+-------+-------+")
        print(LEVELS[g["level"]], clock(monotonic() - start),
              "  Mistakes", g["mistakes"], "  Hints", g["hints"])
        if g["won"]:
            print("Puzzle solved!", puzzle_link(g))
            return
        try:
            cmd = input("Move > ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            return
        if cmd in ("q", "quit", "exit"):
            return
        if cmd == "link":
            print(puzzle_link(g))
        elif cmd == "hint":
            hint(g)
        elif cmd == "undo":
            undo(g)
        elif cmd == "restart":
            g = new_game(g["level"], g["seed"])
            start = monotonic()
        elif cmd.title() in LEVELS:
            g = other_game(LEVELS.index(cmd.title()))
            start = monotonic()
        elif re.fullmatch(r"[1-9]\s*[1-9]\s*[0-9]", cmd):
            r, c, d = map(int, "".join(cmd.split()))
            result = play(g, (r - 1) * 9 + c - 1, d, False)
            if result == "given":
                print("This is a fixed clue.")
            if result == "mistake":
                print("Incorrect. Choose another number for the square marked !")
        else:
            print("Try 5 5 9, hint, undo, restart, easy, medium, hard, link or quit.")


class Desktop:
    """A native desktop view over the same Python rules as the online edition."""
    paper = "#fffdf4"
    ink = "#193f31"
    green = "#24744d"
    sage = "#dfefdb"

    def __init__(self, root, game):
        self.root = root
        root.title("Sudoku Grove")
        root.configure(bg=self.paper)
        root.resizable(False, False)
        self.side = max(30, min(56, (root.winfo_screenheight() - 220) // 9,
                               (root.winfo_screenwidth() - 330) // 9))
        tk.Label(root, text="Sudoku Grove", anchor="w", bg=self.paper, fg=self.ink,
                 font=("Georgia", 24, "bold")).grid(row=0, column=0, sticky="w", padx=20, pady=14)
        self.stats = tk.Label(root, bg=self.paper, fg=self.ink, font=("Arial", 12, "bold"))
        self.stats.grid(row=0, column=1)
        size = 9 * self.side + 4
        self.canvas = tk.Canvas(root, width=size, height=size, bg="white", highlightthickness=0)
        self.canvas.grid(row=1, column=0, padx=(20, 10))
        self.canvas.bind("<Button-1>", self.click)
        panel = tk.Frame(root, bg=self.paper)
        panel.grid(row=1, column=1, padx=(0, 15), sticky="ns")
        for row in range(8):
            panel.rowconfigure(row, weight=1)
        for col in range(3):
            panel.columnconfigure(col, weight=1, minsize=77, uniform="key")
        def button(label, row, col, command, columns=1, large=False):
            b = tk.Button(panel, text=label, command=command, relief="flat", bd=0, cursor="hand2",
                          bg=self.sage, fg=self.ink, activebackground="#c5e5b9", padx=4, pady=2,
                          font=("Arial", 16 if large else 10, "bold"))
            b.grid(row=row, column=col, columnspan=columns, padx=3, pady=3, sticky="nsew")
            return b
        self.levels = [button(name, 0, i, lambda n=i: self.fresh(n)) for i, name in enumerate(LEVELS)]
        for i in range(9):
            button(str(i+1), 1+i//3, i%3, lambda d=i+1: self.enter(d), large=True)
        button("Undo", 4, 0, self.back)
        button("Erase", 4, 1, lambda: self.enter(0))
        self.pencil = button("Notes", 4, 2, self.notes)
        button("Hint", 5, 0, lambda: self.enter(0, True))
        button("Restart", 5, 1, self.restart)
        self.pause_button = button("Pause", 5, 2, self.pause)
        button("Copy link", 6, 0, self.copy)
        button("Open puzzle link", 6, 1, self.open_link, columns=2)
        button("New game", 7, 0, lambda: self.fresh(self.g["level"]), columns=3).configure(
            bg=self.green, fg="white", font=("Arial", 13, "bold"))
        self.message = tk.Label(root, bg=self.paper, fg=self.ink, font=("Arial", 11), pady=12)
        self.message.grid(row=2, column=0, columnspan=2)
        root.bind("<KeyPress>", self.key)
        self.install(game)
        self.tick()

    def install(self, game):
        self.g = game
        self.paused = self.writing = False
        self.start_time = monotonic()
        self.frozen = 0
        self.pause_button.configure(text="Pause")
        self.message.configure(text="Select a square, then enter 1–9. Use N for notes or H for a hint.")
        self.draw()

    def confirm(self):
        return (not self.g["history"] or self.g["won"] or
                messagebox.askyesno("Start over?", "Clear the current progress?"))

    def fresh(self, n):
        if self.confirm():
            self.install(other_game(n))

    def restart(self):
        if self.confirm():
            self.install(new_game(self.g["level"], self.g["seed"]))

    def copy(self):
        self.root.clipboard_clear()
        self.root.clipboard_append(puzzle_link(self.g))
        self.message.configure(text="Link copied. Friends can play this puzzle online.")

    def open_link(self):
        value = simpledialog.askstring("Open puzzle", "Paste a Sudoku Grove link or puzzle code.")
        if not value:
            return
        try:
            spec = parse_puzzle(value)
        except ValueError as err:
            messagebox.showerror("Invalid puzzle", str(err))
            return
        if self.confirm():
            self.install(new_game(*spec))

    def pause(self):
        if self.g["won"]:
            return
        if self.paused:
            self.start_time = monotonic() - self.frozen
        else:
            self.frozen = monotonic() - self.start_time
        self.paused = not self.paused
        self.pause_button.configure(text="Resume" if self.paused else "Pause")
        self.draw()

    def tick(self):
        value = self.frozen if self.paused or self.g["won"] else monotonic() - self.start_time
        self.stats.configure(text=f'{clock(value)}    Mistakes {self.g["mistakes"]}    Hints {self.g["hints"]}')
        self.root.after(250, self.tick)

    def click(self, event):
        if not self.paused and not self.g["won"]:
            r, c = (event.y - 2) // self.side, (event.x - 2) // self.side
            if 0 <= r < 9 and 0 <= c < 9:
                self.g["selected"] = r * 9 + c
                self.draw()

    def key(self, event):
        k = event.keysym.lower()
        if k == "escape":
            self.pause()
        elif self.paused or self.g["won"]:
            return
        elif event.char and event.char in "0123456789":
            self.enter(int(event.char))
        elif k in ("backspace", "delete"):
            self.enter(0)
        elif k == "n":
            self.notes()
        elif k == "h":
            self.enter(0, True)
        elif k == "z" and event.state & 4:
            self.back()
        elif k in ("left", "right", "up", "down"):
            r, c = divmod(self.g["selected"], 9)
            r += (k == "down") - (k == "up")
            c += (k == "right") - (k == "left")
            if 0 <= r < 9 and 0 <= c < 9:
                self.g["selected"] = r * 9 + c
                self.draw()

    def notes(self):
        if not self.paused and not self.g["won"]:
            self.writing = not self.writing
            self.draw()

    def back(self):
        if not self.paused and undo(self.g):
            self.message.configure(text="Move undone.")
            self.draw()

    def enter(self, digit, reveal=False):
        if self.paused or self.g["won"]:
            return
        result = hint(self.g) if reveal else play(self.g, self.g["selected"], digit, self.writing)
        if reveal:
            self.writing = False
        text = {"given": "Choose a square without a fixed clue.",
                "mistake": "Try a different digit in the red square.",
                "occupied": "Erase this number before adding notes."}.get(result, "")
        if self.g["won"]:
            self.frozen = monotonic() - self.start_time
            text = f"Puzzle solved in {clock(self.frozen)}! Share the puzzle with Copy link."
        self.message.configure(text=text)
        self.draw()

    def draw(self):
        g, canvas, s = self.g, self.canvas, self.side
        canvas.delete("all")
        end = s * 9 + 2
        if self.paused:
            canvas.create_text(end/2, end/2, text="Game paused", fill=self.ink, font=("Arial", 20))
            return
        for button, active in [(self.pencil, self.writing)] + [
                (b, n == g["level"]) for n, b in enumerate(self.levels)]:
            button.configure(bg=self.green if active else self.sage, fg="white" if active else self.ink)
        chosen = g["selected"]
        for i, v in enumerate(g["cells"]):
            x, y = 2 + i % 9 * s, 2 + i // 9 * s
            color = "#e3f2e4" if related(i, chosen) else "#fffefa"
            ink = self.ink if g["given"][i] else "#167959"
            if v and v == g["cells"][chosen]:
                color = "#b9e2c5"
            if i == chosen:
                color = "#ffdb77"
            if v and v != g["answer"][i]:
                color, ink = "#ffdcd4", "#ba3930"
            canvas.create_rectangle(x, y, x+s, y+s, fill=color, outline="")
            if v:
                canvas.create_text(x+s/2, y+s/2, text=v, fill=ink, font=("Arial", -int(s*.55), "bold"))
            elif g["notes"][i]:
                for d in range(1, 10):
                    if g["notes"][i] & (1 << d):
                        r, c = divmod(d-1, 3)
                        canvas.create_text(x+(c+.5)*s/3, y+(r+.5)*s/3, text=d, fill=self.ink,
                                           font=("Arial", -int(s*.26)))
        for k in range(10):
            p = 2 + s*k
            w, ink = (1, "#a0b7a8") if k%3 else (3, self.ink)
            canvas.create_line(2, p, end, p, width=w, fill=ink)
            canvas.create_line(p, 2, p, end, width=w, fill=ink)


def main():
    global tk, messagebox, simpledialog
    parser = argparse.ArgumentParser(description="Sudoku Grove")
    parser.add_argument("puzzle", nargs="?", help="A shared URL or puzzle code")
    parser.add_argument("--terminal", action="store_true", help="Play in a terminal")
    opts = parser.parse_args()
    try:
        game = new_game(*parse_puzzle(opts.puzzle)) if opts.puzzle else new_game(0, 1899)
    except ValueError as err:
        parser.error(str(err))
    if opts.terminal:
        return terminal(game)
    try:
        import tkinter as tk
        from tkinter import messagebox, simpledialog
    except ImportError:
        return terminal(game)
    try:
        root = tk.Tk()
    except tk.TclError:
        return terminal(game)
    Desktop(root, game)
    root.mainloop()


if __name__ == "__main__":
    main()
