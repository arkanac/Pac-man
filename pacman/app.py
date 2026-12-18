import time
from .config import parse_config
from .game import TURN_PER_SECOND, Game, GameState
from .maze import Direction
from .ui.renderer import PrototypeRendering
from .ui.keys import ProcessKeys, KeyAction
from .ui.mlx_wrapper import quit_window
from pacman.state import gamectx, WindowState
from pacman.highscore import HighscoreBoard, NameInput


FPS = 60
FRAME_DURATION = 1 / FPS
TURN_DURATION = 1 / TURN_PER_SECOND


def handle_cheat(game: Game, action: str) -> None:
    """Apply a cheat action; only TOGGLE_CHEAT works when cheats are off."""
    if action == "TOGGLE_CHEAT":
        game.cheats.toggle_cheat()
        return
    if not game.cheats.cheat_enabled:
        return
    if action == "INVINCIBLE":
        game.cheats.toggle_invincible()
    if action == "FREEZE":
        game.cheats.toggle_freeze()
    if action == "ALWAYS_EDIBLE":
        game.cheats.toggle_always_edible()
    if action == "SKIP_LEVEL":
        game.skip_level()
    if action == "EXTRA_LIFE":
        game.player.add_life()


class App:
    """Run  the game loop"""
    def __init__(self, config_path: str):
        self.config = parse_config(config_path)
        self.highscore = HighscoreBoard(self.config.highscore_filename)
        self.highscore.load()
        self.game = Game(self.config)
        self.renderer = PrototypeRendering(self.game)
        self.renderer.setup()
        self.keys = ProcessKeys()
        self.accumulator = 0.0
        self.name_input: NameInput | None = None

    def new_game(self):
        self.game = Game(self.config)
        self.renderer.set_game(self.game)
        self.accumulator = 0.0

    def _update_game(self, action: KeyAction, dt: float) -> None:
        """Apply keys, play the turns that are due, then draw the game."""
        self.accumulator += dt
        if isinstance(action, Direction):
            self.game.player.set_direction(action)
        elif isinstance(action, str):
            handle_cheat(self.game, action)
        while self.accumulator >= TURN_DURATION:
            self.accumulator -= TURN_DURATION
            self.game.turn()
            if self.game.state in (GameState.GAME_OVER, GameState.VICTORY):
                self.name_input = NameInput(self.game.score)
                gamectx.state = WindowState.HIGHSCORES_FILL
                self.new_game()
                return
        self.renderer.draw(self.name_input, self.accumulator / TURN_DURATION)
        if gamectx.state == WindowState.HIGHSCORES_FILL:
            self.renderer.draw_highscores(self.highscore.scores)

    def _update_name_entry(self, action: KeyAction) -> None:
        """Apply a key to the name entry; save and go to the menu on submit."""
        if self.name_input is None:
            return
        if isinstance(action, tuple):
            self.name_input.add_char(action[1])
        elif action == "BACKSPACE":
            self.name_input.backspace()
        elif action == "SUBMIT":
            entry = self.name_input.submit()
            if entry is not None:
                self.highscore.add(entry)
                self.highscore.save()
                self.name_input = None
                gamectx.state = WindowState.MENU

    def run(self) -> None:
        """Run the main loop until the player quits."""
        running = True
        previous = time.perf_counter()
        while running:
            start = time.perf_counter()
            dt = start - previous
            previous = start
            action = self.keys.handle_keys()
            if gamectx.state == WindowState.HIGHSCORES_VIEW:
                self.renderer.draw(self.highscore.scores)
            if gamectx.state in (WindowState.MENU, WindowState.RULES,
                                 WindowState.PAUSE):
                self.renderer.draw(None)
            if gamectx.state == WindowState.HIGHSCORES_FILL:
                self.renderer.draw(self.name_input.name)
                self._update_name_entry(action)
            if gamectx.state == WindowState.GAME:
                self._update_game(action, dt)
            elapsed = time.perf_counter() - start
            if elapsed < FRAME_DURATION:
                time.sleep(FRAME_DURATION - elapsed)
            if action == "QUIT" or gamectx.state == WindowState.EXIT:
                running = False
        quit_window()
