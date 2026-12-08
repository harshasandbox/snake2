# Snake

A small Snake game built with Python and Pygame. Steer the snake around the board, eat the mouse collectible to grow, and reach the target score without hitting a wall or yourself.

## Requirements

- Python 3
- Pygame 2.5 or later, below version 3

## Install and run

From the project directory, install the dependency and launch the game:

```bash
python3 -m pip install -r requirements.txt
python3 main.py
```

Close the game window to quit.

## How to play

- Use the arrow keys to steer.
- The snake moves one grid cell every 140 milliseconds.
- The mouse collectible stays where it is until eaten. Eating it grows the snake by one segment and adds one point; a new collectible appears in a randomly chosen unoccupied cell.
- Reach 20 points to win.
- Hitting a wall or the snake's body ends the game.
- Press Enter on a win or loss screen to start a new game. Enter does nothing during active play.
- Immediate 180-degree turns are ignored. The cell occupied by the tail can be entered if the tail moves away on that same step and the move does not eat the collectible.

The board is 25 columns by 20 rows. The collectible's appearance is a mouse; the code uses the internal name `goodie` for its position and game logic.

## Project layout

- `main.py` contains game state and rules, Pygame drawing routines, and the event/game loop.
- `test_main.py` contains the automated unit tests.
- `requirements.txt` lists the Pygame dependency.
- `PR_SUMMARY.md` contains a detailed implementation summary.

## Development and tests

Run all tests with Python's standard-library test runner:

```bash
python3 -m unittest discover -v
```

The tests mock rendering and event-loop Pygame calls, so they do not need to open a game window. The current test suite has 31 tests and reports 100% statement coverage for `main.py` with Python's `trace` module. Python syntax can be checked with:

```bash
python3 -m py_compile main.py test_main.py
```

There are no configured lint or type-check commands in this project.
