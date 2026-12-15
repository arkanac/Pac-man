"""Load the game configuration, repairing missing or invalid values.

A missing key takes its default value, an invalid value is replaced by
its default and a number out of range is clamped. Unknown keys are
ignored. Each fix prints a warning on stderr and the game goes on.
"""

import sys
from dataclasses import dataclass, field
from typing import Any

import commentjson

MAZE_SIZE = 13
MIN_TIME = 10
MAX_TIME = 600
MAX_LIVES = 5
MAX_POINTS = 10000


@dataclass(frozen=True)
class Rules:
    """Lives and points."""

    lives: int = 3
    point_per_pacgum: int = 10
    point_per_super_pacgum: int = 50
    point_per_ghost: int = 200


@dataclass(frozen=True)
class LevelSpecs:
    """Size and time limit of one level."""

    width: int = MAZE_SIZE
    height: int = MAZE_SIZE
    level_max_time: int = 90


@dataclass(frozen=True)
class GameConfig:
    """The whole configuration."""

    seed: int | str = 42
    highscore_filename: str = "Highscores.json"
    rules: Rules = field(default_factory=Rules)
    game_specs: list[LevelSpecs] = field(
        default_factory=lambda: [LevelSpecs()])


def warn(message: str) -> None:
    """Print a configuration warning on stderr."""
    print(f"Warning: config: {message}", file=sys.stderr)


def read_int(data: dict[str, Any], key: str, default: int,
             low: int, high: int) -> int:
    """Return data[key] as an int clamped to [low, high], or the default."""
    if key not in data:
        return default
    value = data[key]
    if not isinstance(value, int) or isinstance(value, bool):
        warn(f"{key} = {value!r} is not an integer, using {default}")
        return default
    fixed = max(low, min(value, high))
    if fixed != value:
        warn(f"{key} = {value} is out of range [{low}, {high}], "
             f"using {fixed}")
    return fixed


def read_rules(data: Any) -> Rules:
    """Build the rules from the "rules" object."""
    if not isinstance(data, dict):
        warn("rules must be an object, using default rules")
        return Rules()
    return Rules(
        lives=read_int(data, "lives", Rules.lives, 1, MAX_LIVES),
        point_per_pacgum=read_int(
            data, "point_per_pacgum", Rules.point_per_pacgum, 0, MAX_POINTS),
        point_per_super_pacgum=read_int(
            data, "point_per_super_pacgum", Rules.point_per_super_pacgum,
            0, MAX_POINTS),
        point_per_ghost=read_int(
            data, "point_per_ghost", Rules.point_per_ghost, 0, MAX_POINTS),
    )


def read_levels(data: Any) -> list[LevelSpecs]:
    """Build the level list, skipping entries that are not objects."""
    if not isinstance(data, list) or not data:
        warn("game_specs must be a non-empty list, using one default level")
        return [LevelSpecs()]
    levels = []
    for item in data:
        if not isinstance(item, dict):
            warn(f"game_specs entry {item!r} is not an object, ignored")
            continue
        levels.append(LevelSpecs(
            width=read_int(item, "width", MAZE_SIZE, MAZE_SIZE, MAZE_SIZE),
            height=read_int(item, "height", MAZE_SIZE, MAZE_SIZE, MAZE_SIZE),
            level_max_time=read_int(item, "level_max_time",
                                    LevelSpecs.level_max_time,
                                    MIN_TIME, MAX_TIME),
        ))
    return levels or [LevelSpecs()]


def read_seed(data: dict[str, Any]) -> int | str:
    """Return the seed (an int or a string), or the default 42."""
    value = data.get("seed", 42)
    if isinstance(value, bool) or not isinstance(value, (int, str)):
        warn(f"seed = {value!r} is invalid, using 42")
        return 42
    return value


def read_filename(data: dict[str, Any]) -> str:
    """Return the highscore file name, or the default one."""
    value = data.get("highscore_filename", "Highscores.json")
    if not isinstance(value, str) or not value.strip():
        warn(f"highscore_filename = {value!r} is invalid, "
             "using 'Highscores.json'")
        return "Highscores.json"
    return value


def parse_config(filename: str = "config.json") -> GameConfig:
    """Read the config file and return a fully valid configuration."""
    try:
        with open(filename, "r", encoding="utf-8") as file:
            data = commentjson.load(file)
    except FileNotFoundError as e:
        raise FileNotFoundError(f"Could not open file: {e}") from e
    except OSError as e:
        raise ValueError(f"Could not read {filename}: {e}") from e
    except Exception as e:
        raise ValueError(f"Invalid JSON syntax in {filename}") from e
    if not isinstance(data, dict):
        warn("the file must contain a JSON object, using all defaults")
        return GameConfig()
    return GameConfig(
        seed=read_seed(data),
        highscore_filename=read_filename(data),
        rules=read_rules(data.get("rules", {})),
        game_specs=read_levels(data.get("game_specs", [{}])),
    )
