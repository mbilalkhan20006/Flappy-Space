"""Sprites, bitmap lettering and station gates for Flappy Space."""

import math
from functools import lru_cache
from random import Random

import pygame as pg
from scenery import rect, circle, poly, line
from game import HEIGHT

INK = "#090e29"
WHITE = "#f5fcff"
CYAN = "#52f8ff"
GOLD = "#ffd95b"

# Each number encodes five pixels in one row of a letter.
GLYPHS = {
    "A": [14,17,17,31,17,17,17], "B": [30,17,17,30,17,17,30],
    "C": [15,16,16,16,16,16,15], "D": [30,17,17,17,17,17,30],
    "E": [31,16,16,30,16,16,31], "F": [31,16,16,30,16,16,16],
    "G": [15,16,16,23,17,17,15], "H": [17,17,17,31,17,17,17],
    "I": [31,4,4,4,4,4,31], "J": [7,2,2,2,2,18,12],
    "K": [17,18,20,24,20,18,17], "L": [16,16,16,16,16,16,31],
    "M": [17,27,21,21,17,17,17], "N": [17,25,21,19,17,17,17],
    "O": [14,17,17,17,17,17,14], "P": [30,17,17,30,16,16,16],
    "Q": [14,17,17,17,21,18,13], "R": [30,17,17,30,20,18,17],
    "S": [15,16,16,14,1,1,30], "T": [31,4,4,4,4,4,4],
    "U": [17,17,17,17,17,17,14], "V": [17,17,17,17,17,10,4],
    "W": [17,17,17,21,21,21,10], "X": [17,17,10,4,10,17,17],
    "Y": [17,17,10,4,4,4,4], "Z": [31,1,2,4,8,16,31],
    "0": [14,17,19,21,25,17,14], "1": [4,12,4,4,4,4,14],
    "2": [14,17,1,2,4,8,31], "3": [30,1,1,14,1,1,30],
    "4": [2,6,10,18,31,2,2], "5": [31,16,16,30,1,1,30],
    "6": [14,16,16,30,17,17,14], "7": [31,1,2,4,8,8,8],
    "8": [14,17,17,14,17,17,14], "9": [14,17,17,15,1,1,14],
    "/": [1,1,2,4,8,16,16], "-": [0,0,0,31,0,0,0],
    "+": [0,4,4,31,4,4,0], ".": [0,0,0,0,0,0,4], " ": [0]*7,
    "!": [4,4,4,4,4,0,4], ":": [0,4,4,0,4,4,0],
}


@lru_cache(maxsize=180)
def letters(text, scale, color):
    s = pg.Surface(((len(text)*6-1)*scale, 7*scale), pg.SRCALPHA)
    for i, char in enumerate(text):
        for row, bits in enumerate(GLYPHS[char]):
            for col in range(5):
                if bits & (16 >> col):
                    rect(s, color, ((i*6+col)*scale, row*scale, scale, scale))
    return s


def label(screen, text, x, y, scale=1, color=WHITE, shadow=True):
    image = letters(text, scale, color)
    left = x-image.get_width()//2
    if shadow:
        screen.blit(letters(text, scale, INK), (left, y+scale))
    screen.blit(image, (left, y))


