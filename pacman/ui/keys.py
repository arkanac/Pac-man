"""Keyboard handling: turn raw key presses into game actions.

The meaning of a key depends on the current screen:
- in the game, keys move Pac-Man or toggle cheats;
- in the menu, keys pick the next screen;
- on the highscore screen, keys type the player's name.
"""

import pygame

from pacman.maze import Direction
from pacman.state import WindowState, gamectx
from pacman.ui import mlx_wrapper

KeyAction = Direction | str | tuple[str, str] | None

KEY_NAMES: dict[int, str] = {
    pygame.K_DOWN: "KEY_DOWN",
    pygame.K_RIGHT: "KEY_RIGHT",
    pygame.K_LEFT: "KEY_LEFT",
    pygame.K_UP: "KEY_UP",
    pygame.K_ESCAPE: "KEY_ESCAPE",
    pygame.K_w: "KEY_W",
    pygame.K_s: "KEY_S",
    pygame.K_a: "KEY_A",
    pygame.K_d: "KEY_D",
    pygame.K_p: "KEY_P",
    pygame.K_c: "KEY_C",
    pygame.K_1: "KEY_1",
    pygame.K_2: "KEY_2",
    pygame.K_3: "KEY_3",
    pygame.K_4: "KEY_4",
    pygame.K_5: "KEY_5",
    pygame.K_6: "KEY_6",
    pygame.K_BACKSPACE: "KEY_BACKSPACE",
    pygame.K_RETURN: "KEY_RETURN",
    pygame.K_SPACE: "KEY_SPACE",
}

GAME_KEYS: dict[str, Direction | str] = {
    "KEY_W": Direction.N,
    "KEY_UP": Direction.N,
    "KEY_A": Direction.W,
    "KEY_LEFT": Direction.W,
    "KEY_S": Direction.S,
    "KEY_DOWN": Direction.S,
    "KEY_D": Direction.E,
    "KEY_RIGHT": Direction.E,
    "KEY_C": "TOGGLE_CHEAT",
    "KEY_1": "INVINCIBLE",
    "KEY_2": "FREEZE",
    "KEY_3": "ALWAYS_EDIBLE",
    "KEY_4": "SKIP_LEVEL",
    "KEY_5": "EXTRA_LIFE",
}

MENU_KEYS: dict[str, WindowState] = {
    "KEY_1": WindowState.GAME,
    "KEY_2": WindowState.HIGHSCORES_VIEW,
    "KEY_3": WindowState.RULES,
    "KEY_4": WindowState.EXIT,
}


def get_key_pressed(
        event: pygame.event.Event) -> tuple[str | None, str] | None:
    """Return (key name, typed character) for a key press, else None."""
    if event.type != pygame.KEYDOWN:
        return None
    return (KEY_NAMES.get(event.key), event.unicode)


def _name_entry_action(key: str | None, char: str) -> KeyAction:
    """Translate a key press on the name entry screen."""
    if key == "KEY_BACKSPACE":
        return "BACKSPACE"
    if key == "KEY_RETURN":
        return "SUBMIT"
    if char and char.isprintable():
        return ("CHAR", char)
    return None


class ProcessKeys:
    """Read the keyboard and translate it for the current screen."""

    def handle_keys(self) -> KeyAction:
        """Return the first game action of this frame, or None.

        Menu keys change the screen directly and return nothing.
        On the name entry screen, the result is "BACKSPACE", "SUBMIT"
        or ("CHAR", character).
        """
        for event in mlx_wrapper.get_events():
            if event.type == pygame.QUIT:
                return "QUIT"
            pressed = get_key_pressed(event)
            if pressed is None:
                continue
            key, char = pressed
            screen = gamectx.state
            if screen == WindowState.HIGHSCORES_FILL:
                action = _name_entry_action(key, char)
                if action is not None:
                    return action
                continue
            if key == "KEY_ESCAPE":
                gamectx.state = WindowState.MENU
                continue
            if key == "KEY_SPACE" and screen == WindowState.GAME:
                gamectx.state = WindowState.PAUSE
            elif key == "KEY_SPACE" and screen == WindowState.PAUSE:
                gamectx.state = WindowState.GAME
            if key is None:
                continue
            if screen == WindowState.GAME:
                game_action = GAME_KEYS.get(key)
                if game_action is not None:
                    return game_action
            elif screen == WindowState.MENU:
                next_screen = MENU_KEYS.get(key)
                if next_screen is not None:
                    gamectx.state = next_screen
        return None
