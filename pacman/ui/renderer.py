from . import mlx_wrapper
from . import draw_sprites
from . import maze_draw
from pacman.game import Game, GameState, DEATH_TURNS
from pacman.entities import GhostState, Entity
import pygame
from pacman.state import gamectx, WindowState


class Renderer():
    def __init__(self, width, height):
        """Useful variables for setting up the Visual Engine"""
        self.image = None
        self.pixels = None
        self.screen = None
        self.width = width
        self.height = height
        self.x_padding = 500
        self.y_padding = 200

    def clip_rect(self, x0: int, x1: int, y0: int, y1: int):
        """Clip the bounding box to ensure no visual errors"""
        return (
            max(0, x0),
            min(self.width, x1),
            max(0, y0),
            min(self.height, y1)
            )

    def fill_rectangle(
            self, x0: int, x1: int, y0: int, y1: int, color: str, img) -> None:
        x0, x1, y0, y1 = self.clip_rect(x0, x1, y0, y1)
        self.pixels = mlx_wrapper.get_data_addr(img)
        self.pixels[x0:x1, y0:y1] = color


class PrototypeRendering():
    def __init__(self, game: Game) -> None:
        self.width = 2500
        self.height = 1900
        self.menu_x = (self.width - 1199) // 2
        self.menu_y = (self.height - 1368) // 2
        self.engine: Renderer
        self.sp: draw_sprites.HandleSprite
        self.entities: pygame.Surface
        self.maze: maze_draw.MazeDrawing
        self.window: pygame.Surface
        self.maze_img: pygame.Surface
        self.game = game
        self.player = self.game.player
        self.edge = 100

    def _screen_pos(self, entity: Entity, t: float) -> tuple[int, int]:
        """Pixel position of an entity, sliding from its previous cell."""
        x = entity.prev_x + (entity.x - entity.prev_x) * t
        y = entity.prev_y + (entity.y - entity.prev_y) * t
        return (int(x * self.edge), int(y * self.edge))

    def draw_pacman(self, t: float) -> None:
        """Draw Pac-Man facing its direction, at its sliding position."""
        direction = self.game.player.current_direction
        self.sp.spawn_pacman(self.entities, self._screen_pos(self.game.player,
                                                             t), direction)

    def draw_pacgum(self):
        pacgums = self.game.level.pacgums

        for pacgum in pacgums:
            x, y = pacgum
            self.sp.spawn_sprite(self.entities, "pacgum",
                                 (x*self.edge, y*self.edge), None)

    def draw_super_pacgums(self):
        super_pacgum = self.game.level.super_pacgums

        for sp in super_pacgum:
            x, y = sp
            self.sp.spawn_sprite(self.entities,
                                 "super_pacgum", (x*self.edge, y*self.edge), None)

    def draw_entities(self, t: float) -> None:
        """Draw each ghost with its own sprite and state."""
        state = self.game.state
        if state is GameState.GAME_OVER or (
                state is GameState.DYING
                and self.game.death_timer < DEATH_TURNS):
            return
        for ghost in self.game.ghosts:
            if ghost.state is GhostState.EATEN:
                name = "eyes"
            if ghost.state is GhostState.EDIBLE:
                name = "blue"
            if ghost.state is GhostState.NORMAL:
                name = type(ghost).__name__.lower()
            self.sp.spawn_sprite(self.entities, name,
                                 self._screen_pos(ghost, t), ghost.current_direction)

    def hud(self):
        sprite_size = 64
        lives_nbr = self.player.lives
        self.sp.write_nbr(self.entities, (500, 100), str(self.game.score))
        self.sp.write_highscore(self.entities, (1100, 110), "TIME")
        self.sp.write_nbr(self.entities, (1500, 100), str(self.game.time_left))
        i = 0
        if self.game.get_state_cheat(cheatcode="cheatmode"):
            mlx_wrapper.blit_img(self.sp.cheatmode, self.entities, (10, 10))
        if self.game.get_state_cheat(cheatcode="freeze"):
            mlx_wrapper.blit_img(self.sp.freeze, self.entities, (10, 90))
        if self.game.get_state_cheat(cheatcode="invincible"):
            mlx_wrapper.blit_img(self.sp.invincible, self.entities, (10, 50))
        if self.game.get_state_cheat(cheatcode="edible"):
            mlx_wrapper.blit_img(self.sp.always, self.entities, (10, 130))
        mlx_wrapper.blit_img(
                        self.sp.cheats, self.entities,
                        (5, (self.height - 868) // 2))
        while i < lives_nbr:
            self.sp.spawn_sprite(
                self.entities, "pacman", (i * sprite_size, 100 * 15), None)
            i += 1

    def draw_highscores(self, entry: list[tuple[str, int]]) -> None:
        x_start_score = 1300
        x_start_name = 590
        y_start_score = 340
        y_start_name = 350
        for highscore in entry:
            y_start_name += 120
            y_start_score += 120
            start_score = x_start_score, y_start_score
            start_name = x_start_name, y_start_name
            self.sp.write_nbr(self.window,
                              start_score, str(highscore.score))
            self.sp.write_highscore(self.window, start_name,
                                    highscore.name)

    def draw(self, name: str | list, t: float = 0.0) -> None:
        """Draw one frame of the game"""
        if gamectx.state == WindowState.PAUSE:
            mlx_wrapper.blit_img(self.sp.pause_0, self.window,
                                 (self.menu_x, self.menu_y))
        elif gamectx.state == WindowState.HIGHSCORES_VIEW:
            mlx_wrapper.clear_window(self.window)
            mlx_wrapper.blit_img(self.sp.highscore_view, self.window,
                                 (self.menu_x, self.menu_y))
            self.draw_highscores(name)
        elif gamectx.state == WindowState.HIGHSCORES_FILL:
            mlx_wrapper.clear_window(self.window)
            mlx_wrapper.blit_img(self.sp.highscore_fill, self.window,
                                 (self.menu_x, self.menu_y))
            if name is not None:
                self.sp.write_highscore(self.window, (750, 700), name)
        elif gamectx.state == WindowState.MENU:
            mlx_wrapper.clear_window(self.window)
            mlx_wrapper.blit_img(self.sp.menu, self.window,
                                 (self.menu_x, self.menu_y))
        elif gamectx.state == WindowState.RULES:
            mlx_wrapper.blit_img(self.sp.rules, self.window,
                                 (self.menu_x, self.menu_y))
        elif gamectx.state == WindowState.GAME:
            mlx_wrapper.clear_window(self.maze_img)
            self.draw_pacgum()
            self.draw_super_pacgums()
            self.draw_entities(t)
            self.hud()
            self.draw_pacman(t)
            mlx_wrapper.blit_img(self.entities, self.maze_img, (0, 0))
            mlx_wrapper.clear_window(self.window)
            mlx_wrapper.clear_window(self.entities)
            self.maze.draw_maze(self.game.level.grid)
            self.engine.pixels = None
            mlx_wrapper.blit_img(self.maze_img, self.window, (0, 0))
        mlx_wrapper.update_window()

    def setup(self):
        """Create the window, images and sprites"""
        mlx_wrapper.initialisation()
        self.window = mlx_wrapper.new_window(self.width, self.height)
        self.maze_img = mlx_wrapper.new_image(self.width, self.height)
        self.maze_file = self.game.level.grid
        self.engine = Renderer(self.width, self. height)
        self.sp = draw_sprites.HandleSprite(
            self.engine.x_padding, self.engine.y_padding, self.edge)
        self.maze = maze_draw.MazeDrawing(self.engine, self.maze_img, self.edge)
        self.maze.draw_maze(self.game.level.grid)
        self.engine.pixels = None
        self.entities = mlx_wrapper.new_image(
            self.engine.width, self.engine.height)
        
        
    def set_game(self, game: Game) -> None:
        """Draw a new game from now on."""
        self.game = game
        self.player = game.player
