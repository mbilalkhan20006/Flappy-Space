"""Tests for the flight rules. Run from the project folder with unittest discovery."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from game import Flight, Gate, HEIGHT, PLAYER_X, RADIUS, LIFT, STEP, read_best, write_best


class FlightTests(unittest.TestCase):
    def setUp(self):
        self.game = Flight(seed=21)
        self.game.start()

    def test_boost_and_gravity(self):
        g = self.game
        self.assertEqual(g.vy, LIFT)
        g.update()
        self.assertLess(g.y, HEIGHT/2)
        self.assertGreater(g.vy, LIFT)
        g.flap()
        self.assertEqual(g.vy, LIFT)

    def test_no_input_ends_run(self):
        for _ in range(round(2/STEP)):
            self.game.update()
        self.assertEqual(self.game.state, "over")

    def test_pause_and_resume(self):
        g = self.game
        g.pause()
        before = (g.y, g.vy, g.gates[0].x)
        for _ in range(500):
            g.flap()
            g.update()
        self.assertEqual((g.y, g.vy, g.gates[0].x), before)
        g.pause()
        g.update()
        self.assertNotEqual(g.y, before[0])

    def test_both_caps_and_rounded_corner(self):
        gate = Gate(PLAYER_X, 150, 100, 0)
        self.assertTrue(gate.touches(gate.top+RADIUS))
        self.assertTrue(gate.touches(gate.bottom-RADIUS))
        self.assertFalse(gate.touches(150))
        gate.x += 22 + RADIUS-1
        self.assertFalse(gate.touches(gate.top+RADIUS-1))

    def test_crash_does_not_score(self):
        g = self.game
        g.gates[0].x = PLAYER_X
        g.y = g.gates[0].top
        self.assertEqual(g.update(), ["crash"])
        self.assertEqual(g.score, 0)

    def test_one_point_and_one_star_per_gate(self):
        g = self.game
        g.gates[0].x = PLAYER_X+2
        g.vy = -70
        events = []
        for _ in range(53):
            events.extend(g.update())
        self.assertEqual(events, ["star", "point"])
        self.assertEqual((g.stars, g.score), (1, 1))

    def test_fifth_star_and_one_use_shield(self):
        g = self.game
        g.charge = g.stars = 4
        g.gates[0].x = PLAYER_X
        self.assertEqual(g.update(), ["shield"])
        self.assertTrue(g.shield)
        g.y = g.gates[0].top
        self.assertEqual(g.update(), ["save"])
        self.assertTrue(g.gates[0].safe)
        self.assertFalse(g.shield)
        g.y, g.vy = 10, -25
        self.assertEqual(g.update(), ["crash"])

    def test_shield_rebounds_from_each_edge(self):
        for y in (5, HEIGHT-5):
            g = self.game
            g.charge = 5
            g.y = y
            self.assertEqual(g.update(), ["save"])
            self.assertTrue(RADIUS < g.y < HEIGHT-RADIUS)
            self.assertEqual(g.state, "playing")

    def test_restart_clears_run(self):
        g = self.game
        g.score, g.charge, g.stars = 20, 5, 7
        g.start()
        self.assertEqual((g.score, g.charge, g.stars), (0, 0, 0))
        self.assertEqual(len(g.gates), 1)
        self.assertEqual(g.speed, 100)

    def test_100_gates_with_scripted_boosts(self):
        # Use only the same boost available to a player, once per decision.
        g = self.game
        for _ in range(180*120):
            gate = next(k for k in g.gates if k.x > PLAYER_X-20)
            if g.vy >= 0 and g.y > gate.center+11:
                g.flap()
            g.update()
            self.assertLessEqual(len(g.gates), 4)
            self.assertGreaterEqual(g.gates[-1].gap, 86)
            if g.state == "over" or g.score == 100:
                break
        self.assertEqual(g.score, 100)
        self.assertEqual(g.speed, 148)


class RecordTests(unittest.TestCase):
    def test_saved_score_round_trip(self):
        with TemporaryDirectory() as folder:
            path = Path(folder)/"best.json"
            self.assertEqual(read_best(path), 0)
            self.assertTrue(write_best(path, 11))
            self.assertEqual(read_best(path), 11)

    def test_invalid_file(self):
        with TemporaryDirectory() as folder:
            path = Path(folder)/"best.json"
            for data in ('{', '[]', '{"best": -1}', '{"best": true}', '{"best": "3"}'):
                path.write_text(data, encoding="utf-8")
                self.assertEqual(read_best(path), 0)

    def test_unwritable_location(self):
        with TemporaryDirectory() as folder:
            self.assertFalse(write_best(Path(folder)/"missing"/"best.json", 5))
