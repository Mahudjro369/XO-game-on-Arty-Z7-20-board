# 03 · Drawing on an HDMI screen from Python

**Date:** Saturday 28 November 2026, from about 00:30 to 02:30

[← Previous entry](02-booting-linux.md) · [Back to the project](../README.md) · [Next entry →](04-buttons-and-first-game.md)

---

## Goal

Connect a screen **directly to the board** and draw the XO board on it from Python.

## How it works

PYNQ's **base overlay** (`base.bit`) is an FPGA bitstream that contains a complete video pipeline:

```
DDR RAM (my image) → VDMA (reads RAM by DMA) → video timing → HDMI encoder → screen
```

So from Python I never touch HDMI signals. I write pixels into an array in RAM, and the FPGA sends it to the screen 60 times per second. In C terms it's a framebuffer, `uint8_t frame[480][640][3]`. In Python it's a **NumPy** array.

PYNQ comes with an example notebook for this (`base/video`), which helped me understand the API:

![PYNQ video example notebook](../images/08-pynq-video-example.png)

## The code

Each block below is one notebook cell (**Shift+Enter** runs a cell):

```python
from pynq.overlays.base import BaseOverlay
from pynq.lib.video import *
import numpy as np
import cv2

base = BaseOverlay("base.bit")          # programs the FPGA

hdmi_out = base.video.hdmi_out
hdmi_out.configure(VideoMode(640, 480, 24), PIXEL_RGB)
hdmi_out.start()
```

```python
img = np.zeros((480, 640, 3), dtype=np.uint8)   # black image
img[:, :] = [150, 200, 25]                      # fill every pixel with one color
frame = hdmi_out.newframe()
frame[:] = img
hdmi_out.writeframe(frame)                      # send it to the screen
```

![Notebook: HDMI setup](../images/09-notebook-hdmi-setup.png)

Then `draw_board(board)` draws the grid with **NumPy slicing** (`img[y1:y2, x1:x2] = color` paints a rectangle in one line) and the X and O with **OpenCV** (`cv2.line`, `cv2.circle`).

![Notebook: draw_board](../images/10-notebook-draw-board.png)

Useful details:
- `range(9)` is `for (i = 0; i < 9; i++)`.
- Square `i` is at row `i // 3` and column `i % 3`. In Python, `/` always gives a decimal number, so integer division is `//`.

## Problem 1: cells run in the wrong order

A notebook runs cells in the order **you click them**, not from top to bottom. The `In [n]` numbers show that order. Here, the FPGA cell (`In [10]`) ran **after** the HDMI cells (`In [6]`), so it reprogrammed the FPGA under a running HDMI output.

![Cells run out of order](../images/11-cells-out-of-order.png)

✅ **Fix:** Kernel → **Restart & Clear Output**, then run the cells **once, in order** (Cell → Run All).

The strange output `<contextlib._GeneratorContextManager at 0x...>` is **not an error**. Jupyter shows the value returned by the last line of a cell. Add `;` at the end of the line to hide it.

![Cells run in order](../images/11b-cells-in-order.png)

## Problem 2: shifted image and wrong colors

This was the first photo of my board on the real screen, and also my first real hardware bug:

| Shifted to the right | Wrapped around |
|---|---|
| ![Image shifted](../images/12-screen-shifted.jpg) | ![Image wrapped](../images/13-screen-wrapped.jpg) |

**Symptoms:**
1. The image was shifted, and later even **wrapped around**: the right part of the board appeared on the left.
2. The colors were wrong: X should be red `(255, 80, 80)` but was **green**, and O should be light blue `(80, 160, 255)` but was **pink**. The 3 color bytes were **rotated**.

**Diagnosis:** both symptoms point to one cause. The FPGA was reading the framebuffer from a **wrong offset**, not even a multiple of 3 bytes (one pixel = 3 bytes). So every pixel took its bytes from the wrong place. The video pipeline had lost its synchronization.

**Root cause:** I had clicked the **Voilà** button. Voilà starts a **second** Python process that runs the whole notebook again, including `BaseOverlay("base.bit")`, while my notebook was still driving the HDMI output. **Two programs were controlling the same hardware.**

When I then tried to stop the output, `hdmi_out.stop()` froze. The traceback shows why: the PYNQ driver polls the VDMA status register (offset `0x04`, bit 0 = "halted") in a `while` loop with no timeout. A broken pipeline never reports "halted", so I had to interrupt it by hand.

![hdmi_out.stop() hangs](../images/14-stop-hangs.png)

That's exactly the register polling I write in C on microcontrollers: `while ((VDMA_STATUS & 0x1) == 0) {}`.

✅ **Fix:**
1. Jupyter home → **Running** tab → **Shutdown** every notebook.
2. `sudo shutdown -h now`, then unplug and replug the board. This fully resets the FPGA and the VDMA.
3. Run the notebook once, in order.

![Fixed: correct colors](../images/16-screen-fixed.jpg)

📌 **Rule: only one program may own the FPGA hardware at a time.**

📌 **End-of-session routine:** STOP cell (`hdmi_out.stop()` + `hdmi_out.close()`) → Running → Shutdown → `sudo shutdown -h now` → unplug.

## Problem 3: the O were ovals

640×480 is a **4:3** image, and my Dell monitor is **16:9**, so it stretched the picture. ✅ **Fix:** monitor menu → Display → **Aspect Ratio → 4:3**.

![Aspect ratio set to 4:3](../images/17-aspect-ratio-4-3.jpg)

## What I learned

- A framebuffer in Python: NumPy arrays, `shape = (height, width, 3)`, slicing
- OpenCV drawing; OpenCV loads pictures in **BGR** order, not RGB
- `.copy()` vs `=`: `img = background` doesn't copy anything, it's another name for the same memory (like a pointer in C)
- How notebooks work: cells, kernels, execution order
- Debugging hardware: match **every** symptom to **one** cause, use a test pattern, reset completely
- Reading a library's source code through a traceback: Python on PYNQ is register access underneath (`MMIO`)
