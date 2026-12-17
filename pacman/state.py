from enum import Enum, unique
from dataclasses import dataclass


@unique
class WindowState(Enum):
    """The windows (screens) of the game."""

    MENU = 1
    HIGHSCORES_VIEW = 2
    RULES = 3
    GAME = 4
    EXIT = 5
    HIGHSCORES_FILL = 6
    VICTORY = 7
    GAMEOVER = 8
    PAUSE = 9


@dataclass
class GameContext():
    state: WindowState = WindowState.MENU


gamectx = GameContext()
