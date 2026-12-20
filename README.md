# Flappy Space

Fly a rocket through a series of moving station gates. Every gate you clear earns one point. Aim for the gold stars in the gaps to build a shield.

![Flappy Space start screen](screenshots/01-menu.png)

## Play on Windows

Extract the ZIP first. Open the **FlappySpace** folder and double-click **Play Flappy Space.bat**. Keep the Python files together.

If Pygame is missing, install Python 3.10 or newer, open a terminal in this folder and run the following commands.

```sh
python -m pip install -r requirements.txt
python main.py
```

On macOS or Linux, use `python3` in place of `python` in a Python virtual environment. This project was tested on Windows with Python 3.14.7 and pygame-ce 2.5.8.

## Controls

| Action | Keyboard | Mouse |
| --- | --- | --- |
| Start, boost or retry | Space, Up or Enter | Left-click |
| Pause or resume | P or Esc | Pause icon or Resume button |
| Toggle sound | M | Speaker icon |
| Leave a finished run | Esc | Main Menu |
| Quit | Esc on the start screen | Close the window |

Each tap gives the rocket a short upward boost. Release and tap again as the rocket drops. Try tapping about every 0.6 seconds to stay near the same height. Tap sooner to climb, or wait a little longer to descend. The game pauses when the window loses focus.

The five stars at the top left show your shield charge. With all five lit, a blue ring protects the rocket from one impact with a gate or the screen edge. Extra stars still count toward the run total while the shield is active. You can carry only one shield at a time.

The game stores your highest gate score in `best.json` beside the code. An unwritable folder limits the record to the current session. To reset your record, close the game and remove just that file.

## How the code works

| Module | Responsibility |
| --- | --- |
| [main.py](main.py) | Reads input, runs the game loop, handles sound effects and saves the best score. |
| [game.py](game.py) | Defines the flight rules, gate generation, collisions, scoring and shield logic. |
| [view.py](view.py) | Draws the menu, game, pause screen and results. |
| [art.py](art.py) | Builds the rocket, lettering, station parts and collectible stars from pixels. |
| [scenery.py](scenery.py) | Draws planets and layers of the background that move at different speeds. |

A flight moves through four states. The menu starts a run, playing advances the simulation, paused freezes it, and a crash without a shield ends it. Retrying resets the run and keeps the best score.

### Why the rocket moves smoothly

In `game.py`, each update represents 1/120 of a second. The screen's vertical coordinates increase downward. A boost sets the vertical velocity to a negative value. Gravity then increases that velocity until the rocket falls again.

```python
self.vy = min(self.vy + GRAVITY * STEP, 220)
self.y += self.vy * STEP
```

The main loop accumulates elapsed time. A frame taking 1/30 of a second runs four physics updates. A frame taking 1/60 runs two. The game limits very long frames to 0.1 seconds so a temporary stall cannot skip a large part of a flight.

### Scoring and difficulty

The rocket stays at the same horizontal position while gates move left. The collision check compares the distance from the rocket's center to the nearest point on a gate with the radius of its circular hit area. The exhaust is decorative. A gate scores only when its trailing edge has cleared the rocket. The `passed` and `collected` flags prevent duplicate points and stars.

| Gates cleared | Speed in pixels per second | Gap for a newly created gate in pixels |
| ---: | ---: | ---: |
| 0 | 100 | 112 |
| 10 | 120 | 102 |
| 20 | 140 | 92 |
| 26 or more | 148 | 86 |

These values come from the rules in `Flight.speed` and `Flight.add_gate`. The next gap's center moves by at most 62 pixels from the previous one.

## Testing

Run the tests from this folder.

```sh
python -m unittest discover -s tests -v
```

All 18 automated tests passed in the [recorded run](test-results.txt). The suite uses a virtual screen and audio device. It does not measure how difficult human players find the game.

| Check | Observed result |
| --- | --- |
| Send the same timed boosts for 3 seconds at 30, 60 and 120 simulated frames per second | Final height, vertical velocity and distance matched across all three runs. |
| Use a scripted pilot with only the boost action | The pilot cleared 100 gates and reached the speed limit of 148 pixels per second. |
| Collect a fifth star and collide twice | The shield absorbed the first hit. The next hit ended the run. |
| Save a score of 17 and create a fresh application instance | The new instance loaded 17. |
| Read missing, malformed or invalid score data | The game started with a best score of zero. |

## Semester demo

1. Start a flight and show how the time between taps affects height.
2. Pass a gate off-center to explain the difference between scoring and collecting stars.
3. Collect five stars. Show the blue shield and let the rocket hit one obstacle.
4. Pause, resume and finish a flight. Retry to demonstrate that the high score stays.
5. Run the tests and explain the fixed-step physics using the two lines above.

### Screenshots for the report or slides

The four screenshots come from one scripted flight using the game's normal boost action.

- [Start screen](screenshots/01-menu.png) shows the controls and the saved record.
- [In flight](screenshots/02-flight.png) shows two gates cleared and two stars collected.
- [Shield ready](screenshots/03-shield.png) shows the protective ring after the fifth star.
- [Results](screenshots/04-results.png) shows six gates cleared, six stars collected and the retry option.

### Interactive presentation & GitHub

- **Interactive HTML Slides:** Open `Flappy_Space_Presentation.html` in any browser for a modular code-and-game walkthrough with interactive physics/collision demos, presenter notes (`P`), slide menu (`M`), and Viva Q&A (`V`).
- **GitHub Repository:** `https://github.com/mbilalkhan20006/Flappy-Space`

### Scope and credits

This is a single-player desktop game. It runs offline after setup. The only saved value is the local best score. There are no accounts or online leaderboards. The artwork and sound effects are generated by the Python code. The project uses the pygame-ce library and Python's standard library.

OpenAI Codex helped generate the implementation, graphics code, tests and notes. Follow your instructor's AI policy and describe your own changes and team contributions accurately.
