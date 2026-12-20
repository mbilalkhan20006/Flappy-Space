"""Run with python main.py. Only pygame-ce and the standard library are needed."""

from array import array
import math
from pathlib import Path
import pygame as pg
from game import Flight, WIDTH, HEIGHT, STEP, read_best, write_best
from view import View, MUTE, PAUSE, HOME, PLAY
from art import rocket

SAVE_FILE = Path(__file__).with_name("best.json")


class Audio:
    """Small synthesized effects. The game also works without an audio device."""
    def __init__(self):
        self.sounds = {}
        self.muted = not pg.mixer.get_init()
        if self.muted:
            return
        rate, _, channels = pg.mixer.get_init()
        patterns = {
            "boost": (285, 410), "star": (880, 1175), "point": (659, 784),
            "shield": (660, 880, 1175, 1320), "save": (987, 784, 1175),
            "crash": (330, 247, 165, 110),
        }
        for name, notes in patterns.items():
            data = array("h")
            length = int(rate * (.039 if name == "boost" else .078))
            for note in notes:
                for i in range(length):
                    volume = math.sin(math.pi*i/length)
                    sample = math.sin(2*math.pi*i*note/rate)
                    data.extend([int(3600*volume*sample)] * channels)
            self.sounds[name] = pg.mixer.Sound(buffer=data)

    def play(self, event):
        if not self.muted:
            self.sounds[event].play()

    def toggle(self):
        if self.sounds:
            self.muted = not self.muted
            if self.muted:
                pg.mixer.stop()
            else:
                self.play("point")


class App:
    def __init__(self, save_path=SAVE_FILE):
        self.path = save_path
        self.best = read_best(save_path)
        self.saved = True
        self.game = Flight()
        self.view = View()
        self.audio = Audio()
        self.record = False
        self.cooldown = 0
        self.accumulator = 0
        self.running = True

    def finish_run(self):
        self.record = self.game.score > self.best
        if self.record:
            self.best = self.game.score
            self.saved = write_best(self.path, self.best)

    def action(self):
        if self.cooldown > 0:
            return
        if self.game.state == "paused":
            self.game.pause()
            return
        if self.game.state in ("menu", "over"):
            self.record = False
            self.view.particles.clear()
            self.view.timer = 0
            self.game.start()
        else:
            self.game.flap()
        self.audio.play("boost")

    def handle(self, event, mouse):
        if event.type == pg.QUIT:
            self.finish_run()
            self.running = False
        elif event.type == pg.WINDOWFOCUSLOST and self.game.state == "playing":
            self.game.pause()
        elif event.type == pg.KEYDOWN:
            if event.key in (pg.K_SPACE, pg.K_UP, pg.K_RETURN):
                self.action()
            elif event.key == pg.K_m:
                self.audio.toggle()
            elif event.key == pg.K_p:
                self.game.pause()
            elif event.key == pg.K_ESCAPE:
                if self.game.state == "menu":
                    self.running = False
                elif self.game.state == "over":
                    self.game = Flight()
                else:
                    self.game.pause()
        elif event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
            if MUTE.collidepoint(mouse):
                self.audio.toggle()
            elif self.game.state == "playing" and PAUSE.collidepoint(mouse):
                self.game.pause()
            elif self.game.state in ("paused", "over") and HOME.collidepoint(mouse):
                self.finish_run()
                self.game = Flight()
                self.cooldown = 0
            elif self.game.state == "paused" and not PLAY.collidepoint(mouse):
                return
            elif 0 <= mouse[0] < WIDTH and 0 <= mouse[1] < HEIGHT:
                self.action()

    def tick(self, seconds):
        self.cooldown = max(0, self.cooldown-seconds)
        if self.game.state == "paused":
            return
        self.view.advance(seconds)
        self.accumulator += seconds
        while self.accumulator + 1e-10 >= STEP:
            self.accumulator -= STEP
            for event in self.game.update():
                self.audio.play(event)
                self.view.effect(event, self.game.y)
                if event == "crash":
                    self.cooldown = .32  # Ignore the last frantic boost on impact.
                    self.finish_run()

    def draw(self, mouse):
        return self.view.draw(self.game, self.best, self.record, self.audio.muted, mouse, self.saved)


def viewport(window):
    """Preserve the aspect ratio even when the window is resized."""
    return pg.Rect(0, 0, WIDTH, HEIGHT).fit(window.get_rect())


def logical_position(position, box):
    return ((position[0]-box.x)*WIDTH//max(1, box.w),
            (position[1]-box.y)*HEIGHT//max(1, box.h))


def main():
    pg.mixer.pre_init(44100, -16, 1, 512)
    pg.init()
    try:
        desktop_w, desktop_h = pg.display.get_desktop_sizes()[0]
        scale = min(2, desktop_w*.92/WIDTH, desktop_h*.82/HEIGHT)
        window = pg.display.set_mode((int(WIDTH*scale), int(HEIGHT*scale)), pg.RESIZABLE)
        pg.display.set_caption("Flappy Space")
        pg.display.set_icon(rocket(0).subsurface((21, 0, 35, 27)))
        app = App()
        clock = pg.time.Clock()
        while app.running:
            dt = min(clock.tick(60)/1000, .1)
            box = viewport(window)
            for event in pg.event.get():
                position = getattr(event, "pos", pg.mouse.get_pos())
                app.handle(event, logical_position(position, box))
            app.tick(dt)
            window.fill("#070a20")
            frame = app.draw(logical_position(pg.mouse.get_pos(), box))
            window.blit(pg.transform.scale(frame, box.size), box.topleft)
            pg.display.flip()
    finally:
        pg.quit()


if __name__ == "__main__":
    main()
