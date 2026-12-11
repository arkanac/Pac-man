from pydantic import BaseModel, Field, StringConstraints, ValidationError
from typing import Annotated
import json
import sys

MAX_SCORES = 10


class HighscoreEntry(BaseModel):
    name: Annotated[str, StringConstraints(min_length=1, max_length=10,
                                           strip_whitespace=True,
                                           pattern=r"^[A-Za-z0-9 ]+$")]
    score: Annotated[int, Field(ge=0)]


class HighscoreBoard:
    """The top 10 highscores, loaded from and saved to a JSON file."""

    def __init__(self, filename: str) -> None:
        """Create an empty board bound to the given highscore file."""
        self.filename = filename
        self.scores: list[HighscoreEntry] = []

    def load(self) -> None:
        """Load the highscores, skipping anything missing or invalid."""
        try:
            with open(self.filename, "r", encoding="utf-8") as f:
                data = json.load(f)
        except FileNotFoundError:
            return
        except json.JSONDecodeError as e:
            print(f"Warning: {self.filename} is not valid JSON ({e}), "
                  "starting with empty highscores", file=sys.stderr)
            return
        except OSError as e:
            print(f"Warning: cannot read {self.filename} ({e}), "
                  "starting with empty highscores", file=sys.stderr)
            return
        if not isinstance(data, list):
            print(f"Warning: {self.filename} must contain a list, "
                  "starting with empty highscores", file=sys.stderr)
            return
        for entry in data:
            try:
                hs_entry = HighscoreEntry(**entry)
            except (ValidationError, TypeError):
                print(f"Warning: invalid highscore entry ignored: {entry}",
                      file=sys.stderr)
                continue
            self.scores.append(hs_entry)
        self.sort_and_trim()

    def sort_and_trim(self) -> None:
        """Sort scores from best to worst and keep the top MAX_SCORES."""
        self.scores.sort(key=lambda entry: entry.score, reverse=True)
        del self.scores[MAX_SCORES:]

    def add(self, entry: HighscoreEntry) -> None:
        self.scores.append(entry)
        self.sort_and_trim()