"""Draw the flight, its instrument panel and menus at a fixed pixel resolution."""

import math
import random

import pygame as pg
from game import WIDTH, HEIGHT, PLAYER_X, STARS_FOR_SHIELD
from scenery import Landscape, sparkle, layer
from art import INK, WHITE, GOLD, CYAN, label, logo, rocket, star, pillar, rect, circle, poly, line

MID = WIDTH // 2
PLAY = pg.Rect(155, 186, 170, 32)
MUTE = pg.Rect(445, 8, 26, 24)
PAUSE = pg.Rect(414, 8, 26, 24)
HOME = pg.Rect(196, 230, 88, 19)


def panel(screen, box, color="#191b46", edge="#6168ad"):
    box = pg.Rect(box)
    rect(screen, INK, box.move(0, 2), border_radius=6)
    rect(screen, INK, box, border_radius=6)
    rect(screen, edge, box.inflate(-4, -4), border_radius=4)
    rect(screen, color, box.inflate(-6, -6), border_radius=3)


def button(screen, text, mouse):
    color = "#fff194" if PLAY.collidepoint(mouse) else GOLD
    panel(screen, PLAY, "#ed8333", "#ffd245")
    rect(screen, color, PLAY.inflate(-6, -10).move(0, -2), border_radius=3)
    line(screen, "#fffbc1", (162, 189), (317, 189), 2)
    label(screen, text, MID, PLAY.y+8, 2, INK, False)


def trophy(s, x, y):
    rect(s, "#fdaa37", (x-7, y-5, 15, 7), 2, border_radius=2)
    rect(s, GOLD, (x-4, y-6, 9, 10), border_radius=3)
    rect(s, GOLD, (x-1, y+2, 3, 5))
    rect(s, GOLD, (x-4, y+6, 9, 2))
    rect(s, WHITE, (x-3, y-5, 2, 4))


def toolbar(s, mouse, muted, playing):
    panel(s, MUTE, "#404078" if MUTE.collidepoint(mouse) else "#191b46")
    rect(s, WHITE, (451, 18, 4, 5))
    poly(s, WHITE, [(453, 18), (457, 14), (457, 26), (453, 22)])
    if muted:
        line(s, "#ff806a", (460, 18), (464, 22), 2)
        line(s, "#ff806a", (460, 22), (464, 18), 2)
    else:
        for r in (4, 7):
            pg.draw.arc(s, CYAN, (457-r, 20-r, 2*r, 2*r), -.9, .9, 1)
    if playing:
        panel(s, PAUSE, "#404078" if PAUSE.collidepoint(mouse) else "#191b46")
        for x in (422, 429):
            rect(s, WHITE, (x, 15, 3, 10))


