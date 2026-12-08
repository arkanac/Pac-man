from enum import Enum
from dataclasses import dataclass


class WindowState(Enum):
    """The four different windows of the game."""

    MENU = 1
    HIGHSCORES = 2
    RULES = 3
    GAME = 4
    EXIT = 5


@dataclass
class GameContext():
    state = WindowState.MENU


gamectx = GameContext()
