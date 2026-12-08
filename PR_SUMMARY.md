# Snake game

## Overview

A single-player Snake game implemented in `main.py` with Pygame. It uses a 25-by-20 cell board, arrow-key controls, a mouse-shaped collectible, a score-based win condition, and end screens for wins and collisions.

## Run the game

Install the dependency and start the game from the project directory:

```bash
python3 -m pip install -r requirements.txt
python3 main.py
```

The game opens a Pygame window. Close the window to quit.

## Controls and rules

- Arrow keys turn the snake. Reversing directly into the snake's current direction is ignored.
- The snake advances one cell every 140 milliseconds, independently of the 60 FPS rendering loop.
- The mouse stays in its cell until the snake eats it. It is then replaced with a new collectible in a randomly selected unoccupied cell.
- Eating the mouse grows the snake by one segment and increases the score by one.
- Reach 20 points to win. Hitting a wall or the snake's body ends the game in a loss.
- Enter restarts after either end state. Enter has no effect while a game is in progress.
- Moving into the cell currently occupied by the tail is allowed when that move does not eat the mouse, because the tail vacates the cell on that tick.

## Configuration and state

`main.py` contains board and display constants near the top of the file. `CELL_SIZE`, `GRID_WIDTH`, and `GRID_HEIGHT` determine the playfield; `MOVE_INTERVAL` controls the step rate; `WIN_POINTS` sets the score required to win.

The game state is a mutable dictionary created by `new_game()`:

- `snake`: ordered grid coordinates, with the head first.
- `direction`: direction used for the most recent movement.
- `next_direction`: buffered direction for the next movement tick.
- `goodie`: collectible grid coordinate, or `None` when no free cell remains.
- `state`: `"playing"`, `"won"`, or `"lost"`.

Coordinates are `(x, y)` pairs, with `(0, 0)` at the board's top-left corner. `place_goodie(snake)` chooses from cells not occupied by the snake, and returns `None` if there are no available cells.

## Code organization

- `place_goodie(snake)` and `new_game()` initialize collectible and game state.
- `change_direction(game, direction)` rejects 180-degree turns and buffers accepted turns.
- `move_snake(game)` performs one movement step, handles wall/body collisions, growth, collectible replacement, and the win transition.
- `cell_rect()` maps grid coordinates to pixel rectangles.
- `draw_board()`, `draw_snake()`, `draw_goodie()`, and `draw_chakra()` render game elements; `draw_game()` composes a complete frame and terminal-state overlay.
- `main()` initializes Pygame, handles input and restart events, advances gameplay on its timer, and renders until the window is closed.

## Tests and coverage

The standard-library `unittest` suite is in `test_main.py`. It tests collectible placement and full-board handling, game initialization, direction filtering, movement/growth/collisions/win behavior, rendering helpers and game states, keyboard handling, restart/quit behavior, and the executable module entry points. Pygame calls are mocked in rendering and loop tests, so automated tests do not require opening a display. The game module has 100% statement coverage under Python's built-in `trace` module.

Run the suite with:

```bash
python3 -m unittest test_main -v
```

The project declares `pygame>=2.5,<3` in `requirements.txt`. No lint or type-check commands are configured.
