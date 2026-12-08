import math
import random

import pygame


CELL_SIZE = 24
GRID_WIDTH = 25
GRID_HEIGHT = 20
PADDING = 18
HUD_HEIGHT = 62
FOOTER_HEIGHT = 40
BOARD_X = PADDING
BOARD_Y = HUD_HEIGHT
BOARD_WIDTH = GRID_WIDTH * CELL_SIZE
BOARD_HEIGHT = GRID_HEIGHT * CELL_SIZE
SCREEN_WIDTH = BOARD_WIDTH + PADDING * 2
SCREEN_HEIGHT = BOARD_Y + BOARD_HEIGHT + FOOTER_HEIGHT + PADDING
MOVE_INTERVAL = 140
WIN_POINTS = 20

BACKGROUND = (17, 34, 29)
BOARD_COLOR = (22, 43, 35)
GRID_COLOR = (35, 59, 47)
SAFFRON = (255, 153, 51)
IVORY = (255, 246, 224)
INDIA_GREEN = (19, 136, 8)
CHAKRA_BLUE = (42, 91, 145)
SNAKE_COLOR = (45, 164, 93)
HEAD_COLOR = SAFFRON
GOODIE_COLOR = SAFFRON
TEXT_COLOR = IVORY
MUTED_TEXT_COLOR = (177, 193, 169)

UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)


def place_goodie(snake):
    """Choose a random unoccupied grid cell for the mouse, or None if full.

    Args:
        snake: Sequence of occupied ``(x, y)`` grid coordinates.

    Returns:
        An available ``(x, y)`` coordinate, or ``None`` if no cell is free.
    """
    available_cells = [
        (x, y)
        for x in range(GRID_WIDTH)
        for y in range(GRID_HEIGHT)
        if (x, y) not in snake
    ]
    return random.choice(available_cells) if available_cells else None


