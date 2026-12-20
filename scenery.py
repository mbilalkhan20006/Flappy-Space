"""Original pixel art. The expensive parts of the sky are built just once."""

import math
from random import Random
import pygame as pg
from game import WIDTH as W, HEIGHT as H

rect, circle, poly, line = pg.draw.rect, pg.draw.circle, pg.draw.polygon, pg.draw.line


def layer():
    return pg.Surface((W, H), pg.SRCALPHA)


def sparkle(surface, x, y, r, color):
    line(surface, color, (x-r, y), (x+r, y))
    line(surface, color, (x, y-r-1), (x, y+r+1))
    if r >= 3:
        rect(surface, color, (x-1, y-1, 3, 3))


def sky():
    result = layer()
    stops = [(0, "#070c29"), (74, "#131744"), (148, "#242363"),
             (208, "#4a328d"), (251, "#a154bb"), (300, "#ff879f")]
    for (a, first), (b, last) in zip(stops, stops[1:]):
        for y in range(a, b):
            color = pg.Color(first).lerp(pg.Color(last), (y-a)/(b-a))
            line(result, color, (0, y), (W, y))
    rng = Random(19)
    for i in range(4):
        mist = layer()
        for j in range(500):
            x = rng.randrange(-10, W+10)
            y = int(199 - .33*x + 22*math.sin(x/66) + rng.gauss(0, 18-i*3))
            circle(mist, (108, 89, 238, 14), (x, y), rng.randrange(2, 16))
        result.blit(mist, (0, 0))
    for i in range(770):
        x, y = rng.randrange(W), rng.randrange(267)
        result.set_at((x, y), rng.choice(["#6867aa", "#58558e", "#d2bafb", "#7771bd"]))
    for i in range(220):
        x = rng.randrange(W)
        y = int(199 - .33*x + 22*math.sin(x/66) + rng.gauss(0, 13))
        if 0 <= y < H:
            result.set_at((x, y), "#9288cd")
    return result


def planet(radius, rings):
    """Light the upper left of a striped planet, with a tilted orbital ring."""
    s = pg.Surface((radius*4, radius*4), pg.SRCALPHA)
    c = radius*2
    rng = Random(41)
    if rings:
        colors = ["#ffebba", "#ffb585", "#fc807a", "#dd536e", "#a13a76", "#652974", "#381f62"]
    else:
        colors = ["#c0fffa", "#67e8ff", "#32b5ed", "#3f78df", "#3951bf", "#2f3088", "#201e65"]
    for r in range(c, radius, -1):
        circle(s, (160, 114, 255, int(42*(2-r/radius)**2)), (c, c), r)

    def ring(front):
        for x in range(-c, c):
            for y in range(-radius, radius):
                u, v = .95*x - .31*y, .31*x + .95*y
                if (v >= 0) == front:
                    d = math.hypot(u, v*4.25)/radius
                    if 1.25 < d < 1.77 or 1.82 < d < 1.88:
                        color = "#ffb292" if front else "#bc679e"
                        if d < 1.38:
                            color = "#eb7492" if front else "#894487"
                        if 1.56 < d < 1.77 or d > 1.82:
                            color = "#ffdfad" if front else "#ec8f99"
                        s.set_at((x+c, y+c), color)

    if rings:
        ring(False)
    bands = [rng.choice([0, 0, 0, 1, -1]) for _ in range(c+3)]
    for y in range(-radius, radius+1):
        for x in range(-radius, radius+1):
            u, v = x/radius, y/radius
            if u*u+v*v > 1:
                continue
            z = math.sqrt(max(0, 1-u*u-v*v))
            light = -.57*u - .76*v + .28*z
            stripe = int((.31*x+.95*y-2*z+radius)/3)
            shade = int(3.9-3.5*light) + bands[stripe]
            if z < .28 and light > .12:
                shade = 0
            s.set_at((x+c, y+c), colors[max(0, min(shade, 6))])
    if rings:
        ring(True)
    else:
        for x, y, r in [(-7, -3, 4), (1, -8, 2), (-3, 5, 2), (8, 6, 3)]:
            circle(s, "#527ddd", (c+x, c+y+1), r)
            circle(s, "#394fba", (c+x, c+y), r)
    return s


def terrain():
    s = layer()
    rng = Random(49)
    # A seamless strip of distant ridges and a small research outpost.
    for i, (base, color, rim) in enumerate([(253, "#66358b", "#ed83bd"),
                                             (268, "#382164", "#ac58ac"),
                                             (287, "#151438", "#592d76")]):
        for x in range(W):
            wave = x * math.tau / W
            y = base + int(7*math.sin(3*wave+i) + 5*math.sin(8*wave+2*i)
                           + 2*math.sin(15*wave+i) + rng.randint(0, 2))
            line(s, color, (x, y), (x, H))
            line(s, rim, (x, y), (x, y+rng.randrange(3)))
        if i == 1:
            for x, y, size in [(52, 262, 18), (80, 267, 12), (384, 269, 9)]:
                circle(s, "#302060", (x, y), size)
                pg.draw.arc(s, "#c467b6", (x-size, y-size, size*2, size*2), 0, 3.13, 2)
                rect(s, "#21184c", (x-size-2, y-5, size*2+4, 22))
                for j in range(-size+3, size, 5):
                    rect(s, "#ffbda3", (x+j, y-3, 2, 2))
            for x, h in [(23, 29), (29, 19), (97, 44), (373, 25), (412, 39)]:
                rect(s, "#261c51", (x, 274-h, 2, h+5))
                rect(s, "#261c51", (x-2, 279-h, 6, 3))
                rect(s, "#fc7e9c", (x, 272-h, 2, 2))
    return s


class Landscape:
    def __init__(self):
        self.sky = sky()
        self.planets = [(planet(39, True), 396, 135), (planet(16, False), 61, 111)]
        self.ground = terrain()
        rng = Random(8)
        self.lights = [(rng.randrange(W), rng.randrange(9, 241)) for _ in range(57)]

    def draw(self, screen, distance, time):
        screen.blit(self.sky, (0, 0))
        for i, (x, y) in enumerate(self.lights):
            x = int(x-distance*(.04 + .02*(i % 4))) % W
            phase = math.sin(time*2 + i*1.7)
            if phase > -.5:
                sparkle(screen, x, y, 1 + int(phase > .85), "#fff5df" if phase > .4 else "#aba8f1")
        for p, x, y in self.planets:
            x = (x - int(distance*.025)+80) % (W+160)-80
            screen.blit(p, p.get_rect(center=(x, y)))
        offset = int(distance*.18) % W
        screen.blit(self.ground, (-offset, 0))
        screen.blit(self.ground, (W-offset, 0))
