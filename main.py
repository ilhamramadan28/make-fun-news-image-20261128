#!/usr/bin/env python3
"""The World Today: 28 November 2026.

Draws a one-page newspaper front page (1024x1024 PNG) summing up four
real, verified stories from Saturday 28 November 2026, and writes it to
$MAKEFUN_OUTPUT_DIR/entry.png (default /output). Pure standard library:
the pixel buffer is drawn by hand and the PNG is encoded with zlib.
Deterministic: the same bytes on every run.
"""
import math
import os
import struct
import zlib

W, H = 1024, 1024
PAPER = (246, 241, 227)
INK = (18, 18, 18)
RED = (163, 22, 33)
NAVY = (27, 58, 95)
GOLD = (176, 132, 52)
GREY = (110, 104, 90)

# 5x7 bitmap font: each glyph is 7 rows, bit 4 = leftmost column.
FONT = {
    'A': (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    'B': (0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E),
    'C': (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E),
    'D': (0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E),
    'E': (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F),
    'F': (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10),
    'G': (0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F),
    'H': (0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    'I': (0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    'J': (0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C),
    'K': (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11),
    'L': (0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F),
    'M': (0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11),
    'N': (0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11),
    'O': (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    'P': (0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10),
    'Q': (0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D),
    'R': (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
    'S': (0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E),
    'T': (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    'U': (0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    'V': (0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04),
    'W': (0x11, 0x11, 0x11, 0x15, 0x15, 0x1B, 0x11),
    'X': (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
    'Y': (0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04),
    'Z': (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
    '0': (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E),
    '1': (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
    '2': (0x0E, 0x11, 0x01, 0x06, 0x08, 0x10, 0x1F),
    '3': (0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E),
    '4': (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02),
    '5': (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
    '6': (0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E),
    '7': (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
    '8': (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E),
    '9': (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C),
    '.': (0x00, 0x00, 0x00, 0x00, 0x00, 0x0C, 0x0C),
    ',': (0x00, 0x00, 0x00, 0x00, 0x0C, 0x04, 0x08),
    "'": (0x04, 0x04, 0x08, 0x00, 0x00, 0x00, 0x00),
    ':': (0x00, 0x0C, 0x0C, 0x00, 0x0C, 0x0C, 0x00),
    ';': (0x00, 0x0C, 0x0C, 0x00, 0x0C, 0x04, 0x08),
    '!': (0x04, 0x04, 0x04, 0x04, 0x04, 0x00, 0x04),
    '?': (0x0E, 0x11, 0x01, 0x02, 0x04, 0x00, 0x04),
    '-': (0x00, 0x00, 0x00, 0x0E, 0x00, 0x00, 0x00),
    '(': (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ')': (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    '%': (0x19, 0x19, 0x02, 0x04, 0x08, 0x13, 0x13),
    '$': (0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04),
    '&': (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    '/': (0x01, 0x02, 0x02, 0x04, 0x08, 0x08, 0x10),
    '+': (0x00, 0x04, 0x04, 0x1F, 0x04, 0x04, 0x00),
    '=': (0x00, 0x00, 0x1F, 0x00, 0x1F, 0x00, 0x00),
    '"': (0x0A, 0x0A, 0x0A, 0x00, 0x00, 0x00, 0x00),
    '_': (0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x1F),
    'a': (0x00, 0x00, 0x0E, 0x01, 0x0F, 0x11, 0x0F),
    'b': (0x10, 0x10, 0x16, 0x19, 0x11, 0x11, 0x1E),
    'c': (0x00, 0x00, 0x0E, 0x10, 0x10, 0x11, 0x0E),
    'd': (0x01, 0x01, 0x0D, 0x13, 0x11, 0x11, 0x0F),
    'e': (0x00, 0x00, 0x0E, 0x11, 0x1F, 0x10, 0x0E),
    'f': (0x06, 0x08, 0x08, 0x1E, 0x08, 0x08, 0x08),
    'g': (0x00, 0x0F, 0x11, 0x11, 0x0F, 0x01, 0x0E),
    'h': (0x10, 0x10, 0x16, 0x19, 0x11, 0x11, 0x11),
    'i': (0x04, 0x00, 0x0C, 0x04, 0x04, 0x04, 0x0E),
    'j': (0x02, 0x00, 0x06, 0x02, 0x02, 0x12, 0x0C),
    'k': (0x10, 0x10, 0x12, 0x14, 0x18, 0x14, 0x12),
    'l': (0x0C, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    'm': (0x00, 0x00, 0x1A, 0x15, 0x15, 0x11, 0x11),
    'n': (0x00, 0x00, 0x16, 0x19, 0x11, 0x11, 0x11),
    'o': (0x00, 0x00, 0x0E, 0x11, 0x11, 0x11, 0x0E),
    'p': (0x00, 0x00, 0x1E, 0x11, 0x11, 0x1E, 0x10),
    'q': (0x00, 0x00, 0x0D, 0x13, 0x11, 0x0F, 0x01),
    'r': (0x00, 0x00, 0x16, 0x19, 0x10, 0x10, 0x10),
    's': (0x00, 0x00, 0x0F, 0x10, 0x0E, 0x01, 0x1E),
    't': (0x08, 0x08, 0x1E, 0x08, 0x08, 0x09, 0x06),
    'u': (0x00, 0x00, 0x11, 0x11, 0x11, 0x13, 0x0D),
    'v': (0x00, 0x00, 0x11, 0x11, 0x11, 0x0A, 0x04),
    'w': (0x00, 0x00, 0x11, 0x11, 0x15, 0x15, 0x1B),
    'x': (0x00, 0x00, 0x11, 0x0A, 0x04, 0x0A, 0x11),
    'y': (0x00, 0x00, 0x11, 0x11, 0x0F, 0x01, 0x0E),
    'z': (0x00, 0x00, 0x1F, 0x02, 0x04, 0x08, 0x1F),
    ' ': (0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00),
}

buf = bytearray(W * H * 3)


def fill(color):
    r, g, b = color
    for i in range(0, len(buf), 3):
        buf[i] = r
        buf[i + 1] = g
        buf[i + 2] = b


def px(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i], buf[i + 1], buf[i + 2] = color


def rect(x, y, w, h, color):
    x0 = max(0, x)
    y0 = max(0, y)
    x1 = min(W, x + w)
    y1 = min(H, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    row = bytes(color) * (x1 - x0)
    for yy in range(y0, y1):
        i = (yy * W + x0) * 3
        buf[i:i + len(row)] = row


def hline(x0, x1, y, color, thick=1):
    for t in range(thick):
        rect(x0, y + t, x1 - x0, 1, color)


def vline(x, y0, y1, color, thick=1):
    for t in range(thick):
        rect(x + t, y0, 1, y1 - y0, color)


def line(x0, y0, x1, y1, color):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        px(x0, y0, color)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def circle(cx, cy, r, color, fill_circle=True):
    for dy in range(-r, r + 1):
        dx = int(math.sqrt(max(0, r * r - dy * dy)))
        if fill_circle:
            rect(cx - dx, cy + dy, dx * 2 + 1, 1, color)
        else:
            px(cx - dx, cy + dy, color)
            px(cx + dx, cy + dy, color)


def triangle(x0, y0, x1, y1, x2, y2, color):
    ys = sorted([(x0, y0), (x1, y1), (x2, y2)], key=lambda p: p[1])
    (ax, ay), (bx, by), (cx, cy) = ys
    def interp(xa, ya, xb, yb, y):
        if yb == ya:
            return xa
        return xa + (xb - xa) * (y - ya) / (yb - ya)
    for y in range(ay, cy + 1):
        if y < by:
            xa = interp(ax, ay, bx, by, y)
            xb = interp(ax, ay, cx, cy, y)
        else:
            xa = interp(bx, by, cx, cy, y)
            xb = interp(ax, ay, cx, cy, y)
        rect(int(min(xa, xb)), y, int(abs(xb - xa)) + 1, 1, color)


def text(s, x, y, scale, color, bold=False):
    cx = x
    for ch in s:
        g = FONT.get(ch)
        if g is None:
            cx += 6 * scale
            continue
        for row in range(7):
            bits = g[row]
            for col in range(5):
                if bits & (1 << (4 - col)):
                    rect(cx + col * scale, y + row * scale, scale, scale, color)
                    if bold:
                        rect(cx + col * scale + 1, y + row * scale, scale, scale, color)
        cx += 6 * scale
    return cx


def text_w(s, scale):
    return len(s) * 6 * scale


def center(s, y, scale, color, bold=False):
    text(s, (W - text_w(s, scale)) // 2, y, scale, color, bold)


def wrap(s, max_chars):
    words = s.split(' ')
    lines = []
    cur = ''
    for w in words:
        nxt = (cur + ' ' + w).strip()
        if len(nxt) <= max_chars:
            cur = nxt
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def para(s, x, y, width, scale, color):
    max_chars = max(1, width // (6 * scale))
    lines = wrap(s, max_chars)
    for i, ln in enumerate(lines):
        text(ln, x, y + i * (9 * scale), scale, color)
    return y + len(lines) * 9 * scale


def draw_building(x, y, w, h):
    # Parliament building: base, columns, dome, flag.
    rect(x, y + h - 14, w, 14, NAVY)
    rect(x + 8, y + 22, w - 16, h - 36, INK)
    for i in range(5):
        cx = x + 22 + i * ((w - 44) // 4)
        rect(cx, y + 30, 10, h - 44, PAPER)
    triangle(x + 4, y + 22, x + w // 2, y - 6, x + w - 4, y + 22, NAVY)
    circle(x + w // 2, y - 8, 15, NAVY)
    rect(x + w // 2 - 15, y - 8, 30, 10, NAVY)
    # flag pole + flag on the dome
    vline(x + w // 2, y - 44, y - 8, INK, 2)
    rect(x + w // 2 + 2, y - 44, 26, 15, (255, 255, 255))
    rect(x + w // 2 + 2, y - 44, 26, 3, NAVY)
    rect(x + w // 2 + 2, y - 32, 26, 3, NAVY)
    circle(x + w // 2 + 15, y - 37, 3, NAVY)


def draw_ship(x, y, w, h):
    # Tanker on waves, with a warning triangle above.
    triangle(x + w // 2 - 22, y - 8, x + w // 2 + 22, y - 8, x + w // 2, y + 26, GOLD)
    text('!', x + w // 2 - 3, y + 2, 2, INK, bold=True)
    rect(x + 10, y + 34, w - 20, 26, NAVY)
    triangle(x + 10, y + 60, x + w - 10, y + 60, x + w - 34, y + 34, NAVY)
    rect(x + 26, y + 18, 14, 16, RED)
    rect(x + 46, y + 18, 14, 16, INK)
    rect(x + 66, y + 18, 14, 16, GOLD)
    rect(x + w - 84, y + 12, 34, 22, PAPER)
    rect(x + w - 84, y + 12, 34, 4, INK)
    rect(x + w - 78, y + 20, 8, 8, INK)
    rect(x + w - 66, y + 20, 8, 8, INK)
    for k in range(3):
        wy = y + h - 22 + k * 8
        for wx in range(x, x + w, 26):
            circle(wx + 13, wy, 7, NAVY, fill_circle=False)
            circle(wx + 13, wy, 7, NAVY, fill_circle=False)


def draw_bag_chart(x, y, w, h):
    # Rising bar chart + shopping bag.
    base = y + h - 10
    bars = [34, 52, 74, 96]
    bw = 26
    gap = 14
    bx = x + 12
    for i, bh in enumerate(bars):
        rect(bx + i * (bw + gap), base - bh, bw, bh, NAVY if i < 3 else RED)
    line(bx - 6, base + 2, bx + 4 * bw + 3 * gap + 6, base + 2, INK)
    # shopping bag on the right
    bagx = x + w - 96
    bagy = y + 8
    rect(bagx, bagy + 22, 84, 66, RED)
    rect(bagx + 8, bagy + 34, 68, 8, PAPER)
    circle(bagx + 42, bagy + 30, 20, INK, fill_circle=False)
    circle(bagx + 42, bagy + 30, 18, INK, fill_circle=False)


def draw_scales(x, y, w, h):
    # Scales of justice.
    cx = x + w // 2
    base = y + h - 8
    rect(cx - 34, base, 68, 8, INK)
    vline(cx, y + 14, base, INK, 4)
    circle(cx, y + 10, 6, GOLD)
    line(cx - 62, y + 34, cx + 62, y + 34, INK)
    line(cx - 62, y + 34, cx, y + 14, INK)
    line(cx + 62, y + 34, cx, y + 14, INK)
    triangle(cx - 84, y + 34, cx - 40, y + 34, cx - 62, y + 66, NAVY)
    triangle(cx + 40, y + 34, cx + 84, y + 34, cx + 62, y + 66, NAVY)
    rect(cx - 62, y + 34, 2, 2, NAVY)
    rect(cx + 60, y + 34, 2, 2, NAVY)


def draw_page():
    fill(PAPER)
    # Masthead
    text('THE WORLD TODAY', (W - text_w('THE WORLD TODAY', 7)) // 2, 34, 7, INK, bold=True)
    hline(28, 996, 116, INK, 3)
    center('SATURDAY, 28 NOVEMBER 2026', 130, 2, INK, bold=True)
    hline(28, 996, 160, RED, 4)

    # --- Lead story: Netanyahu (top left) ---
    text('ISRAEL - POLITICS', 28, 184, 2, RED, bold=True)
    para('NETANYAHU OFFERS RIVAL FIRST TURN IN UNITY GOVERNMENT',
         28, 212, 612, 4, INK)
    para('At risk of losing power, the prime minister says he would let '
         'Gadi Eisenkot lead a rotation government first, as the former '
         'army chief closes in on a coalition to oust him.',
         28, 336, 612, 2, INK)
    draw_building(120, 470, 420, 84)

    # --- Tanker (top right) ---
    vline(652, 184, 556, INK, 1)
    text('GULF OF OMAN - U.S. FORCES', 672, 184, 2, RED, bold=True)
    para('U.S. DISABLES TANKER TRYING TO BREAK IRAN BLOCKADE',
         672, 212, 324, 3, INK)
    para('American forces stop a Palau-flagged ship accused of running '
         'the blockade after warnings, as tensions with Tehran rise.',
         672, 330, 324, 2, INK)
    draw_ship(700, 470, 268, 84)

    hline(28, 996, 574, INK, 2)

    # --- Black Friday (bottom left) ---
    text('UNITED STATES - ECONOMY', 28, 598, 2, RED, bold=True)
    para('BLACK FRIDAY ONLINE SALES HIT A RECORD $13.1 BILLION',
         28, 626, 468, 3, INK)
    para('Spending rises 11% as shoppers buy toys and AI gadgets, '
         'topping forecasts while inflation weighs on holiday budgets.',
         28, 742, 468, 2, INK)
    draw_bag_chart(60, 830, 400, 130)

    # --- Kenya (bottom right) ---
    vline(512, 598, 972, INK, 1)
    text('KENYA - JUSTICE', 532, 598, 2, RED, bold=True)
    para('CULT LEADER CONVICTED OVER 123 STARVATION DEATHS',
         532, 626, 464, 3, INK)
    para('A court finds Paul Mackenzie guilty of manslaughter in the '
         'Shakahola forest case.',
         532, 742, 464, 2, INK)
    draw_scales(620, 830, 300, 130)

    hline(28, 996, 988, INK, 1)
    center('FOUR STORIES VERIFIED FROM REUTERS AND BBC REPORTS', 1000, 1, GREY)


def write_png(path):
    raw = b''.join(b'\x00' + bytes(buf[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))
    comp = zlib.compress(raw, 6)

    def chunk(tag, data):
        c = struct.pack('>I', len(data)) + tag + data
        return c + struct.pack('>I', zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0)
    png = (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr)
           + chunk(b'IDAT', comp) + chunk(b'IEND', b''))
    with open(path, 'wb') as f:
        f.write(png)
    os.chmod(path, 0o644)


def main():
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    os.makedirs(out_dir, exist_ok=True)
    draw_page()
    write_png(os.path.join(out_dir, 'entry.png'))


if __name__ == '__main__':
    main()
