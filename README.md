# XO game on an FPGA board: learning Linux and Python on the Arty Z7-20

A two-player **XO (tic-tac-toe)** game written in **Python**. It runs on **Linux** on a Digilent **Arty Z7-20** (Zynq-7000 FPGA SoC), draws on an **HDMI screen** through the FPGA's video pipeline, and is played with the board's **push buttons**.

![The game running on the Arty Z7-20](images/19-first-playable-game.jpg)

🎥 [Watch the first full game](media/first-playable-game.mp4) (70 s) · [BTN2 test](media/btn2-test.mp4) (48 s)

## Why this project

I write C for microcontrollers (Arduino), and I know a little VHDL. When I started, I had **never used Linux and never written Python**. This repository is my **learning journal**: what I did, the bugs I hit, how I fixed them, and what I learned, step by step.

## The journal

| # | Entry | Date | Topics |
|---|---|---|---|
| 01 | [Learning Python with a text XO game](journal/01-python-text-game.md) | 27 Nov 2026 | Python vs C, lists, loops, functions, first bugs |
| 02 | [Booting Linux on the Arty Z7-20](journal/02-booting-linux.md) | 27–28 Nov 2026 | PYNQ image, SD card, jumpers, network, first Linux commands |
| 03 | [Drawing on an HDMI screen from Python](journal/03-hdmi-output.md) | 28 Nov 2026 | FPGA video pipeline, NumPy, OpenCV, a real hardware bug |
| 04 | [Buttons, LEDs and the first playable game](journal/04-buttons-and-first-game.md) | 28 Nov – 1 Dec 2026 | GPIO, polling, cursor design, the full game |
| 05 | [Sound effects: reverse engineering the PYNQ audio format](journal/05-sound.md) | 1 Dec 2026 | PDM audio, sigma-delta modulation, reverse engineering |

## Hardware

| Part | Notes |
|---|---|
| Digilent Arty Z7-20 | Zynq XC7Z020: 2 × ARM Cortex-A9 + FPGA, 512 MB RAM |
| microSD card, 32 GB | the Linux image needs at least 8 GB |
| HDMI screen | connected to the board's **HDMI OUT** port; aspect ratio set to 4:3 |
| Headphones or powered speaker | in the board's 3.5 mm audio jack (mono) |
| Micro-USB cable | power (jumper JP5 = USB) |
| Ethernet cable | straight from the board to the laptop |

## Software

- **PYNQ-Z1 image v3.0.1.** There's no official image for the Arty Z7-20, but it uses the same chip as the PYNQ-Z1. Only the PYNQ-Z1's microphone is missing.
- **Python 3**, with **NumPy** (the framebuffer as an array) and **OpenCV** (drawing). Both come with the PYNQ image.
- **Jupyter**, served by the board at `http://192.168.2.99:9090`.

## Code

| File | What it is |
|---|---|
| [code/xo_text.py](code/xo_text.py) | the text version, played in a terminal (any computer) |
| [code/xo_hdmi_game.py](code/xo_hdmi_game.py) | the board version: HDMI screen + push buttons (paste into a Jupyter notebook on the board) |
| [code/pdm_maker.py](code/pdm_maker.py) | converter that makes PYNQ `.pdm` sound files (beeps, melodies, or any WAV), run on a laptop |

**Controls:** BTN0 = next square · BTN2 = previous square · BTN1 = play · BTN3 = new game · LD3 blinks if the square is already taken.

## What's next

- [ ] Run the game as a normal `.py` program from the terminal
- [ ] Start the game automatically when the board powers on, so no laptop is needed
- [ ] Play with a USB keyboard, then with two USB gamepads
