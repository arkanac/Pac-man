import sys
from pacman.app import App
from pacman.error import ViewError


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 pac-man.py <config.json>")
    try:
        App(sys.argv[1]).run()
    except (FileNotFoundError, ValueError, ViewError) as e:
        sys.exit(f"{e}")


if __name__ == "__main__":
    main()
