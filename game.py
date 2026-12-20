"""The rules of Flappy Space. This module has no graphics or audio dependencies."""

from dataclasses import dataclass
import json
from pathlib import Path
import random

WIDTH, HEIGHT = 480, 300
PLAYER_X, RADIUS = 108, 11
GRAVITY, LIFT = 475, -151
GATE_WIDTH, SPACING = 44, 178
STARS_FOR_SHIELD = 5
STEP = 1 / 120  # Each update simulates exactly this many seconds.


@dataclass
class Gate:
    x: float
    center: int
    gap: int
    style: int
    passed: bool = False
    collected: bool = False
    safe: bool = False

    @property
    def top(self):
        return self.center - self.gap // 2

    @property
    def bottom(self):
        return self.center + self.gap // 2

    def touches(self, y):
        """Distance from the player's center to the closest point on either cap."""
        dx = max(0, abs(PLAYER_X - self.x) - GATE_WIDTH / 2)
        dy = max(0, min(y - self.top, self.bottom - y))
        return dx * dx + dy * dy <= RADIUS * RADIUS


def read_best(path: Path):
    try:
        value = json.loads(path.read_text(encoding="utf-8"))["best"]
        if type(value) is int and 0 <= value < 1_000_000_000:
            return value
    except (OSError, ValueError, TypeError, KeyError):
        pass
    return 0


def write_best(path: Path, score: int):
    """Replace the previous file only after the new one has been written."""
    temp = path.with_suffix(".tmp")
    try:
        temp.write_text(json.dumps({"best": score}), encoding="utf-8")
        temp.replace(path)
        return True
    except OSError:
        return False  # A read-only folder should never stop a flight.


class Flight:
    def __init__(self, seed=None):
        self.rng = random.Random(seed)
        self.state = "menu"
        self.y = HEIGHT / 2
        self.vy = 0
        self.distance = 0
        self.score = 0
        self.stars = 0
        self.charge = 0
        self.gates = []
        self.last_center = 150

    @property
    def speed(self):
        return 100 + min(48, self.score * 2)

    @property
    def shield(self):
        return self.charge == STARS_FOR_SHIELD

    def start(self):
        self.__init__(self.rng.getrandbits(64))
        self.state = "playing"
        self.add_gate(398)
        self.flap()

    def flap(self):
        if self.state == "playing":
            self.vy = LIFT

    def pause(self):
        if self.state == "playing":
            self.state = "paused"
        elif self.state == "paused":
            self.state = "playing"

    def add_gate(self, x):
        if self.gates:
            low = max(83, self.last_center - 62)
            high = min(HEIGHT - 83, self.last_center + 62)
            self.last_center = self.rng.randint(low, high)
        gap = 112 - 2 * min(13, self.score // 2)
        self.gates.append(Gate(x, self.last_center, gap, self.rng.randrange(5)))

    def hit(self, events, gate=None):
        if not self.shield:
            self.state = "over"
            events.append("crash")
            return
        self.charge = 0
        if gate:
            # The shield carries the rocket safely through this entire gate.
            gate.safe = True
            self.y = gate.center
            self.vy = -55
        elif self.y < HEIGHT / 2:
            self.y, self.vy = RADIUS + 4, 35
        else:
            self.y, self.vy = HEIGHT - RADIUS - 4, LIFT
        events.append("save")

    def update(self):
        """Advance one fixed step. Return events for the UI and sound system."""
        events = []
        if self.state != "playing":
            return events
        self.vy = min(self.vy + GRAVITY * STEP, 220)
        self.y += self.vy * STEP
        dx = self.speed * STEP
        self.distance += dx
        for gate in self.gates:
            gate.x -= dx
        if self.gates[-1].x < WIDTH + 30 - SPACING:
            self.add_gate(self.gates[-1].x + SPACING)
        if self.gates[0].x < -35:
            self.gates.pop(0)

        if self.y <= RADIUS or self.y >= HEIGHT - RADIUS:
            self.hit(events)
            return events

        for gate in self.gates:
            if not gate.safe and gate.touches(self.y):
                self.hit(events, gate)
                return events
            # Each star and each gate can be counted only once.
            distance_sq = (gate.x - PLAYER_X)**2 + (gate.center - self.y)**2
            if not gate.collected and distance_sq <= 17**2:
                gate.collected = True
                self.stars += 1
                was_ready = self.shield
                self.charge = min(STARS_FOR_SHIELD, self.charge + 1)
                events.append("shield" if self.shield and not was_ready else "star")
            if not gate.passed and gate.x + GATE_WIDTH / 2 < PLAYER_X - RADIUS:
                gate.passed = True
                self.score += 1
                events.append("point")
        return events

