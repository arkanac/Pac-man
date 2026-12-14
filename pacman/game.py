from pacman.entities import Player, Ghost, GhostState
from pacman.config import GameConfig
from pacman.ghost_ai import create_ghost
from pacman.level import build_level
from pacman.cheats import Cheat
from enum import Enum, unique

TURN_PER_SECOND = 3
FRIGHTEN_TURN = 6 * TURN_PER_SECOND
DEATH_TURNS = TURN_PER_SECOND
MIN_LEVELS = 10


@unique
class GameState(Enum):
    """The three possible states of the game."""

    PLAYING = 1
    GAME_OVER = 2
    VICTORY = 3
    DYING = 4


class Game:
    """Run a Pac-Man game: levels, player, ghosts, score and timer."""

    def __init__(self, config: GameConfig) -> None:
        """Build level 1, the player and the ghosts from the config."""
        self.config = config
        self.rules = config.rules
        self.current_level = 1
        self.level = build_level(config, self.current_level)
        self.player = Player(*self.level.player_spawn, self.level.grid,
                             config.rules.lives)
        self.score: int = 0
        self.ghosts: list[Ghost] = create_ghost(self.level, self.player)
        self.total_levels = max(MIN_LEVELS, len(self.config.game_specs))
        self.time_left = self.level.max_time * TURN_PER_SECOND
        self.cheats = Cheat()
        self.state = GameState.PLAYING
        self.death_timer = 0

    def next_level(self) -> None:
        """Load the next level and reset the timer, player and ghosts."""
        self.current_level += 1
        self.level = build_level(self.config, self.current_level)
        self.time_left = self.level.max_time * TURN_PER_SECOND
        self.player.new_level(*self.level.player_spawn, self.level.grid)
        self.ghosts = create_ghost(self.level, self.player)

    def _player_step(self) -> None:
        self.player.move()
        coord = self.player.position()
        if coord in self.level.pacgums:
            self.level.pacgums.discard(coord)
            self.score += self.rules.point_per_pacgum
        elif coord in self.level.super_pacgums:
            self.level.super_pacgums.discard(coord)
            for ghost in self.ghosts:
                ghost.frighten(FRIGHTEN_TURN)
            self.score += self.rules.point_per_super_pacgum
        self.check_collision()

    def turn(self) -> None:
        """Play one turn: move, eat, move ghosts, check collisions, tick."""
        if self.state is GameState.DYING:
            self._update_death()
            return
        if self.state is not GameState.PLAYING:
            return
        self._apply_always_edible()
        self._player_step()
        for ghost in self.ghosts:
            if self.state is GameState.PLAYING:
                if self.cheats.freeze:
                    ghost.prev_position()
                else:
                    ghost.move()
                self.check_collision()
            else:
                ghost.prev_position()
        self._apply_always_edible()
        if not self.cheats.freeze:
            self.time_left -= 1
        self.check_game_state()

    def check_collision(self) -> None:
        """Resolve Pac-Man / ghost collisions according to ghost state."""
        p_pos = self.player.position()
        for ghost in self.ghosts:
            g_pos = ghost.position()
            if p_pos == g_pos:
                if ghost.state == GhostState.NORMAL:
                    if self.cheats.invincible:
                        continue
                    self._kill_player()
                    return
                elif ghost.state == GhostState.EDIBLE:
                    self.score += self.rules.point_per_ghost
                    ghost.state = GhostState.EATEN

    def _kill_player(self) -> None:
        """Lose a life and start the death pause."""
        self.player.lose_life()
        self.state = GameState.DYING
        self.death_timer = DEATH_TURNS

    def _update_death(self) -> None:
        """Freeze everybody, count down, then respawn or end the game."""
        self.player.prev_position()
        for ghost in self.ghosts:
            ghost.prev_position()
        self.death_timer -= 1
        if self.death_timer > 0:
            return
        if self.player.is_dead():
            self.state = GameState.GAME_OVER
            return
        self.player.respawn()
        for ghost in self.ghosts:
            ghost.respawn()
        self.time_left = self.level.max_time * TURN_PER_SECOND
        self.state = GameState.PLAYING

    def win(self) -> bool:
        """Return True when no pacgum nor super-pacgum is left."""
        p = len(self.level.pacgums)
        sp = len(self.level.super_pacgums)
        return p == 0 and sp == 0

    def is_last_level(self) -> bool:
        """Return True if the current level is the last one."""
        return self.current_level >= self.total_levels

    def skip_level(self) -> None:
        """Cheat: empty the current level so it counts as won."""
        self.level.pacgums.clear()
        self.level.super_pacgums.clear()

    def time_up(self) -> bool:
        """Return True when the level timer has run out."""
        return self.time_left <= 0

    def check_game_state(self) -> None:
        """Update the game state: next level, victory or death pause."""
        if self.state is not GameState.PLAYING:
            return
        if self.win():
            if self.is_last_level():
                self.state = GameState.VICTORY
            else:
                self.next_level()
            return
        if self.time_up():
            self._kill_player()

    def _apply_always_edible(self) -> None:
        """Cheat: keep every ghost edible."""
        if self.cheats.always_edible:
            for ghost in self.ghosts:
                if ghost.count <= 2:
                    ghost.frighten(FRIGHTEN_TURN)

    def get_state_cheat(self, cheatcode: str) -> bool:
        """Return the state of the given cheatcode in parameters"""
        match cheatcode:
            case "cheatmode":
                return self.cheats.cheat_enabled
            case "invincible":
                return self.cheats.invincible
            case "edible":
                return self.cheats.always_edible
            case "freeze":
                return self.cheats.freeze
