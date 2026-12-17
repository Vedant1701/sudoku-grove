"""Sudoku Grove. Shared Python game rules for offline and browser play."""


def random_index(rng, n):
    # All intermediate products also fit exactly in a JavaScript number.
    rng[0] = rng[0] * 48271 % 2147483647
    return rng[0] % n


def shuffled(size, rng):
    items = []
    for i in range(size):
        j = random_index(rng, i + 1)
        items.append(i)
        items[i] = items[j]
        items[j] = i
    return items


def box(i):
    return i // 27 * 3 + i % 9 // 3


def related(i, j):
    return i // 9 == j // 9 or i % 9 == j % 9 or box(i) == box(j)


def mark(used, i, bit):
    # Toggle a digit in the row, column and box masks.
    used[i // 9] ^= bit
    used[9 + i % 9] ^= bit
    used[18 + box(i)] ^= bit


def search(cells, used, rng, fill, singles):
    """Generate a solution or count up to two solutions.

    Easy mode keeps removals only when every step has a forced cell.
    """
    best = 10
    spot = -1
    options = 0
    for i in range(81):
        if cells[i] == 0:
            choices = 1022 & ~(used[i // 9] | used[9 + i % 9] | used[18 + box(i)])
            if not choices:
                return 0
            count = 0
            bits = choices
            while bits:
                bits &= bits - 1
                count += 1
            if count < best:
                best = count
                spot = i
                options = choices
                if count == 1:
                    break
    if spot == -1:
        return 1
    if singles and best > 1:
        return 2
    start = 0
    if fill:
        start = random_index(rng, 9)
    found = 0
    for step in range(9):
        digit = (start + step) % 9 + 1
        bit = 1 << digit
        if bit & options:
            cells[spot] = digit
            mark(used, spot, bit)
            found += search(cells, used, rng, fill, singles)
            if fill and found:
                return 1
            cells[spot] = 0
            mark(used, spot, bit)
            if found >= 2:
                return 2
    return found


def puzzle(level, seed):
    """Make a solved grid and remove clues while preserving uniqueness."""
    rng = [seed]
    cells = [0] * 81
    used = [0] * 27
    search(cells, used, rng, True, False)
    answer = cells.copy()
    target = [41, 33, 27][level]
    left = 81
    for i in shuffled(81, rng):
        digit = cells[i]
        cells[i] = 0
        mark(used, i, 1 << digit)
        if search(cells, used, rng, False, level == 0) == 1:
            left -= 1
            if left == target:
                break
        else:
            cells[i] = digit
            mark(used, i, 1 << digit)
    return [cells, answer]


def new_game(level, seed):
    data = puzzle(level, seed)
    selected = 40
    for offset in range(41):
        if not data[0][40 - offset]:
            selected = 40 - offset
            break
        if not data[0][40 + offset]:
            selected = 40 + offset
            break
    return {"level": level, "seed": seed, "given": data[0], "answer": data[1],
            "cells": data[0].copy(), "notes": [0] * 81, "selected": selected,
            "history": [], "mistakes": 0, "hints": 0, "won": False}


def remember(game, index):
    game["history"].append([game["cells"].copy(), game["notes"].copy(), index])
    if len(game["history"]) > 128:
        game["history"].pop(0)


def undo(game):
    if len(game["history"]) == 0 or game["won"]:
        return False
    past = game["history"].pop()
    game["cells"] = past[0]
    game["notes"] = past[1]
    game["selected"] = past[2]
    return True


def play(game, index, digit, pencil):
    """Enter a number, toggle a pencil mark or erase with 0."""
    if game["won"] or index < 0 or index > 80 or digit < 0 or digit > 9:
        return "blocked"
    game["selected"] = index
    if game["given"][index]:
        return "given"
    cells = game["cells"]
    notes = game["notes"]
    if pencil and digit:
        if cells[index]:
            return "occupied"
        remember(game, index)
        notes[index] ^= 1 << digit
        return "note"
    if cells[index] == digit and notes[index] == 0:
        return "same"
    remember(game, index)
    cells[index] = digit
    notes[index] = 0
    if digit == 0:
        return "erased"
    if digit != game["answer"][index]:
        game["mistakes"] += 1
        return "mistake"
    done = True
    for i in range(81):
        if related(index, i):
            notes[i] &= ~(1 << digit)
        if cells[i] != game["answer"][i]:
            done = False
    game["won"] = done
    if done:
        return "won"
    return "correct"


def hint(game):
    for step in range(81):
        i = (game["selected"] + step) % 81
        if game["cells"][i] != game["answer"][i]:
            game["hints"] += 1
            return play(game, i, game["answer"][i], False)
    return "blocked"
