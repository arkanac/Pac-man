import pygame
import numpy as np
from typing import Any
from pacman.error import ViewError
from pathlib import Path


def initialisation() -> None:
    """Initialize import modules"""
    pygame.init()


def new_window(width: int, height: int) -> pygame.Surface:
    """Create and initialize a graphical window(width, height)"""
    return pygame.display.set_mode((width, height))


def quit_window() -> None:
    """Closing pygame window"""
    pygame.quit()


def new_image(width: int, height: int) -> pygame.Surface:
    """Create an image on top of the window or other
    images size(width, height)"""
    return pygame.Surface((width, height))


def update_window() -> None:
    """Tells X11 we need to update the current physical screen
    with the current img buffer"""
    pygame.display.update()


def load_sprite(path: Path | str) -> pygame.Surface:
    """Translating the png sprite into a pygame image"""
    try:
        picture = pygame.image.load(path).convert_alpha()
        return picture
    except (FileNotFoundError, ValueError) as e:
        raise ViewError(e)


def blit_img(image: pygame.Surface,
             dest_screen: pygame.Surface,
             coords: tuple[int, int]) -> None:
    """Project the choosen img onthe the screen"""
    dest_screen.blit(image, coords)


def to_buffer(sprite: pygame.Surface,
              set_black_transparency: bool = True) -> np.ndarray:
    """Draw the sprite onto the image buffer"""
    pixels = pygame.surfarray.pixels2d(sprite)

    if set_black_transparency:
        masks = sprite.get_masks()

        rgb_mask = masks[0] | masks[1] | masks[2]

        pixels[(pixels & rgb_mask) == 0] = 0

    return pixels.T.ravel()


def get_data_addr(image: pygame.Surface) -> np.ndarray:
    """Create a new 2D array that directly
    references the pixel values in a Surface"""
    return pygame.surfarray.pixels2d(image)


def destroy_image(image: pygame.Surface) -> None:
    """The img need to be unlocked to blit """
    image.unlock()


def get_events() -> list[pygame.event.Event] | Any:
    """Getting events from event queue"""
    return pygame.event.get()


def get_padding() -> int:
    """Return a fixed padding value"""
    return 500


def clear_window(window: pygame.Surface) -> None:
    """Clear the buffer with zeros (memset)"""
    window.fill((0, 0, 0))