class View:
    def __init__(self):
        self.surface = pg.Surface((WIDTH, HEIGHT))
        self.space = Landscape()
        self.logo = logo()
        self.ships = [rocket(i) for i in range(4)]
        self.lower = [pillar(i) for i in range(5)]
        self.upper = [pg.transform.flip(p, False, True) for p in self.lower]
        self.veil = layer()
        self.veil.fill((6, 7, 34, 136))
        self.particles = []
        self.time = 0
        self.notice = ""
        self.timer = 0

    def effect(self, event, y):
        if event in ("star", "shield", "save", "crash"):
            colors = [CYAN, WHITE] if event in ("save", "shield") else [GOLD, WHITE, "#ff6d45"]
            for _ in range(18):
                self.particles.append([PLAYER_X, y, random.uniform(-70, 70),
                                       random.uniform(-70, 70), .42, random.choice(colors)])
        if event in ("shield", "save"):
            self.notice = "SHIELD READY" if event == "shield" else "SHIELD USED"
            self.timer = 1.05

    def advance(self, dt):
        self.time += dt
        self.timer -= dt
        for p in self.particles:
            p[0] += p[2]*dt
            p[1] += p[3]*dt
            p[4] -= dt
        self.particles = [p for p in self.particles if p[4] > 0]

    def menu(self, best, mouse):
        s, t = self.surface, self.time
        panel(s, (9, 8, 83, 24))
        trophy(s, 22, 19)
        label(s, f"BEST {best}", 59, 17, color=GOLD)
        s.blit(self.logo, (MID-191, 32+round(2*math.sin(t*2))))
        for x, y in [(46, 53), (428, 78), (345, 28), (126, 90)]:
            sparkle(s, x, y, 3, "#fffab5")
        y = 129 + round(4*math.sin(t*3))
        for i in range(34):
            d = (i*23+t*104) % 137
            x = int(172-d)
            yy = int(y+12+d*.16+math.sin(12*i)*d*.13)
            rect(s, ["#ff7353", GOLD, "#fffda1"][i % 3], (x, yy, 3 if d < 75 else 1, 2))
        ship = pg.transform.scale_by(self.ships[int(t*11) % 4], 3)
        ship = pg.transform.rotate(ship, 9)
        s.blit(ship, ship.get_rect(center=(220, y+4)))
        button(s, "START FLIGHT", mouse)
        hint = "SPACE OR CLICK TO BOOST"
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            label(s, hint, MID+dx, 228+dy, color=INK, shadow=False)
        label(s, hint, MID, 228)
        panel(s, (138, 263, 204, 23))
        star(s, 153, 274, 6)
        label(s, "5 STARS GIVE YOU A SHIELD", MID+9, 271, color=WHITE)

    def flight(self, game):
        s, t = self.surface, self.time
        for gate in game.gates:
            x = round(gate.x)
            s.blit(self.upper[gate.style], (x-22, gate.top-HEIGHT))
            s.blit(self.lower[gate.style], (x-22, gate.bottom))
            if not gate.collected:
                star(s, x, gate.center, 7+round(math.sin(t*5)))
                if math.sin(t*5) > .1:
                    sparkle(s, x+7, gate.center-8, 1, WHITE)
        y = round(game.y)
        tilt = max(-30, min(24, -game.vy*.15))
        ship = pg.transform.rotate(self.ships[int(t*14) % 4], tilt)
        angle = math.radians(tilt)
        center = (PLAYER_X-round(10*math.cos(angle)), y+round(10*math.sin(angle)))
        for i in range(9):
            d = 30 + (t*95+i*7) % 29
            x = PLAYER_X - d*math.cos(angle)
            yy = y + d*math.sin(angle) + math.sin(i*8.5+t*9)*4
            rect(s, GOLD if i % 3 == 0 else "#ff7553", (x, yy, 2, 1))
        s.blit(ship, ship.get_rect(center=center))
        if game.shield:
            circle(s, CYAN, (PLAYER_X, y), 21, 1)
            pg.draw.arc(s, WHITE, (PLAYER_X-20, y-20, 40, 40), 1.7, 2.6, 2)
        for x, y, _, _, life, color in self.particles:
            rect(s, color, (x, y, 2, 2))
        if game.state == "playing":
            panel(s, (9, 8, 85, 24), edge=CYAN if game.shield else "#6168ad")
            for i in range(STARS_FOR_SHIELD):
                star(s, 21+i*15, 19, 6, i < game.charge)
            score_width = max(48, len(str(game.score))*18+16)
            panel(s, (MID-score_width//2, 6, score_width, 35))
            label(s, str(game.score), MID, 12, 3)
            if self.timer > 0:
                panel(s, (193, 48, 94, 19))
                label(s, self.notice, MID, 54, color=CYAN)

    def results(self, game, best, record, mouse, saved):
        s = self.surface
        paused = game.state == "paused"
        s.blit(self.veil, (0, 0))
        panel(s, (117, 43, 246, 217), "#17183e", "#898ae1")
        label(s, "PAUSED" if paused else "FLIGHT OVER", MID, 63, 3, WHITE if paused else "#ffad6a")
        line(s, "#494980", (139, 98), (340, 98))
        for x, name, value, color in [(172, "SCORE", game.score, WHITE),
                                       (240, "STARS", game.stars, GOLD),
                                       (308, "BEST", best, CYAN)]:
            label(s, name, x, 111, color=color)
            label(s, str(value), x, 126, 2)
        if paused:
            caption = "PRESS P OR SPACE TO RESUME"
        elif not saved:
            caption = "BEST KEPT FOR THIS SESSION"
        elif record:
            caption = "NEW PERSONAL BEST!"
        else:
            caption = "SPACE OR CLICK TO RETRY"
        label(s, caption, MID, 160, color=GOLD if record else "#c2c3fa")
        button(s, "RESUME" if paused else "RETRY", mouse)
        label(s, "MAIN MENU", MID, 236, color=GOLD if HOME.collidepoint(mouse) else WHITE)

    def draw(self, game, best, record, muted, mouse, saved=True):
        distance = game.distance if game.state != "menu" else 0
        self.space.draw(self.surface, distance, self.time)
        if game.state == "menu":
            self.menu(best, mouse)
        else:
            self.flight(game)
            if game.state != "playing":
                self.results(game, best, record, mouse, saved)
        toolbar(self.surface, mouse, muted, game.state == "playing")
        return self.surface
