# XO (tic-tac-toe) in the terminal - two players share one keyboard.
# Runs on any computer with Python 3:  python xo_text.py  (python3 on Linux)

EMPTY = " "

# --- The board: 9 squares, numbered like a phone keypad (1-9 for the players, 0-8 in the list) ---
board = [EMPTY] * 9

# --- The 8 ways to win: 3 rows, 3 columns, 2 diagonals ---
WIN_LINES = [
    (0, 1, 2), (3, 4, 5), (6, 7, 8),
    (0, 3, 6), (1, 4, 7), (2, 5, 8),
    (0, 4, 8), (2, 4, 6),
]


def show_board():
    print(board[0], "|", board[1], "|", board[2])
    print("---------")
    print(board[3], "|", board[4], "|", board[5])
    print("---------")
    print(board[6], "|", board[7], "|", board[8])
    print()


def check_winner():
    """Return "X" or "O" if a player has 3 in a line, otherwise None."""
    for a, b, c in WIN_LINES:
        if board[a] == board[b] == board[c] != EMPTY:
            return board[a]
    return None


# --- Main loop ---
player = "X"

while True:
    show_board()

    winner = check_winner()
    if winner is not None:
        print("The winner is " + winner + "!")
        break

    if EMPTY not in board:
        print("It's a draw!")
        break

    move = input("Player " + player + ", choose a square (1-9): ")
    if not move.isdigit() or not 1 <= int(move) <= 9:
        print("Please type a number from 1 to 9.")
        continue
    pos = int(move) - 1

    if board[pos] != EMPTY:
        print("Square already taken! Try again.")
        continue          # back to the top, SAME player

    board[pos] = player

    if player == "X":
        player = "O"
    else:
        player = "X"
