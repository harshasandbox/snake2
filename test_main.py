import runpy
import unittest
from unittest.mock import Mock, call, patch

import main


class PlaceGoodieTests(unittest.TestCase):
    def test_place_goodie_chooses_an_unoccupied_cell(self):
        snake = [(0, 0), (1, 0)]

        with patch.object(main.random, "choice", return_value=(2, 0)) as choice:
            goodie = main.place_goodie(snake)

        self.assertEqual(goodie, (2, 0))
        self.assertNotIn(goodie, snake)
        choice.assert_called_once()

    def test_place_goodie_returns_none_when_board_is_full(self):
        snake = [
            (x, y)
            for x in range(main.GRID_WIDTH)
            for y in range(main.GRID_HEIGHT)
        ]

        self.assertIsNone(main.place_goodie(snake))

    def test_place_goodie_selects_only_available_cells(self):
        snake = [(x, y) for x in range(main.GRID_WIDTH) for y in range(main.GRID_HEIGHT)]
        expected = (main.GRID_WIDTH - 1, main.GRID_HEIGHT - 1)
        snake.remove(expected)

        with patch.object(main.random, "choice", return_value=expected) as choice:
            goodie = main.place_goodie(snake)

        self.assertEqual(goodie, expected)
        choice.assert_called_once_with([expected])


