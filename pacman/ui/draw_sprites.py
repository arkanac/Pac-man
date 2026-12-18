from . import mlx_wrapper
import pygame
import os
from pacman.maze import Direction
import time


class HandleSprite():
    def __init__(self, padding_x: int, padding_y: int, edge_size: int):
        dot_path = "pacman/ui/sprites/dot.png"
        super_dot_path = "pacman/ui/sprites/sp_pacgum.png"

        self.highscore_fill = mlx_wrapper.load_sprite(
            "pacman/ui/font/scenes/Highscore_fill.png")
        self.rules = mlx_wrapper.load_sprite("pacman/ui/font/scenes/Rules.png")
        self.menu = mlx_wrapper.load_sprite("pacman/ui/font/scenes/Menu.png")
        self.cheats = mlx_wrapper.load_sprite(
            "pacman/ui/font/scenes/Cheats.png")
        self.pause_0 = mlx_wrapper.load_sprite(
            "pacman/ui/font/scenes/Game_pause_0.png")
        self.pause_1 = mlx_wrapper.load_sprite(
            "pacman/ui/font/scenes/Game_pause_1.png")

        self.cheatmode = mlx_wrapper.load_sprite(
            "pacman/ui/sprites/hud/cheatmode.png")
        self.always = mlx_wrapper.load_sprite(
            "pacman/ui/sprites/hud/always.png")
        self.invincible = mlx_wrapper.load_sprite(
            "pacman/ui/sprites/hud/invincible.png")
        self.freeze = mlx_wrapper.load_sprite(
            "pacman/ui/sprites/hud/freeze.png")
        self.blinky = self.load_folder_sprite("pacman/ui/sprites/blinky")
        self.clyde = self.load_folder_sprite("pacman/ui/sprites/clyde")
        self.inky = self.load_folder_sprite("pacman/ui/sprites/inky")
        self.pinky = self.load_folder_sprite("pacman/ui/sprites/pinky")
        self.highscore_view = mlx_wrapper.load_sprite(
            "pacman/ui/font/scenes/Highscore_view.png")
        self.pacman = self.load_folder_sprite("pacman/ui/sprites/pacman_assets")

        self.blue_ghost = self.load_folder_sprite(
            "pacman/ui/sprites/frightened")

        self.eyes = self.load_folder_sprite("pacman/ui/sprites/eyes")
        self.alphabet = self.load_folder_sprite("pacman/ui/font/Pacman_font")
        self.higscore_alphabet = self.load_folder_sprite(
            "pacman/ui/font/Pacman_font_big")
        self.dot = mlx_wrapper.load_sprite(dot_path)
        self.super_dot = mlx_wrapper.load_sprite(super_dot_path)

        self.number = self.load_folder_sprite("pacman/ui/sprites/numbers")
        self.padding_y = padding_y
        self.padding_x = padding_x
        self.edge_size = edge_size
        self.line_thickness = 6
        self.time = time.perf_counter()
        self.dot_size = 50
        self.png_size = 64
        self.super_pac_size = 30

    def choose_sprite_direction(self, direction: Direction | None) -> int:
        if direction == Direction.E:
            return 0
        if direction == Direction.S:
            return 2
        if direction == Direction.W:
            return 4
        if direction == Direction.N:
            return 6
        return 0

    def choose_sprite_direction_pac(self, direction: Direction) -> int:
        if direction == Direction.S:
            return 0
        if direction == Direction.W:
            return 3
        if direction == Direction.E:
            return 6
        if direction == Direction.N:
            return 9
        return 0

    def get_real_pos(self, pos: tuple[int, int], sprite_name: str
                     ) -> tuple[int, int]:
        x0, y0 = pos
        if sprite_name in ["blinky", "clyde", "inky", "pinky"]:
            size = self.png_size
        if sprite_name == "super_pacgum":
            size = self.super_pac_size
        else:
            size = self.dot_size

        y = (y0 + self.padding_y + self.edge_size // 2) - size // 2
        x = (x0 + self.padding_x + self.edge_size // 2) - size // 2
        return (x, y)

    def spawn_sprite(self, surface, sprite_name: str, pos: tuple[int, int],
                     direction: Direction | None) -> None:
        x0, y0 = pos
        x, y = self.get_real_pos((x0, y0), sprite_name)
        offset = 0
        if sprite_name in ["blinky", "clyde", "inky", "pinky", "pacman"]:
            offset = x0 % 2 + y0 % 2
        index = self.choose_sprite_direction(direction) + offset
        match sprite_name:
            case "blinky":
                mlx_wrapper.blit_img(self.blinky[index], surface, (x, y))
            case "clyde":
                mlx_wrapper.blit_img(self.clyde[index], surface, (x, y))
            case "inky":
                mlx_wrapper.blit_img(self.inky[index], surface, (x, y))
            case "pinky":
                mlx_wrapper.blit_img(self.pinky[index], surface, (x, y))
            case "eyes":
                mlx_wrapper.blit_img(self.eyes[index], surface, (x, y))
            case "blue":
                index = x0 % 2 + y0 % 2
                mlx_wrapper.blit_img(self.blue_ghost[index], surface, (x, y))
            case "pacgum":
                mlx_wrapper.blit_img(self.dot, surface, (x, y))
            case "super_pacgum":
                mlx_wrapper.blit_img(self.super_dot, surface, (x, y))
            case "pacman":
                mlx_wrapper.blit_img(self.pacman[3], surface, (x, y))

    def load_folder_sprite(self, path: str) -> list[pygame.Surface]:
        """open and load a folder with sprites"""
        sp_list: list[pygame.Surface] = []
        name_list: list[str] = []
        for file_name in os.listdir(path):
            name_list.append(file_name)
        name_list.sort()
        for file_name in name_list:
            sp_list.append(mlx_wrapper.load_sprite(f"{path}/{file_name}"))
        return sp_list

    def spawn_pacman(self, surface, pos: tuple[int, int],
                     direction: Direction | None):
        x0, y0 = pos

        x, y = self.get_real_pos((x0, y0), "pacman")
        delta = time.perf_counter() - self.time
        offset = 0
        frame_duration = 0.10
        if delta > frame_duration:
            offset = 1
        if delta > frame_duration * 2:
            offset = 2
        if delta > frame_duration * 3:
            self.time = time.perf_counter()
        index = self.choose_sprite_direction_pac(direction) + offset
        mlx_wrapper.blit_img(self.pacman[index], surface, (x, y))

    def write_nbr(self, surface, pos: tuple[int, int], number: str):
        for i, char in enumerate(number):
            x, y = pos
            x += i*60
            mlx_wrapper.blit_img(self.number[int(char)], surface, (x, y))

    def write(self, surface, pos: tuple[int, int], text: str):
        x, y = pos
        for i, letter in enumerate(text):
            if letter.isalpha():
                x += 60
                index = ord(letter)
                if index >= 97:
                    index -= 97
                else:
                    index -= 65
                mlx_wrapper.blit_img(self.alphabet[index], surface, (x, y))

    def write_highscore(self, surface, pos: tuple[int, int], text: str):
        x, y = pos
        for i, letter in enumerate(text):
            if letter.isalpha():
                x += 65
                index = ord(letter)
                if index >= 97:
                    index -= 97
                else:
                    index -= 65
                mlx_wrapper.blit_img(self.higscore_alphabet[index],
                                     surface, (x, y))