def new_game():
    """Create the initial playing state with a one-segment snake.

    Returns:
        A game-state dictionary with a centered snake, rightward direction, and
        a randomly placed mouse collectible.
    """
    snake = [(GRID_WIDTH // 2, GRID_HEIGHT // 2)]
    return {
        "snake": snake,
        "direction": RIGHT,
        "next_direction": RIGHT,
        "goodie": place_goodie(snake),
        "state": "playing",
    }


def change_direction(game, direction):
    """Buffer a direction change unless it would reverse the current heading.

    Args:
        game: Mutable game-state dictionary to update.
        direction: Requested ``(dx, dy)`` unit direction.
    """
    current = game["direction"]
    if (direction[0] + current[0], direction[1] + current[1]) != (0, 0):
        game["next_direction"] = direction


def move_snake(game):
    """Advance the snake by one cell and update collision or eating state.

    Mutates ``game`` in place. Wall or body collisions set the state to ``lost``;
    eating grows the snake, replaces the mouse, or sets the state to ``won`` at
    ``WIN_POINTS``. A normal move removes the tail segment.
    """
    snake = game["snake"]
    game["direction"] = game["next_direction"]
    head_x, head_y = snake[0]
    dx, dy = game["direction"]
    new_head = (head_x + dx, head_y + dy)
    ate_goodie = new_head == game["goodie"]
    collision_body = snake if ate_goodie else snake[:-1]

    if (
        new_head[0] < 0
        or new_head[0] >= GRID_WIDTH
        or new_head[1] < 0
        or new_head[1] >= GRID_HEIGHT
        or new_head in collision_body
    ):
        game["state"] = "lost"
        return

    snake.insert(0, new_head)
    if ate_goodie:
        if len(snake) - 1 >= WIN_POINTS:
            game["state"] = "won"
            return
        game["goodie"] = place_goodie(snake)
    else:
        snake.pop()


def cell_rect(position, inset=0):
    """Convert a grid coordinate into its pixel rectangle on the board.

    Args:
        position: Grid ``(x, y)`` coordinate.
        inset: Optional number of pixels to shrink the rectangle on each side.

    Returns:
        A Pygame rectangle in screen coordinates.
    """
    x, y = position
    return pygame.Rect(
        BOARD_X + x * CELL_SIZE + inset,
        BOARD_Y + y * CELL_SIZE + inset,
        CELL_SIZE - inset * 2,
        CELL_SIZE - inset * 2,
    )


def draw_centered_text(screen, font, text, color, y):
    """Render text and blit it centered horizontally at the given y position.

    Args:
        screen: Destination Pygame surface.
        font: Pygame font used to render the text.
        text: Text string to draw.
        color: Text color accepted by Pygame.
        y: Vertical screen coordinate of the text center.
    """
    surface = font.render(text, True, color)
    screen.blit(surface, surface.get_rect(center=(SCREEN_WIDTH // 2, y)))


def draw_chakra(screen, center, radius):
    """Draw the outlined 24-spoke Chakra emblem.

    Args:
        screen: Destination Pygame surface.
        center: Pixel ``(x, y)`` center of the emblem.
        radius: Outer radius in pixels.
    """
    pygame.draw.circle(screen, CHAKRA_BLUE, center, radius, 1)
    pygame.draw.circle(screen, CHAKRA_BLUE, center, max(1, radius // 5), 1)
    for spoke in range(24):
        angle = spoke * 2 * math.pi / 24
        inner = (
            center[0] + int(radius * 0.16 * math.cos(angle)),
            center[1] + int(radius * 0.16 * math.sin(angle)),
        )
        outer = (
            center[0] + int(radius * 0.94 * math.cos(angle)),
            center[1] + int(radius * 0.94 * math.sin(angle)),
        )
        pygame.draw.line(screen, CHAKRA_BLUE, inner, outer, 1)


def draw_board(screen):
    """Draw the rounded playfield, grid lines, and green border.

    Args:
        screen: Destination Pygame surface.
    """
    board_rect = pygame.Rect(BOARD_X, BOARD_Y, BOARD_WIDTH, BOARD_HEIGHT)
    pygame.draw.rect(screen, BOARD_COLOR, board_rect, border_radius=12)
    for x in range(GRID_WIDTH + 1):
        px = BOARD_X + x * CELL_SIZE
        pygame.draw.line(screen, GRID_COLOR, (px, BOARD_Y), (px, BOARD_Y + BOARD_HEIGHT))
    for y in range(GRID_HEIGHT + 1):
        py = BOARD_Y + y * CELL_SIZE
        pygame.draw.line(screen, GRID_COLOR, (BOARD_X, py), (BOARD_X + BOARD_WIDTH, py))
    pygame.draw.rect(screen, INDIA_GREEN, board_rect, width=2, border_radius=12)


def draw_snake(screen, snake, direction):
    """Draw the snake's segments, directional eyes, and forked tongue.

    Args:
        screen: Destination Pygame surface.
        snake: Ordered sequence of grid coordinates, with the head first.
        direction: Current ``(dx, dy)`` heading used to orient the face.
    """
    for index in range(len(snake) - 1, -1, -1):
        position = snake[index]
        segment = cell_rect(position, 2)
        color = HEAD_COLOR if index == 0 else SNAKE_COLOR
        pygame.draw.rect(screen, color, segment, border_radius=7)
        if index > 0:
            pygame.draw.rect(screen, (42, 133, 101), segment, width=1, border_radius=7)

    head = cell_rect(snake[0], 2)
    dx, dy = direction
    center_x, center_y = head.center
    eye_offset = 5
    if dx:
        eye_positions = [
            (center_x + dx * 4, center_y - eye_offset),
            (center_x + dx * 4, center_y + eye_offset),
        ]
    else:
        eye_positions = [
            (center_x - eye_offset, center_y + dy * 4),
            (center_x + eye_offset, center_y + dy * 4),
        ]
    for eye in eye_positions:
        pygame.draw.circle(screen, (20, 42, 42), eye, 2)

    tongue_start = (center_x + dx * 8, center_y + dy * 8)
    tongue_end = (center_x + dx * 13, center_y + dy * 13)
    tongue_color = (244, 92, 126)
    pygame.draw.line(screen, tongue_color, tongue_start, tongue_end, 2)
    fork_offset = 3
    pygame.draw.line(
        screen,
        tongue_color,
        tongue_end,
        (tongue_end[0] - dx * 2 - dy * fork_offset, tongue_end[1] - dy * 2 + dx * fork_offset),
        2,
    )
    pygame.draw.line(
        screen,
        tongue_color,
        tongue_end,
        (tongue_end[0] - dx * 2 + dy * fork_offset, tongue_end[1] - dy * 2 - dx * fork_offset),
        2,
    )


def draw_goodie(screen, position):
    """Draw the mouse collectible at its grid position.

    Args:
        screen: Destination Pygame surface.
        position: Grid ``(x, y)`` coordinate of the mouse.
    """
    center_x, center_y = cell_rect(position).center
    fur = (220, 215, 203)
    outline = (103, 91, 79)
    ear_color = (236, 131, 145)
    nose_color = (87, 57, 60)

    pygame.draw.lines(
        screen,
        (196, 190, 177),
        False,
        [
            (center_x - 6, center_y + 3),
            (center_x - 10, center_y + 5),
            (center_x - 11, center_y + 2),
            (center_x - 9, center_y),
        ],
        2,
    )
    pygame.draw.ellipse(screen, outline, (center_x - 8, center_y - 5, 15, 11))
    pygame.draw.ellipse(screen, fur, (center_x - 7, center_y - 4, 13, 9))
    pygame.draw.circle(screen, outline, (center_x + 4, center_y - 2), 5)
    pygame.draw.circle(screen, fur, (center_x + 4, center_y - 2), 4)
    pygame.draw.circle(screen, outline, (center_x + 1, center_y - 7), 4)
    pygame.draw.circle(screen, ear_color, (center_x + 1, center_y - 7), 2)
    pygame.draw.circle(screen, outline, (center_x + 6, center_y - 7), 3)
    pygame.draw.circle(screen, ear_color, (center_x + 6, center_y - 7), 1)
    pygame.draw.polygon(
        screen,
        fur,
        [
            (center_x + 5, center_y - 4),
            (center_x + 11, center_y - 2),
            (center_x + 5, center_y),
        ],
    )
    pygame.draw.circle(screen, outline, (center_x + 5, center_y - 3), 1)
    pygame.draw.circle(screen, nose_color, (center_x + 10, center_y - 2), 1)
    pygame.draw.line(
        screen,
        (152, 143, 132),
        (center_x + 7, center_y),
        (center_x + 12, center_y + 1),
        1,
    )
    pygame.draw.line(
        screen,
        (152, 143, 132),
        (center_x + 7, center_y - 1),
        (center_x + 11, center_y - 4),
        1,
    )


def draw_game(screen, fonts, game):
    """Render the HUD, board, game entities, and any terminal-state overlay.

    Args:
        screen: Destination Pygame display surface.
        fonts: Mapping with ``brand``, ``body``, ``small``, and ``title`` fonts.
        game: Current game-state dictionary returned by ``new_game`` or updated
            by ``move_snake``.
    """
    screen.fill(BACKGROUND)
    pygame.draw.rect(screen, SAFFRON, (0, 0, SCREEN_WIDTH // 3, 5))
    pygame.draw.rect(screen, IVORY, (SCREEN_WIDTH // 3, 0, SCREEN_WIDTH // 3, 5))
    pygame.draw.rect(screen, INDIA_GREEN, (SCREEN_WIDTH * 2 // 3, 0, SCREEN_WIDTH - SCREEN_WIDTH * 2 // 3, 5))
    draw_centered_text(screen, fonts["brand"], "S N A K E", TEXT_COLOR, 25)
    draw_chakra(screen, (SCREEN_WIDTH // 2, 49), 9)
    score_text = fonts["body"].render(f"SCORE  {len(game['snake']) - 1:02}", True, HEAD_COLOR)
    screen.blit(score_text, (PADDING, 43))
    goal_text = fonts["small"].render(f"REACH {WIN_POINTS} POINTS TO WIN", True, MUTED_TEXT_COLOR)
    screen.blit(goal_text, (SCREEN_WIDTH - PADDING - goal_text.get_width(), 47))

    draw_board(screen)
    if game["goodie"] is not None:
        draw_goodie(screen, game["goodie"])
    draw_snake(screen, game["snake"], game["direction"])

    footer = fonts["small"].render("ARROW KEYS  ·  MOVE", True, MUTED_TEXT_COLOR)
    screen.blit(footer, footer.get_rect(center=(SCREEN_WIDTH // 2, BOARD_Y + BOARD_HEIGHT + 21)))

    if game["state"] == "playing":
        return

    overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
    overlay.fill((7, 12, 20, 190))
    screen.blit(overlay, (0, 0))
    panel = pygame.Rect(PADDING + 28, SCREEN_HEIGHT // 2 - 73, SCREEN_WIDTH - (PADDING + 28) * 2, 146)
    pygame.draw.rect(screen, BOARD_COLOR, panel, border_radius=16)
    pygame.draw.rect(screen, GRID_COLOR, panel, width=2, border_radius=16)

    if game["state"] == "won":
        title, color = "YOU WIN!", HEAD_COLOR
    else:
        title, color = "GAME OVER", GOODIE_COLOR

    draw_centered_text(screen, fonts["title"], title, color, panel.centery - 22)
    draw_centered_text(screen, fonts["body"], "PRESS ENTER TO PLAY AGAIN", TEXT_COLOR, panel.centery + 28)


def main():
    """Initialize Pygame and run the event, movement, and rendering loop.

    The window runs at up to 60 frames per second while snake movement is
    stepped at ``MOVE_INTERVAL`` milliseconds. Closing the window exits and
    shuts Pygame down.
    """
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Snake")
    clock = pygame.time.Clock()
    fonts = {
        "brand": pygame.font.Font(None, 34),
        "title": pygame.font.Font(None, 52),
        "body": pygame.font.Font(None, 24),
        "small": pygame.font.Font(None, 18),
    }
    game = new_game()
    last_move = pygame.time.get_ticks()
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if game["state"] != "playing" and event.key == pygame.K_RETURN:
                    game = new_game()
                    last_move = pygame.time.get_ticks()
                elif game["state"] == "playing":
                    directions = {
                        pygame.K_UP: UP,
                        pygame.K_DOWN: DOWN,
                        pygame.K_LEFT: LEFT,
                        pygame.K_RIGHT: RIGHT,
                    }
                    if event.key in directions:
                        change_direction(game, directions[event.key])

        now = pygame.time.get_ticks()
        if game["state"] == "playing" and now - last_move >= MOVE_INTERVAL:
            move_snake(game)
            last_move = now

        draw_game(screen, fonts, game)
        pygame.display.flip()
        clock.tick(60)

    pygame.quit()


if __name__ == "__main__":
    main()
