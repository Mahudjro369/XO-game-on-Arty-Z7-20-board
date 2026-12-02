# XO game with sound
# It is the code for a tic-tac-toe game running on the ARTY-Z7 board. The game uses the buttons,
# the jack output and the HDMI out port of the board.
#
# Board:    Digilent Arty Z7-20 running the PYNQ-Z1 v3.0.1 image
# Run it:   in a Jupyter notebook on the board (http://<board-ip>:9090), one cell per part below.
#           The game cell runs forever (In [*]); stop it with ■ and the HDMI output stops cleanly.
# Sounds:   click.pdm, play.pdm, taken.pdm, win.pdm, draw.pdm made with code/pdm_maker.py
#           and uploaded to the SOUNDS folder.
#
# Controls: BTN0 = next square   BTN2 = previous square
#           BTN1 = play          BTN3 = new game (when a game is over)
#           LD3 lights up (with the "taken" sound) if the square is already taken.
#
# Status:   game played on 2026-11-28, BTN2 tested on 2026-12-01, sounds tested on 2026-12-02
#           (with headphones, no screen connected).

# ---------------------------------------------------------------- cell 1: setup
from pynq.overlays.base import BaseOverlay
from pynq.lib.video import *
import numpy as np
import cv2
import time
base = BaseOverlay("base.bit")   # programs the FPGA with the video pipeline
pAudio = base.audio

# ---------------------------------------------------------------- cell 2: HDMI output
hdmi_out = base.video.hdmi_out
mode = VideoMode(640, 480, 24)        # width, height, bits per pixel
hdmi_out.configure(mode, PIXEL_RGB)
hdmi_out.start()

# ---------------------------------------------------------------- cell 3: the game
EMPTY = " "
CELL = 140                      # square size (smaller, to leave room for text)
TOP = 60                        # space for the message at the top
LEFT = (640 - 3 * CELL) // 2    # center the board horizontally
M = CELL // 5                   # margin inside a square for X and O

CURSOR_COLOR = [70, 70, 70]     # dark gray
X_COLOR = (255, 80, 80)
O_COLOR = (80, 160, 255)

WIN_LINES = [
    (0, 1, 2), (3, 4, 5), (6, 7, 8),
    (0, 3, 6), (1, 4, 7), (2, 5, 8),
    (0, 4, 8), (2, 4, 6),
]

SOUNDS = "/home/xilinx/jupyter_notebooks/XO Game/zik/"


def check_winner(board):
    for a, b, c in WIN_LINES:
        if board[a] == board[b] == board[c] != EMPTY:
            return board[a]
    return None


def draw_board(board, cursor, message):
    img = np.zeros((480, 640, 3), dtype=np.uint8)

    # 1. cursor square (drawn FIRST, so X/O and grid go on top of it)
    x0 = LEFT + (cursor % 3) * CELL
    y0 = TOP + (cursor // 3) * CELL
    img[y0+4:y0+CELL-3, x0+4:x0+CELL-3] = CURSOR_COLOR

    # 2. grid
    for k in (1, 2):
        x = LEFT + k * CELL
        y = TOP + k * CELL
        img[TOP:TOP+3*CELL, x-3:x+3] = [255, 255, 255]
        img[y-3:y+3, LEFT:LEFT+3*CELL] = [255, 255, 255]

    # 3. X and O
    for i in range(9):
        x0 = LEFT + (i % 3) * CELL
        y0 = TOP + (i // 3) * CELL
        if board[i] == "X":
            cv2.line(img, (x0+M, y0+M), (x0+CELL-M, y0+CELL-M), X_COLOR, 10)
            cv2.line(img, (x0+CELL-M, y0+M), (x0+M, y0+CELL-M), X_COLOR, 10)
        elif board[i] == "O":
            cv2.circle(img, (x0+CELL//2, y0+CELL//2), CELL//2 - M, O_COLOR, 10)

    # 4. message at the top
    cv2.putText(img, message, (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 0), 2)

    frame = hdmi_out.newframe()
    frame[:] = img
    hdmi_out.writeframe(frame)


def wait_button():
    """Wait for a press on any button, wait for release, return its number"""
    while True:
        for b in range(4):
            if base.buttons[b].read() == 1:
                while base.buttons[b].read() == 1:
                    time.sleep(0.01)
                return b
        time.sleep(0.01)


def play_sound(path):
    """Function to load and play sounds in the game"""
    pAudio.load(path)
    pAudio.play()


def play_game():
    board = [EMPTY] * 9
    cursor = 0
    player = "X"

    while True:
        draw_board(board, cursor, "Player " + player + "  BTN0:>  BTN2:<  BTN1:play")
        b = wait_button()

        if b == 0:                              # move
            cursor = (cursor + 1) % 9
            play_sound(SOUNDS + "click.pdm")
        elif b == 1:                            # play
            if board[cursor] != EMPTY:          # square taken: blink LD3
                base.leds[3].on()
                time.sleep(0.3)
                play_sound(SOUNDS + "taken.pdm")
                base.leds[3].off()
                continue

            board[cursor] = player
            play_sound(SOUNDS + "play.pdm")

            winner = check_winner(board)
            if winner is not None:
                draw_board(board, cursor, "Player " + winner + " wins!   BTN3: new game")
                play_sound(SOUNDS + "win.pdm")
                return
            if EMPTY not in board:
                draw_board(board, cursor, "Draw!   BTN3: new game")
                play_sound(SOUNDS + "draw.pdm")
                return

            if player == "X":
                player = "O"
            else:
                player = "X"

        elif b == 2:
            cursor = (cursor - 1) % 9
            play_sound(SOUNDS + "click.pdm")


# --- Main loop: play forever ---
try:
    while True:
        play_game()
        while wait_button() != 3:     # wait for BTN3 to start again
            pass
finally:
    hdmi_out.stop()      # always runs, even after ■
    hdmi_out.close()
