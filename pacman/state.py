from enum import Enum
from dataclasses import dataclass


class WindowState(Enum):
    """The four different windows of the game."""

    MENU = 1
    HIGHSCORES_VIEW = 2
    RULES = 3
    GAME = 4
    EXIT = 5
    HIGHSCORES_FILL = 6
    VICTORY = 7
    GAMEOVER = 8


@dataclass
class GameContext():
    state = WindowState.MENU


gamectx = GameContext()
