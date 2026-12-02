# pdm_maker.py - make .pdm sound files for the PYNQ audio output (PYNQ-Z1 / Arty Z7-20)
#
# Run it on your LAPTOP (it's much faster than the board):
#     pip install numpy
#     python pdm_maker.py
# Then upload the .pdm files to the board with Jupyter's "Upload" button and play them:
#     pAudio.load("click.pdm")
#     pAudio.play()
#
# How the PYNQ .pdm format works (found by reading pAudio.load?? on the board):
#   - it's a WAV container: 1 channel, 2 bytes per frame, little-endian
#   - each 16-bit frame holds 16 PDM bits, the most significant bit (bit 15) is played first
#   - frame rate in the reference file = 195308 frames/s  ->  195308 * 16 = 3 124 928 bits/s

import wave
import numpy as np

FRAME_RATE = 195308              # 16-bit frames per second (same as pynq_welcome.pdm)
BIT_RATE = FRAME_RATE * 16       # PDM bits per second (about 3.125 MHz)


# ---------------------------------------------------------------------------
# 1. Get a sound wave (PCM): values between -1 and +1
# ---------------------------------------------------------------------------

def tone(freq, seconds, volume=0.8, rate=48000):
    """A pure sine wave (a 'beep'), with a short fade in/out to avoid clicks."""
    t = np.arange(int(seconds * rate)) / rate
    wave_ = volume * np.sin(2 * np.pi * freq * t)
    fade = min(len(wave_) // 10, int(0.01 * rate))          # 10 ms fade
    if fade > 0:
        ramp = np.linspace(0, 1, fade)
        wave_[:fade] *= ramp
        wave_[-fade:] *= ramp[::-1]
    return wave_, rate


def melody(notes, rate=48000):
    """notes = [(frequency_in_Hz, seconds), ...]  (frequency 0 = silence)"""
    parts = []
    for freq, seconds in notes:
        if freq == 0:
            parts.append(np.zeros(int(seconds * rate)))
        else:
            parts.append(tone(freq, seconds, rate=rate)[0])
    return np.concatenate(parts), rate


def read_wav(filename):
    """Read a normal 16-bit PCM .wav file (mono or stereo) -> values between -1 and +1."""
    with wave.open(filename, "rb") as f:
        channels = f.getnchannels()
        if f.getsampwidth() != 2:
            raise ValueError("Please use a 16-bit WAV file")
        rate = f.getframerate()
        data = np.frombuffer(f.readframes(f.getnframes()), dtype="<i2").astype(np.float64)
    if channels == 2:
        data = data.reshape(-1, 2).mean(axis=1)              # stereo -> mono
    data = data / 32768.0
    peak = np.max(np.abs(data))
    if peak > 0:
        data = data / peak * 0.8                             # normalize, keep a safety margin
    return data, rate


# ---------------------------------------------------------------------------
# 2. PCM -> PDM bits (sigma-delta modulator)
# ---------------------------------------------------------------------------

def pcm_to_pdm_bits(pcm, rate):
    # resample the wave to the PDM bit rate (linear interpolation)
    n_out = int(len(pcm) * BIT_RATE / rate)
    t_out = np.arange(n_out) * (rate / BIT_RATE)
    x = np.interp(t_out, np.arange(len(pcm)), pcm)

    # 1st-order sigma-delta: output the closest bit, keep the error for next time
    bits = np.zeros(n_out, dtype=np.uint8)
    error = 0.0
    for i, sample in enumerate(x.tolist()):      # .tolist() makes the Python loop faster
        if error >= 0:
            bits[i] = 1
            error += sample - 1.0
        else:
            error += sample + 1.0
    return bits


# ---------------------------------------------------------------------------
# 3. Pack the bits into 16-bit frames and save as a PYNQ .pdm file
# ---------------------------------------------------------------------------

def save_pdm(bits, filename):
    pad = (-len(bits)) % 16                      # complete the last frame with 0/1 pairs
    if pad:
        bits = np.concatenate([bits, np.tile([1, 0], pad)[:pad].astype(np.uint8)])
    groups = bits.reshape(-1, 16).astype(np.uint16)
    weights = (1 << np.arange(15, -1, -1)).astype(np.uint16)     # bit 15 first
    frames = (groups * weights).sum(axis=1).astype("<u2")

    with wave.open(filename, "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(FRAME_RATE)
        f.writeframes(frames.tobytes())
    print("saved", filename, "-", round(len(frames) / FRAME_RATE, 2), "s")


def make_pdm(pcm, rate, filename):
    save_pdm(pcm_to_pdm_bits(pcm, rate), filename)


# ---------------------------------------------------------------------------
# Sounds for the XO game
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    make_pdm(*tone(1000, 0.08), "click.pdm")                         # cursor moves
    make_pdm(*tone(880, 0.15), "play.pdm")                           # X or O placed
    make_pdm(*melody([(200, 0.15), (0, 0.05), (200, 0.15)]), "taken.pdm")   # error: square taken
    make_pdm(*melody([(523, 0.15), (659, 0.15), (784, 0.15), (1047, 0.4)]), "win.pdm")  # C E G C
    make_pdm(*melody([(392, 0.25), (330, 0.25), (262, 0.5)]), "draw.pdm")              # G E C

    # Your own sound: any 16-bit WAV file, short is better (a few seconds)
    # make_pdm(*read_wav("my_sound.wav"), "my_sound.pdm")
