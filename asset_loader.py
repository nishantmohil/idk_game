from pathlib import Path

import pygame

BASE_DIR = Path(__file__).parent
ASSET_DIR = BASE_DIR / "assets"

_surface_cache: dict[str, pygame.Surface] = {}
_scaled_cache: dict[tuple[str, int], pygame.Surface] = {}


def load_sprite(name: str) -> pygame.Surface:
    if name not in _surface_cache:
        surface = pygame.image.load(ASSET_DIR / name).convert_alpha()
        _surface_cache[name] = trim_alpha(surface)
    return _surface_cache[name]


def scaled_sprite(name: str, diameter: float) -> pygame.Surface:
    size = max(4, int(diameter))
    key = (name, size)
    if key not in _scaled_cache:
        source = load_sprite(name)
        _scaled_cache[key] = pygame.transform.smoothscale(source, (size, size))
    return _scaled_cache[key]


def rotate_center(surface: pygame.Surface, angle: float) -> pygame.Surface:
    return pygame.transform.rotozoom(surface, angle, 1)


def blit_center(screen: pygame.Surface, image: pygame.Surface, position: pygame.Vector2) -> None:
    rect = image.get_rect(center=(round(position.x), round(position.y)))
    screen.blit(image, rect)


def icon_sprite(kind: str, diameter: float) -> pygame.Surface:
    icon_name = f"icon_{kind}.png"
    if not (ASSET_DIR / icon_name).exists():
        make_icons()
    return scaled_sprite(icon_name, diameter)


def make_icons() -> None:
    sheet = pygame.image.load(ASSET_DIR / "icons.png").convert_alpha()
    width, height = sheet.get_size()
    cell_width = width // 2
    cell_height = height // 3
    cells = {
        "shield": (0, 0),
        "speed": (1, 0),
        "weapon": (0, 1),
        "life": (1, 1),
        "bomb": (0, 2),
        "bullet": (1, 2),
    }
    for name, (col, row) in cells.items():
        rect = pygame.Rect(col * cell_width, row * cell_height, cell_width, cell_height)
        icon = pygame.Surface(rect.size, pygame.SRCALPHA)
        icon.blit(sheet, (0, 0), rect)
        pygame.image.save(trim_alpha(icon), ASSET_DIR / f"icon_{name}.png")


def trim_alpha(surface: pygame.Surface) -> pygame.Surface:
    rect = surface.get_bounding_rect(min_alpha=8)
    if rect.width == 0 or rect.height == 0:
        return surface
    trimmed = pygame.Surface(rect.size, pygame.SRCALPHA)
    trimmed.blit(surface, (0, 0), rect)
    return trimmed
