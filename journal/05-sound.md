# 05 · Sound effects: reverse engineering the PYNQ audio format

**Date:** Tuesday 1 December 2026

[← Previous entry](04-buttons-and-first-game.md) · [Back to the project](../README.md)

---

## Goal

Add sounds to the game: a click when the cursor moves, a beep when a player plays, an error sound for a taken square, and a melody for the winner.

## The audio output of the Arty Z7-20

The Arty Z7-20 has the same audio output as the PYNQ-Z1, so PYNQ's audio notebook (`getting_started/6_base_overlay_audio`) works. Only the **microphone** is missing, so `pAudio.record()` can't be used.

There's no audio chip (DAC) on the board. The FPGA outputs **one pin** that switches very fast, a stream of 1s and 0s called **PDM** (Pulse Density Modulation), and an analog low-pass filter turns it into sound for the 3.5 mm jack (mono). It's the same idea as an Arduino **PWM + RC filter**, much faster.

```python
from pynq.overlays.base import BaseOverlay
base = BaseOverlay("base.bit")
pAudio = base.audio
pAudio.load("/home/xilinx/pynq/lib/tests/pynq_welcome.pdm")
pAudio.play()
```

![PYNQ audio notebook](../images/24-pynq-audio-notebook.png)

## Problem: where do .pdm files come from?

You can't download `.pdm` files: the format is specific to PYNQ, and its documentation doesn't describe it. So I **reverse-engineered** it.

**Clue 1: the source code.** In Jupyter, `??` after a function shows its source code:

```python
pAudio.load??
```

![Source code of pAudio.load](../images/22-pdm-load-source.png)

It opens the file with Python's `wave` module and reads it as little-endian 16-bit numbers (`dtype="<u2"`).

**Clue 2: the data.**

```python
pAudio.load("/home/xilinx/pynq/lib/tests/pynq_welcome.pdm")
print(pAudio.buffer.dtype, len(pAudio.buffer))    # int32 670000
print(pAudio.sample_rate, pAudio.sample_len)      # 195308 670000
```

![Buffer values of the welcome sound](../images/23-pdm-buffer-values.png)

**Clue 3: the notebook's PDM → PCM conversion.** It unpacks each 16-bit number into 16 bits, highest bit first.

**Conclusion:**

| What | Value |
|---|---|
| Container | WAV, 1 channel, 2 bytes per frame |
| One frame | 16 PDM bits, **bit 15 is played first** |
| Frame rate | 195,308 frames/s |
| PDM bit rate | 195,308 × 16 = **3,124,928 bits/s** (about 3.125 MHz) |
| Check | 670,000 frames ÷ 195,308 = 3.4 s = the length of the welcome message ✔️ |

## The converter: [code/pdm_maker.py](../code/pdm_maker.py)

It runs on the laptop, because the board's ARM processor would be slow for 3 million operations per second of sound, in three steps:

1. **Get a wave (PCM):** a beep (`tone`), a list of notes (`melody`), or a 16-bit WAV file (`read_wav`).
2. **PCM → PDM with a sigma-delta modulator.** Resample to 3.125 MHz, then for each sample output the bit closest to the wave and keep the error to correct the next bits:

```python
error = 0.0
for x in samples:            # x between -1 and +1
    if error >= 0:
        bit = 1; error += x - 1
    else:
        bit = 0; error += x + 1
```

3. **Pack 16 bits per frame** (bit 15 first) and write the WAV container.

**Verification before using the board:** I decoded the generated files with the **same method as PYNQ's notebook**. A 1000 Hz beep came back at 1004 Hz, and an 880 Hz beep at 879 Hz.

The game sounds:

| File | Sound | When |
|---|---|---|
| `click.pdm` | 1000 Hz, 0.08 s | cursor moves |
| `play.pdm` | 880 Hz, 0.15 s | X or O placed |
| `taken.pdm` | two low beeps | square already taken |
| `win.pdm` | C E G C | a player wins |
| `draw.pdm` | G E C | draw |

The `.pdm` files are uploaded to the board with Jupyter's **Upload** button, then played with `pAudio.load("click.pdm")` and `pAudio.play()`.

## Result

✅ **1 December:** the generated sounds play correctly on the board, tested in PYNQ's audio notebook.

✅ **2 December:** the full game with sounds works on the board. I tested it with headphones, without a screen: buttons, sounds and LD3 all respond. The HDMI output keeps running even with no monitor connected.

⏳ **Next:** a test with the HDMI screen, and a video with sound.

<!-- TODO: add a video of the game with sound -->

The sounds are played by a small function, and the folder path is kept in one constant:

```python
SOUNDS = "/home/xilinx/jupyter_notebooks/XO Game/zik/"

def play_sound(path):
    """Function to load and play sounds in the game"""
    pAudio.load(path)
    pAudio.play()
```

| Event | Sound |
|---|---|
| BTN0 / BTN2: cursor moves | `click.pdm` |
| BTN1: X or O placed | `play.pdm` |
| BTN1 on a taken square | `taken.pdm` + LD3 on |
| a player wins | `win.pdm` |
| draw | `draw.pdm` |

Full code: [code/xo_hdmi_game.py](../code/xo_hdmi_game.py)

![The final game notebook](../images/25-final-notebook.png)

**My two mistakes on the first try** (both are syntax errors, so Python refused to run the cell):
1. `def play_song("directory"):` → a `def` needs a **parameter name**, not a value: `def play_sound(path):`. It's like C: `void play_sound(char *path)`.
2. `finally:` without `try:` → the main loop must be **inside** `try:`, so `finally` can stop the HDMI output when I press ■.

**`In [*]` is not a bug:** the game cell never finishes, because the main loop is infinite, like Arduino's `loop()`.

**Hardware note:** the audio output is **mono**, so with stereo headphones only one side plays. A mono-to-stereo adapter sends the sound to both ears.

## What I learned

- How PDM audio works, and how it relates to PWM + an RC filter
- **Reverse engineering** an undocumented format: read the source code (`??`), print the data, check with a calculation
- The sigma-delta modulator: turning a wave into a 1-bit stream
- Verifying a tool **before** using it on the hardware
- `pAudio.play()` **blocks** until the sound ends: fine for short sounds, but long sounds would freeze the buttons (next lesson: threading)
