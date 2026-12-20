"""Exercise the Pygame event and drawing code without opening a visible window."""

import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"
import pygame as pg
from main import App, logical_position, viewport
from view import PLAY, PAUSE, HOME, MUTE


class AppTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pg.init()
        pg.display.set_mode((960, 600))

    @classmethod
    def tearDownClass(cls):
        pg.quit()

    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.app = App(Path(temp.name)/"best.json")

    def click(self, box):
        self.app.handle(pg.event.Event(pg.MOUSEBUTTONDOWN, button=1), box.center)

    def key(self, key):
        self.app.handle(pg.event.Event(pg.KEYDOWN, key=key), (0, 0))

    def test_frame_rate_independence(self):
        results = []
        for fps in (30, 60, 120):
            self.app.game.start()
            for i in range(3*fps):
                # Boost every 19/30 seconds, close to a full up/down cycle.
                if i % (fps*19//30) == 0:
                    self.key(pg.K_SPACE)
                self.app.tick(1/fps)
            g = self.app.game
            self.assertEqual(g.state, "playing")
            results.append((g.y, g.vy, g.distance))
        self.assertEqual(results[0], results[1])
        self.assertEqual(results[0], results[2])

    def test_controls_and_focus(self):
        self.click(MUTE)
        self.assertTrue(self.app.audio.muted)
        self.click(PLAY)
        self.assertEqual(self.app.game.state, "playing")
        self.click(PAUSE)
        self.assertEqual(self.app.game.state, "paused")
        self.key(pg.K_p)
        self.assertEqual(self.app.game.state, "playing")
        self.app.handle(pg.event.Event(pg.WINDOWFOCUSLOST), (0, 0))
        self.assertEqual(self.app.game.state, "paused")
        self.click(HOME)
        self.assertEqual(self.app.game.state, "menu")

    def test_all_screens_and_retry(self):
        app = self.app
        for state in ("menu", "playing", "paused", "over"):
            self.assertEqual(app.game.state, state)
            self.assertEqual(app.draw((0, 0)).get_size(), (480, 300))
            if state == "menu":
                self.key(pg.K_SPACE)
            elif state == "playing":
                self.key(pg.K_p)
            elif state == "paused":
                self.click(PLAY)
                for _ in range(120):
                    app.tick(1/60)
        self.click(PLAY)
        self.assertEqual(app.game.state, "playing")
        self.assertEqual(app.game.score, 0)

    def test_window_resize(self):
        box = viewport(pg.Surface((810, 810)))
        self.assertEqual(logical_position(box.center, box)[0], 240)
        self.assertLess(logical_position((0, 0), box)[1], 0)

    def test_high_score_on_exit_and_relaunch(self):
        self.app.action()
        self.app.game.score = 17
        self.app.handle(pg.event.Event(pg.QUIT), (0, 0))
        self.assertFalse(self.app.running)
        self.assertEqual(App(self.app.path).best, 17)