class NewGameTests(unittest.TestCase):
    def test_new_game_initializes_expected_state(self):
        goodie = (0, 0)

        with patch.object(main, "place_goodie", return_value=goodie):
            game = main.new_game()

        self.assertEqual(game["snake"], [(main.GRID_WIDTH // 2, main.GRID_HEIGHT // 2)])
        self.assertEqual(game["direction"], main.RIGHT)
        self.assertEqual(game["next_direction"], main.RIGHT)
        self.assertEqual(game["goodie"], goodie)
        self.assertEqual(game["state"], "playing")


class DirectionTests(unittest.TestCase):
    def test_change_direction_accepts_a_non_reversing_direction(self):
        game = {"direction": main.RIGHT, "next_direction": main.RIGHT}

        main.change_direction(game, main.UP)

        self.assertEqual(game["next_direction"], main.UP)

    def test_change_direction_rejects_a_reverse_direction(self):
        game = {"direction": main.RIGHT, "next_direction": main.UP}

        main.change_direction(game, main.LEFT)

        self.assertEqual(game["next_direction"], main.UP)

    def test_change_direction_rejects_a_reverse_from_each_direction(self):
        reverse_directions = {
            main.UP: main.DOWN,
            main.DOWN: main.UP,
            main.LEFT: main.RIGHT,
            main.RIGHT: main.LEFT,
        }

        for current, reverse in reverse_directions.items():
            with self.subTest(current=current):
                game = {"direction": current, "next_direction": current}
                main.change_direction(game, reverse)
                self.assertEqual(game["next_direction"], current)


class MoveSnakeTests(unittest.TestCase):
    def make_game(self, snake, direction=main.RIGHT, goodie=(0, 0)):
        return {
            "snake": snake,
            "direction": direction,
            "next_direction": direction,
            "goodie": goodie,
            "state": "playing",
        }

    def test_move_advances_snake_and_removes_tail(self):
        game = self.make_game([(2, 2), (1, 2), (0, 2)])

        main.move_snake(game)

        self.assertEqual(game["snake"], [(3, 2), (2, 2), (1, 2)])
        self.assertEqual(game["state"], "playing")

    def test_eating_goodie_grows_snake_and_places_another_goodie(self):
        game = self.make_game([(2, 2), (1, 2)], goodie=(3, 2))

        with patch.object(main, "place_goodie", return_value=(8, 8)) as place_goodie:
            main.move_snake(game)

        self.assertEqual(game["snake"], [(3, 2), (2, 2), (1, 2)])
        self.assertEqual(game["goodie"], (8, 8))
        self.assertEqual(game["state"], "playing")
        place_goodie.assert_called_once_with(game["snake"])

    def test_reaching_win_points_sets_won_state(self):
        snake = [(2, 2)] + [
            (x, y)
            for x in range(main.GRID_WIDTH)
            for y in range(main.GRID_HEIGHT)
            if (x, y) not in {(2, 2), (3, 2)}
        ][: main.WIN_POINTS - 1]
        game = self.make_game(snake, goodie=(3, 2))

        with patch.object(main, "place_goodie") as place_goodie:
            main.move_snake(game)

        self.assertEqual(len(game["snake"]) - 1, main.WIN_POINTS)
        self.assertEqual(game["state"], "won")
        place_goodie.assert_not_called()

    def test_wall_collision_sets_lost_state(self):
        game = self.make_game([(main.GRID_WIDTH - 1, 2)])

        main.move_snake(game)

        self.assertEqual(game["state"], "lost")
        self.assertEqual(game["snake"], [(main.GRID_WIDTH - 1, 2)])

    def test_body_collision_sets_lost_state(self):
        snake = [(2, 2), (2, 1), (1, 1), (1, 2), (0, 2)]
        game = self.make_game(snake, direction=main.LEFT)

        main.move_snake(game)

        self.assertEqual(game["state"], "lost")
        self.assertEqual(game["snake"], snake)

    def test_moving_into_vacated_tail_cell_is_allowed(self):
        snake = [(2, 2), (2, 1), (1, 1), (1, 2)]
        game = self.make_game(snake, direction=main.LEFT, goodie=(8, 8))

        main.move_snake(game)

        self.assertEqual(game["snake"], [(1, 2), (2, 2), (2, 1), (1, 1)])
        self.assertEqual(game["state"], "playing")

    def test_move_out_of_top_and_bottom_edges_loses(self):
        cases = [
            ([(2, 0)], main.UP),
            ([(2, main.GRID_HEIGHT - 1)], main.DOWN),
        ]

        for snake, direction in cases:
            with self.subTest(direction=direction):
                game = self.make_game(snake, direction=direction)
                main.move_snake(game)
                self.assertEqual(game["state"], "lost")
                self.assertEqual(game["snake"], snake)

class RenderingTests(unittest.TestCase):
    def setUp(self):
        pygame_patcher = patch.object(main, "pygame")
        self.pygame = pygame_patcher.start()
        self.addCleanup(pygame_patcher.stop)
        self.pygame.Rect.side_effect = lambda *args, **kwargs: Mock(
            center=(args[0] + args[2] // 2, args[1] + args[3] // 2),
            centery=args[1] + args[3] // 2,
            **kwargs,
        )

    def test_cell_rect_converts_grid_position_to_screen_coordinates(self):
        main.cell_rect((2, 3), inset=2)

        self.pygame.Rect.assert_called_once_with(
            main.BOARD_X + 2 * main.CELL_SIZE + 2,
            main.BOARD_Y + 3 * main.CELL_SIZE + 2,
            main.CELL_SIZE - 4,
            main.CELL_SIZE - 4,
        )

    def test_draw_centered_text_renders_at_horizontal_center(self):
        screen = Mock()
        font = Mock()
        surface = Mock()
        surface.get_rect.return_value = "centered-rect"
        font.render.return_value = surface

        main.draw_centered_text(screen, font, "hello", main.TEXT_COLOR, 42)

        font.render.assert_called_once_with("hello", True, main.TEXT_COLOR)
        surface.get_rect.assert_called_once_with(center=(main.SCREEN_WIDTH // 2, 42))
        screen.blit.assert_called_once_with(surface, "centered-rect")

    def test_draw_chakra_renders_circles_and_all_spokes(self):
        main.draw_chakra(Mock(), (20, 30), 9)

        self.assertEqual(self.pygame.draw.circle.call_count, 2)
        self.assertEqual(self.pygame.draw.line.call_count, 24)

    def test_draw_board_renders_background_grid_and_border(self):
        main.draw_board(Mock())

        self.assertEqual(self.pygame.Rect.call_count, 1)
        self.assertEqual(self.pygame.draw.rect.call_count, 2)
        self.assertEqual(
            self.pygame.draw.line.call_count,
            main.GRID_WIDTH + main.GRID_HEIGHT + 2,
        )

    def test_draw_snake_renders_body_and_head_facing_horizontally(self):
        main.draw_snake(Mock(), [(2, 2), (1, 2)], main.RIGHT)

        self.assertEqual(self.pygame.draw.rect.call_count, 3)
        self.assertEqual(self.pygame.draw.circle.call_count, 2)
        self.assertEqual(self.pygame.draw.line.call_count, 3)

    def test_draw_snake_renders_head_facing_vertically(self):
        main.draw_snake(Mock(), [(2, 2)], main.UP)

        self.assertEqual(self.pygame.draw.rect.call_count, 1)
        self.assertEqual(self.pygame.draw.circle.call_count, 2)
        self.assertEqual(self.pygame.draw.line.call_count, 3)

    def test_draw_goodie_draws_mouse_features(self):
        main.draw_goodie(Mock(), (2, 2))

        self.assertEqual(self.pygame.draw.ellipse.call_count, 2)
        self.assertEqual(self.pygame.draw.circle.call_count, 8)
        self.assertEqual(self.pygame.draw.polygon.call_count, 1)
        self.assertEqual(self.pygame.draw.line.call_count, 2)
        self.assertEqual(self.pygame.draw.lines.call_count, 1)

    def make_fonts(self):
        fonts = {name: Mock() for name in ("brand", "body", "small", "title")}
        for font in fonts.values():
            surface = Mock()
            surface.get_width.return_value = 100
            font.render.return_value = surface
        return fonts

    def make_game(self, state="playing", goodie=(3, 2)):
        return {
            "snake": [(2, 2)],
            "direction": main.RIGHT,
            "goodie": goodie,
            "state": state,
        }

    def test_draw_game_renders_playing_game_with_mouse(self):
        screen = Mock()
        fonts = self.make_fonts()
        game = self.make_game()

        with patch.object(main, "draw_board") as draw_board, patch.object(
            main, "draw_goodie"
        ) as draw_goodie, patch.object(main, "draw_snake") as draw_snake, patch.object(
            main, "draw_chakra"
        ) as draw_chakra, patch.object(main, "draw_centered_text") as draw_text:
            main.draw_game(screen, fonts, game)

        draw_board.assert_called_once_with(screen)
        draw_goodie.assert_called_once_with(screen, game["goodie"])
        draw_snake.assert_called_once_with(screen, game["snake"], game["direction"])
        draw_chakra.assert_called_once()
        self.assertEqual(draw_text.call_count, 1)
        screen.fill.assert_called_once_with(main.BACKGROUND)
        self.assertEqual(self.pygame.draw.rect.call_count, 3)

    def test_draw_game_skips_mouse_when_goodie_is_none(self):
        with patch.object(main, "draw_board"), patch.object(
            main, "draw_goodie"
        ) as draw_goodie, patch.object(main, "draw_snake"), patch.object(
            main, "draw_chakra"
        ), patch.object(main, "draw_centered_text"):
            main.draw_game(Mock(), self.make_fonts(), self.make_game(goodie=None))

        draw_goodie.assert_not_called()

    def test_draw_game_renders_win_overlay(self):
        screen = Mock()
        overlay = Mock()
        overlay.get_rect.return_value = Mock(centery=200)
        self.pygame.Surface.return_value = overlay

        with patch.object(main, "draw_board"), patch.object(
            main, "draw_goodie"
        ), patch.object(main, "draw_snake"), patch.object(
            main, "draw_chakra"
        ), patch.object(main, "draw_centered_text") as draw_text:
            main.draw_game(screen, self.make_fonts(), self.make_game(state="won"))

        overlay.fill.assert_called_once_with((7, 12, 20, 190))
        self.assertEqual(draw_text.call_count, 3)
        self.assertEqual(draw_text.call_args_list[-2].args[2], "YOU WIN!")

    def test_draw_game_renders_loss_overlay(self):
        overlay = Mock()
        overlay.get_rect.return_value = Mock(centery=200)
        self.pygame.Surface.return_value = overlay

        with patch.object(main, "draw_board"), patch.object(
            main, "draw_goodie"
        ), patch.object(main, "draw_snake"), patch.object(
            main, "draw_chakra"
        ), patch.object(main, "draw_centered_text") as draw_text:
            main.draw_game(Mock(), self.make_fonts(), self.make_game(state="lost"))

        self.assertEqual(draw_text.call_args_list[-2].args[2], "GAME OVER")


class MainLoopTests(unittest.TestCase):
    def make_game(self):
        return {
            "snake": [(2, 2)],
            "direction": main.RIGHT,
            "next_direction": main.RIGHT,
            "goodie": (8, 8),
            "state": "playing",
        }

    def make_pygame(self, events, ticks):
        pygame = Mock()
        pygame.QUIT = 1
        pygame.KEYDOWN = 2
        pygame.K_UP = 10
        pygame.K_DOWN = 11
        pygame.K_LEFT = 12
        pygame.K_RIGHT = 13
        pygame.K_RETURN = 14
        pygame.time.get_ticks.side_effect = ticks
        pygame.event.get.side_effect = events
        return pygame

    def test_main_handles_directions_movement_quit_and_cleanup(self):
        pygame = self.make_pygame(
            [
                [Mock(type=2, key=10)],
                [Mock(type=2, key=11)],
                [Mock(type=2, key=12)],
                [Mock(type=2, key=13)],
                [Mock(type=1)],
            ],
            [0, 140, 280, 420, 560, 700],
        )
        clock = pygame.time.Clock.return_value
        game = self.make_game()

        with patch.object(main, "pygame", pygame), patch.object(
            main, "new_game", return_value=game
        ) as new_game, patch.object(main, "change_direction") as change_direction, patch.object(
            main, "move_snake"
        ) as move_snake, patch.object(main, "draw_game") as draw_game:
            main.main()

        pygame.init.assert_called_once_with()
        new_game.assert_called_once_with()
        change_direction.assert_has_calls(
            [call(game, main.UP), call(game, main.DOWN), call(game, main.LEFT), call(game, main.RIGHT)]
        )
        self.assertEqual(move_snake.call_count, 5)
        self.assertEqual(draw_game.call_count, 5)
        pygame.display.set_caption.assert_called_once_with("Snake")
        self.assertEqual(pygame.display.flip.call_count, 5)
        self.assertEqual(clock.tick.call_count, 5)
        pygame.quit.assert_called_once_with()
        pygame.font.Font.assert_has_calls([call(None, 34), call(None, 52), call(None, 24), call(None, 18)])

    def test_main_restarts_finished_game_on_enter(self):
        pygame = self.make_pygame(
            [[Mock(type=2, key=14)], [Mock(type=1)]],
            [0, 0, 0, 0],
        )
        first_game = self.make_game()
        first_game["state"] = "lost"

        with patch.object(main, "pygame", pygame), patch.object(
            main, "new_game", side_effect=[first_game, self.make_game()]
        ) as new_game, patch.object(main, "draw_game"):
            main.main()

        self.assertEqual(new_game.call_count, 2)

    def test_main_ignores_unknown_and_playing_restart_keys(self):
        pygame = self.make_pygame(
            [
                [Mock(type=2, key=14)],
                [Mock(type=2, key=9999)],
                [Mock(type=1)],
            ],
            [0, 0, 0, 0],
        )
        game = self.make_game()

        with patch.object(main, "pygame", pygame), patch.object(
            main, "new_game", return_value=game
        ) as new_game, patch.object(main, "draw_game"):
            main.main()

        new_game.assert_called_once_with()

    def test_main_does_not_move_until_move_interval_passes(self):
        pygame = self.make_pygame([[Mock(type=1)]], [0, main.MOVE_INTERVAL - 1])

        with patch.object(main, "pygame", pygame), patch.object(
            main, "new_game", return_value=self.make_game()
        ), patch.object(main, "move_snake") as move_snake, patch.object(main, "draw_game"):
            main.main()

        move_snake.assert_not_called()

    def test_module_entry_point_runs_and_exits(self):
        pygame_patcher = patch.object(main, "pygame")
        pygame = pygame_patcher.start()
        self.addCleanup(pygame_patcher.stop)
        pygame.QUIT = 1
        pygame.event.get.return_value = [Mock(type=1)]
        pygame.time.get_ticks.return_value = 0
        pygame.time.Clock.return_value.tick.return_value = None
        with patch.object(main, "draw_game"):
            runpy.run_module("main", run_name="__main__")

    def test_test_runner_entry_point_calls_unittest_main(self):
        with patch.object(unittest, "main") as run_tests:
            runpy.run_path("test_main.py", run_name="__main__")

        run_tests.assert_called_once_with()


if __name__ == "__main__":
    unittest.main()
