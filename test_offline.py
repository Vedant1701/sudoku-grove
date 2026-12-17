"""Tests for shared puzzle links and the offline interface."""

import subprocess
import sys
import unittest
from pathlib import Path

from engine import new_game
from SudokuGrove import parse_puzzle, puzzle_link


class OfflineTests(unittest.TestCase):
    def test_shared_links(self):
        for level in range(3):
            for seed in (1, 1899, 2147483646):
                with self.subTest(level=level, seed=seed):
                    link = puzzle_link(new_game(level, seed))
                    self.assertEqual(parse_puzzle(link), (level, seed))
                    self.assertEqual(parse_puzzle(link.split("#")[1]), (level, seed))

    def test_malformed_codes(self):
        for code in ("g1-e-0", "g1-q-1", "g1-h-zzzzzzzz", "12342"):
            with self.assertRaises(ValueError):
                parse_puzzle(code)

    def test_solve_in_terminal(self):
        script = Path(__file__).with_name("SudokuGrove.py")
        for level in range(3):
            with self.subTest(level=level):
                game = new_game(level, 1899)
                moves = [
                    f"{i // 9 + 1} {i % 9 + 1} {digit}"
                    for i, digit in enumerate(game["answer"])
                    if not game["given"][i]
                ]
                link = puzzle_link(game)
                output = subprocess.check_output(
                    [sys.executable, str(script), "--terminal", link],
                    input="\n".join(moves) + "\n",
                    text=True,
                    timeout=15,
                )
                self.assertIn("Puzzle solved! " + link, output)
                self.assertNotIn("Incorrect", output)


if __name__ == "__main__":
    unittest.main()
