# 04 · Buttons, LEDs and the first playable game

**Date:** Saturday 28 November 2026, from about 02:15 to 03:00 · update on Monday 30 November

[← Previous entry](03-hdmi-output.md) · [Back to the project](../README.md) · [Next entry →](05-sound.md)

---

## Goal

I had no USB keyboard with me, so I used the board's own controls: **4 push buttons** (BTN0–BTN3) and **4 LEDs** (LD0–LD3). With 2 buttons you can play the whole game: one moves a cursor, the other plays.

## Blink: Arduino vs PYNQ

| Arduino | PYNQ Python |
|---|---|
| `digitalWrite(13, HIGH);` | `base.leds[0].on()` |
| `delay(500);` | `time.sleep(0.5)` |
| `digitalRead(2)` | `base.buttons[0].read()` |

## Reading the buttons

```python
while True:
    for b in range(4):
        if base.buttons[b].read() == 1:
            print("BTN" + str(b) + " pressed")
            base.leds[b].on()
            while base.buttons[b].read() == 1:   # wait until released
                time.sleep(0.01)
            base.leds[b].off()
    time.sleep(0.01)
```

The "wait until released" loop makes a press count **once** (we react to the rising edge), instead of 50 times while the button is held.

![Buttons and LEDs](../images/18-buttons-and-leds.png)

**My bug:** in my first version, `base.leds[b].off()` and a `time.sleep(1)` were **inside** the release loop. So the LED went off after 1 second even while the button was still held. Worse, the program was "deaf" during that second, the same mistake as `delay(1000)` inside Arduino's `loop()`.

✅ **Fix:** keep a short sleep (10 ms) inside the loop and move `off()` **after** it. Indentation decides what's inside a loop.

## Designing the controls

- **Cursor wrap:** after square 8, the cursor goes back to 0. My first idea was `8 % 8`, but that only works on square 8 (on square 7 it gives 7, so the cursor doesn't move!). The correct formula is `cursor = (cursor + 1) % 9`, like a ring-buffer index in C. A classic **off-by-one** error: always test the edge cases.
- **Showing the cursor:** fill the selected square with a color. Light blue wasn't a good choice, because the O are light blue and would disappear. I used dark gray instead.

## The full game

[code/xo_hdmi_game.py](../code/xo_hdmi_game.py)

| Button | Action |
|---|---|
| BTN0 | next square |
| BTN2 | previous square *(added on 30 November)* |
| BTN1 | play |
| BTN3 | new game, once a game is over |
| LD3 blinks | that square is already taken |

What's new compared with the text game:
- **Constants instead of magic numbers:** the whole layout is computed from `CELL`, `TOP` and `LEFT`.
- **Parameters instead of globals:** `check_winner(board)` gets the board as a parameter, like passing a pointer in C.
- **Drawing order = layers:** cursor first, then the grid, then X and O on top.
- `return` inside nested loops leaves the function at once.

**It works!** The first full game, played with the board's buttons only:

![First playable game: Player O wins](../images/19-first-playable-game.jpg)

🎥 [Video of the first game](../media/first-playable-game.mp4) (70 s, no sound)

## Update (30 November): BTN2 moves the cursor backward

```python
elif b == 2:
    cursor = (cursor - 1) % 9
```

On square 0 this computes `-1 % 9`. In **Python** that gives **8**, so the cursor wraps to the last square. In **C**, `-1 % 9` gives **-1**, which would be a bug (`board[-1]`). In C you'd write `(cursor + 8) % 9` instead.

✅ **Tested on the board on 1 December:** BTN2 works, and the cursor wraps from square 0 to square 8. The message at the top now shows all the controls.

![BTN2 tested: new message with all the controls](../images/21-btn2-tested.jpg)

🎥 [Video of the BTN2 test](../media/btn2-test.mp4) (48 s)

## What I learned

- GPIO from Python: LEDs, buttons, polling, edge detection
- Why blocking delays are bad in a main loop
- `%` for wrap-around, and how Python's `%` differs from C's with negative numbers
- Structuring a program with functions: `draw_board`, `wait_button`, `check_winner`, `play_game`