def logo():
    """Build a slanted, two-tone arcade title from the bitmap alphabet."""
    s = pg.Surface((382, 56), pg.SRCALPHA)
    for word, x, colors in [
        ("FLAPPY", 5, ["#ffffff", "#bffaff", "#6ce8fa", "#3897d6", "#224ca5"]),
        ("SPACE", 214, ["#fff8ba", "#ffda59", "#ffa13f", "#f36a32", "#a32d5b"])
    ]:
        glyph = letters(word, 5, WHITE)
        for off, size, solid in [(5, 4, INK), (4, 2, colors[4]), (2, 1, colors[3]), (0, 0, None)]:
            for yy in range(35):
                fill = solid or colors[0 if yy < 15 else 1 if yy < 25 else 2]
                for xx in range(glyph.get_width()):
                    if glyph.get_at((xx, yy)).a:
                        left = x+xx+(xx//30)*2+(34-yy)//4
                        rect(s, fill, (left-size, yy+5+off-size, size*2+3, size*2+1))
    return s


def rocket(frame):
    """A white scout ship with swept red fins, a glass canopy and an animated jet."""
    s = pg.Surface((56, 27), pg.SRCALPHA)
    for length, h, color in [(20, 5, "#ff5738"), (16, 4, "#ffac38"), (11, 2, "#fff5aa")]:
        end = 22-length + [0, 3, 1, 5][frame]
        poly(s, color, [(24, 13-h), (15, 13-h+1), (end+3, 12), (end, 13),
                        (end+5, 14), (16, 13+h-1), (24, 13+h)])
    for sign in (-1, 1):
        def fin(coords, paint):
            poly(s, paint, [(x, 13+sign*y) for x, y in coords])
        fin([(22, 12), (23, 5), (28, 2), (39, 6), (29, 12)], INK)
        fin([(24, 10), (25, 5), (33, 6), (28, 10)], "#ff464c")
        fin([(24, 10), (24, 8), (29, 8), (27, 10)], "#ff9a6a")
    rect(s, INK, (20, 7, 9, 13))
    rect(s, "#727ca7", (22, 9, 4, 9))
    rect(s, WHITE, (22, 9, 3, 2))
    poly(s, INK, [(25, 6), (30, 4), (41, 4), (48, 7), (54, 12),
                  (54, 14), (48, 19), (41, 22), (30, 22), (25, 20)])
    poly(s, "#96aed7", [(27, 7), (31, 6), (41, 6), (47, 9), (52, 13),
                        (47, 17), (40, 20), (31, 20), (27, 19)])
    poly(s, WHITE, [(27, 7), (31, 6), (41, 6), (47, 9), (50, 13),
                    (43, 16), (31, 17), (27, 16)])
    poly(s, "#ff434e", [(46, 8), (52, 13), (46, 18), (47, 13)])
    line(s, "#ffac7f", (47, 10), (50, 12))
    rect(s, "#fb4049", (29, 7, 2, 12))
    rect(s, "#bf3051", (29, 17, 2, 3))
    circle(s, INK, (39, 12), 6)
    circle(s, "#2470ae", (39, 12), 4)
    circle(s, "#40edff", (38, 11), 3)
    rect(s, WHITE, (37, 9, 2, 2))
    rect(s, INK, (24, 12, 9, 4))
    rect(s, "#ff674d", (24, 13, 8, 2))
    return s


def star(screen, x, y, size=8, active=True):
    def shape(r, color):
        points = []
        for i in range(10):
            a = math.pi*i/5
            d = r if i % 2 == 0 else r*.54
            points.append((round(x+math.sin(a)*d), round(y-math.cos(a)*d)))
        poly(screen, color, points)
    shape(size+2, "#522150" if active else INK)
    shape(size, "#ff9638" if active else "#464879")
    if active:
        shape(size-1, GOLD)
        rect(screen, "#fffcd2", (x-1, y-size//3, 2, max(2, size//2)))


def pillar(style):
    """Build a station segment with its docking lights at the top."""
    s = pg.Surface((44, HEIGHT), pg.SRCALPHA)
    rng = Random(style)
    rect(s, INK, (4, 16, 36, HEIGHT))
    for x, w, color in [(6, 32, "#42457a"), (7, 3, "#827fb7"), (11, 15, "#575b94"),
                        (27, 4, "#323564"), (34, 3, "#222653")]:
        rect(s, color, (x, 20, w, HEIGHT))
    for y in range(24, HEIGHT, 43):
        rect(s, INK, (5, y, 34, 3))
        rect(s, "#9191c5", (7, y+3, 20, 1))
        rect(s, "#272854", (12, y+8, 15, 29))
        for k in range(4):
            rect(s, "#464779", (14, y+10+7*k, 11, 4))
        rect(s, "#94a6da", (8, y+5, 2, 2))
        rect(s, "#96a2ce", (8, y+37, 2, 2))
        rect(s, CYAN, (30, y+rng.randint(6, 27), 2, 9))
    rect(s, INK, (0, 0, 44, 24), border_radius=4)
    rect(s, "#626eab", (2, 2, 40, 19), border_radius=2)
    rect(s, "#adb7e1", (4, 2, 36, 2))
    rect(s, "#353362", (3, 16, 38, 5))
    rect(s, INK, (5, 7, 34, 10))
    for x in range(6, 34, 7):
        poly(s, "#ff9453", [(x, 15), (x+4, 9), (x+8, 9), (x+4, 15)])
    rect(s, "#2494c4", (8, 1, 28, 5))
    rect(s, CYAN, (9, 1, 26, 3))
    rect(s, WHITE, (10, 1, 24, 1))
    return s
