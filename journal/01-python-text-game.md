# 01 · Learning Python with a text XO game

**Date:** Friday 27 November 2026, evening
**Where:** my Windows laptop (Python 3 + IDLE). The board isn't involved yet.

[← Back to the project](../README.md) · [Next entry →](02-booting-linux.md)

---

## Goal

My new SD card was too small (4 GB, while the Linux image needs 8 GB or more), so I couldn't start with the board. Instead, I learned Python on my laptop by writing a **text version of the XO game**. Its logic would become the base of the final game.

I already know C (Arduino, microcontrollers) and some VHDL, so I learned Python by comparing it with C.

## Python vs C: the first things I noticed

| | C / Arduino | Python |
|---|---|---|
| Build | compile, then flash | no compiler: Python runs the file directly |
| Variables | `int score = 0;` | `score = 0` (no type, no `;`) |
| Code blocks | `{ }` | **indentation** (4 spaces) |
| Array | `char board[9];` (fixed size) | `board = [" "] * 9` (a **list**, can grow) |
| Text → number | `atoi("5")` | `int("5")` |

I used **IDLE**: the **Shell** to test one line at a time, and the **Editor** (F5 to run) for real programs.

## Step 1: print the board

The board is a list of 9 strings, printed row by row.

![First board printed in IDLE](../images/01-idle-first-board.png)

In the Shell I tried `board[1] = "2"` and saw that **a list can be changed** after it's created. That's how the game will store moves.

## Step 2: let players play, and my first bugs

I added `input()` to ask for a square (it's like `Serial.read()`: it waits) and `int()` to turn the text into a number.

**Bug 1: players could play on a taken square.** My first idea was to remember the **previous** move and refuse it. It failed after 2 turns, because one variable only remembers the last move. The screenshot also shows a second bug: after an error, the turn still went to the other player.

![Square-taken check, first attempt](../images/02-idle-taken-square-attempt.png)

✅ **Fix:** the board **already knows** which squares are taken. `if board[pos] != " ":` is enough. Then `continue` jumps back to the top of the loop **before** the player changes.

**Bug 2: `IndexError` with an empty list.** I also tried to keep a list of played squares, `played = []`, and wrote `played[n] = pos`.

![IndexError: list assignment index out of range](../images/03-idle-indexerror.png)

✅ **Fix:** `[]` is a list with **zero** slots. Unlike a C array, a Python list grows with `played.append(pos)`. (In C, writing past the end of an array silently overwrites memory. Python stops you with an error, which is much safer.)

The same screenshot shows a `NameError`: I called `show_board()` **before** its `def`. Python reads the file from top to bottom, so a function must be defined before it's used.

**How I read an error (traceback):** from the bottom up. The last line says **what** went wrong, and the lines above say **where**.

## Step 3: detect the winner

My first `check_Winner()` had 8 `if/elif` blocks, one per line on the board. It returns **who** won (`"X"` or `"O"`), not just `True`.

![check_Winner works](../images/04-idle-check-winner.png)

## Step 4: clean up the code

The final text game ([code/xo_text.py](../code/xo_text.py)):
- **A table instead of repeated code:** the 8 winning lines are stored as data (`WIN_LINES`, a list of tuples), and one `for a, b, c in WIN_LINES:` loop checks them all.
- **Draw detection:** `if EMPTY not in board:`
- **Input checks:** `move.isdigit()` and `1 <= int(move) <= 9`. Typing `0` was a hidden bug: `board[-1]` is valid in Python (the last square!).
- **`None`** instead of the text `"NONE"`, like `NULL` in C.

![Final text game with draw detection](../images/05-idle-final-text-game.png)

## What I learned

- Lists, `input()`, `int()` / `str()`, `if / elif / else`, `while True`, `continue` / `break`
- Functions with `def`, `return`, `for ... in range(...)`, tuples, `in`, `append`
- Debugging method: test, read the traceback, find **why** it fails, then fix the design rather than patching the symptom
