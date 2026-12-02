# 02 · Booting Linux on the Arty Z7-20

**Date:** Friday 27 November → Saturday 28 November 2026 (night)

[← Previous entry](01-python-text-game.md) · [Back to the project](../README.md) · [Next entry →](03-hdmi-output.md)

---

## Goal

Run Linux with Python on the board, and control it from my laptop.

## Why PYNQ?

Building a Linux system from scratch (PetaLinux) is hard for a beginner. **PYNQ** is a ready-made Linux image from AMD/Xilinx that already includes Python, Jupyter and drivers for the FPGA.

There is no official PYNQ image for the Arty Z7-20, but the board uses **the same Zynq XC7Z020 chip** as the PYNQ-Z1. Digilent says software for the PYNQ-Z1 runs unchanged, except for the microphone input (the Arty Z7 doesn't have one). So I used the **PYNQ-Z1 image**.

I chose **v3.0.1** from the "previous versions" column instead of the newest v3.1.1, because other people have already tested v3.0.1 on the Arty Z7-20. When learning, take the proven path first.

## Steps

1. **SD card:** 32 GB (the 4 GB card was too small).
2. **Write the image:** I couldn't download Balena Etcher, so I used **Raspberry Pi Imager**. It's made for Raspberry Pi boards, but it can write any Linux image:
   - **Choose OS → Use custom** → select `pynq_z1_v3.0.1.zip` (no need to unzip it).
   - **Choose Storage** → the SD card (check the size, because the wrong drive gets erased!).
   - When it asks *"apply OS customisation settings?"* → **No**. Those settings are for Raspberry Pi Linux only.

   When Windows asks to format the card afterward, click **Cancel**: Windows can't read Linux partitions.
3. **Jumpers:** **JP4 → SD** (boot from the SD card), **JP5 → USB** (power from the micro-USB cable).
4. **Network:** an Ethernet cable **straight from the board to the laptop**. The laptop's Ethernet adapter needs a fixed address: IPv4 `192.168.2.1`, mask `255.255.255.0`.
5. **Power on** with the micro-USB cable. The DONE LED lights up when the FPGA is configured, and Linux takes about a minute to boot.
6. **Open** `http://192.168.2.99:9090` in the browser. The password is `xilinx`.

![Jupyter running on the board](../images/06-jupyter-first-login.png)

**Linux is running on my board!** Jupyter is a web page served **by the board**. It lets me write and run Python on the board from my laptop.

## First commands in the Linux terminal

In Jupyter: **New → Terminal**.

![First Linux commands](../images/07-terminal-first-commands.png)

| Command | Meaning | What I got |
|---|---|---|
| `whoami` | which user am I? | `root` (administrator: careful!) |
| `pwd` | where am I? | `/` (the top of the file system, like `C:\`) |
| `ls` | list files | `bin boot dev etc home ...` |
| `uname -a` | kernel version | Linux 5.15.19-xilinx-v2022.1 |
| `lscpu` | processor | 2 × ARM **Cortex-A9** (the two cores of the Zynq) |
| `free -h` | RAM | 493 MiB in total |
| `df -h` | disk space | 29 GB on the SD card |

## Rule: always shut down properly

Never pull the power while Linux is running: data still in RAM may not be written to the SD card yet, and the card can get corrupted.

```
sudo shutdown -h now
```

Wait about 20 seconds, then unplug.

![Clean shutdown](../images/15-sudo-shutdown.png)

## What I learned

- What a Linux image is, and how a Zynq boots: boot ROM → bootloader → FPGA bitstream + Linux kernel → programs (like Jupyter)
- Basic network setup with a fixed IP address
- First terminal commands: `whoami`, `pwd`, `ls`, `cd`, `mkdir`, `uname`, `lscpu`, `free`, `df`, `sudo`
