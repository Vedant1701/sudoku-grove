# Sudoku Grove

[**Play online**](https://sudoku-grove-play.umberbraid17.chatgpt.site/) · [**Try the same starting puzzle**](https://sudoku-grove-play.umberbraid17.chatgpt.site/#g1-e-1gr)

Sudoku Grove is a Python Sudoku game that runs on the desktop, in a terminal and in a browser. Each puzzle has one solution. Choose Easy, Medium or Hard and use pencil marks, hints and undo as you solve.

## Challenge a friend

Select **Share puzzle** in the browser or **Copy link** on the desktop. Everyone who opens the link starts with the same clues and their own timer. The link contains only the generator version, difficulty and puzzle seed. Progress stays on each device, so you can compare times after solving.

## Play offline

Download or clone this repository and open a terminal in its root folder. Keep `SudokuGrove.py` and `engine.py` together. Use Python 3.9 or later. No third-party Python packages are required.

```sh
python SudokuGrove.py
```

The desktop window uses Tkinter. If Tkinter or a graphical display is unavailable, the game opens in the terminal. You can also launch a particular puzzle directly.

```sh
python SudokuGrove.py g1-e-1gr
python SudokuGrove.py --terminal
```

On Windows, you can replace `python` with `py`. On macOS or Linux, use `python3` if needed.

| Desktop control | Action |
| --- | --- |
| Select a square or use the arrow keys | Move around the board |
| 1–9 | Enter a number |
| Backspace or Delete | Erase the selection |
| N | Toggle pencil marks |
| H | Reveal a number |
| Ctrl+Z | Undo the last move |
| Esc | Pause or resume |

In terminal mode, enter `5 5 9` to place 9 in row 5, column 5. Use 0 to erase. Other commands include `hint`, `undo`, `link`, `restart`, `easy`, `medium`, `hard` and `quit`.

## Run the website locally

The browser version works on phones and computers. It saves recent boards locally and lets you continue in practice mode after three mistakes.

```sh
python -m http.server 8000 --bind 127.0.0.1 --directory dist
```

Open [localhost:8000](http://127.0.0.1:8000/). The published site is the easiest way to share puzzles with friends.

## How it works

- [engine.py](engine.py) builds a complete grid by backtracking, then removes clues while checking for a unique solution. Easy puzzles always have a cell with one possible digit at every step.
- [SudokuGrove.py](SudokuGrove.py) handles the desktop and terminal interfaces.
- [build.py](build.py) converts the subset of Python used by the engine into the browser module [dist/engine.mjs](dist/engine.mjs). Edit the Python rules and rebuild the module when they change.
- [dist/](dist/) contains the browser controls, styling, illustrations, fonts and generated game logic. Any static server can serve this folder.

## Test changes

Run these commands from the project root with Python and Node.js installed.

```sh
python build.py
python -m unittest discover -v
```

The tests use an independent solver to check 150 puzzles, compare the Python and browser versions across a sequence of moves, and verify shared links and terminal play.

## Fonts

The bundled font subsets are distributed under the SIL Open Font License. See the [Nunito license](dist/nunito-license.txt) and [Fraunces license](dist/fraunces-license.txt).
