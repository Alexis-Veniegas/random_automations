#!/usr/bin/env python3
"""Animate ASCII art in the terminal: hair ripples, body sways, faint breathing.

Usage: she-moves.py [seconds]      (default 5; press any key to skip)
Reads the art from ~/.config/terminal-art.txt
"""
import math
import os
import select
import shutil
import sys
import time

ART = os.path.expanduser("~/.config/terminal-art.txt")
SECONDS = float(sys.argv[1]) if len(sys.argv) > 1 else 5.0
FPS = 20
RAMP = " .:-=+*#%@"
ROSE = "\033[38;5;211m"
RESET_FG = "\033[39m"


def ss(a, b, x):
    x = min(1.0, max(0.0, (x - a) / (b - a)))
    return x * x * (3 - 2 * x)


try:
    with open(ART) as f:
        lines = [l.rstrip() for l in f.read().expandtabs(8).split("\n")]
except OSError:
    sys.exit("Art file not found: " + ART)
while lines and not lines[-1]:
    lines.pop()

H = len(lines)
W = max(len(l) for l in lines)

# Precompute everything that doesn't change from frame to frame.
cells = []
for y, line in enumerate(lines):
    for x, c in enumerate(line):
        if c == " ":
            continue
        b = RAMP.find(c)
        b = 5 if b < 0 else b
        nx = (x - W / 2) / (W / 2)
        ny = y / H
        hair = (ss(.2, .95, abs(nx)) * (.45 + .55 * b / 9)
                * (.35 + .65 * ss(.02, .3, ny)) * (1 - .7 * ss(.6, 1, ny)))
        pivot = (1 - ny) ** 1.6 * 2.2
        cells.append((x, y, c, b <= 4, hair, pivot, nx, ny))

cols, rows = shutil.get_terminal_size()
vw, vh = cols, max(1, rows - 1)
ox = (vw - W) // 2          # centre when it fits, crop the sides when it doesn't
oy = (vh - H) // 2 if H < vh else 0   # too tall: show the top, crop the bottom


def frame(t):
    grid = [[None] * vw for _ in range(vh)]
    lean = math.sin(t * .7) * .9
    breath = math.sin(t * 1.3)
    gust = .6 + .4 * math.sin(t * 1.1)
    for x, y, c, light, hair, pivot, nx, ny in cells:
        ph = t * 2.1 - y * .16 + nx * 1.5
        dx = lean * pivot + hair * (math.sin(ph) * 1.6
                                    + math.sin(ph * .53 + 1.7) * .9
                                    + nx * .8 * gust)
        dy = breath * .3 * math.sin(math.pi * ny) + hair * math.cos(ph) * .3
        gx = round(x + dx) + ox
        gy = round(y + dy) + oy
        if 0 <= gx < vw and 0 <= gy < vh:
            grid[gy][gx] = (c, light)
    out = ["\033[H"]
    for row in grid:
        s, tinted = [], False
        for cell in row:
            if cell is None:
                s.append(" ")
                continue
            c, light = cell
            if light != tinted:
                s.append(ROSE if light else RESET_FG)
                tinted = light
            s.append(c)
        if tinted:
            s.append(RESET_FG)
        out.append("".join(s) + "\033[K\n")
    return "".join(out)


def main():
    out = sys.stdout
    if not out.isatty():
        return
    fd, old = None, None
    try:  # lets a keypress skip the animation (not available on Windows)
        import termios
        import tty
        fd = sys.stdin.fileno()
        old = termios.tcgetattr(fd)
        tty.setcbreak(fd)
    except Exception:
        old = None
    out.write("\033[?1049h\033[?25l")  # alternate screen, hide cursor
    out.flush()
    skipped = False
    try:
        start = time.time()
        while True:
            tick = time.time()
            t = tick - start
            if t >= SECONDS:
                break
            out.write(frame(t))
            out.flush()
            if old is not None and select.select([sys.stdin], [], [], 0)[0]:
                skipped = True
                break
            time.sleep(max(0, 1 / FPS - (time.time() - tick)))
    except KeyboardInterrupt:
        pass
    finally:
        out.write("\033[?25h\033[?1049l")  # show cursor, leave alternate screen
        out.flush()
        if old is not None:
            import termios
            if skipped:
                termios.tcflush(fd, termios.TCIFLUSH)
            termios.tcsetattr(fd, termios.TCSADRAIN, old)


if __name__ == "__main__":
    main()
