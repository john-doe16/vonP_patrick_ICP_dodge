import numpy as np
import pygame as pg
from settings import FIRE_BRIGHTNESS, FIRE_COLOR, FIRE_COLORS

### AI GENERATED CHANGE THIS LATER.

# Doom fire palette: index 0 = dark, 36 = white
BASE_PALETTE = np.array([
    (7,7,7),(31,7,7),(47,15,7),(71,15,7),(87,23,7),(103,31,7),(119,31,7),
    (143,39,7),(159,47,7),(175,63,7),(191,71,7),(199,71,7),(223,79,7),
    (223,87,7),(223,87,7),(215,95,7),(215,95,7),(215,103,15),(207,111,15),
    (207,119,15),(207,127,15),(207,135,23),(199,135,23),(199,143,23),
    (199,151,31),(191,159,31),(191,159,31),(191,167,39),(191,167,39),
    (191,175,47),(183,175,47),(183,183,47),(183,183,55),(207,207,111),
    (223,223,159),(239,239,199),(255,255,255),
], dtype=np.uint8)
MAX_HEAT = len(BASE_PALETTE) - 1

class Fire:
    """Doom-style fire. reach = fraction of the grid height the flames climb."""

    def __init__(self, w, h, scale, reach=0.9, transparent=False):
        self.w, self.h, self.scale = w, h, scale
        self.transparent = transparent
        self.heat = np.zeros((h, w), dtype=np.int16)
        self.heat[-1, :] = MAX_HEAT
        self.color = FIRE_COLOR              # starting values come from settings.py
        self.brightness = FIRE_BRIGHTNESS
        self._build_palette()
        self.small = pg.Surface((w, h))
        self.rows = np.arange(h - 1)[:, None]
        self.cols = np.arange(w)[None, :]
        self.timer = 0.0
        # chance per row of cooling by 1: heat hits 0 right at `reach` of the height
        self.cool_chance = min(1.0, MAX_HEAT / (h * reach))

    def _build_palette(self):
        # Reorder the RGB channels for the color (white stays white), then dim.
        # Unknown color names fall back to red.
        order = list(FIRE_COLORS.get(self.color, (0, 1, 2)))
        self.palette = (BASE_PALETTE[:, order] * self.brightness).astype(np.uint8)

    def set_color(self, name):
        """Change the fire color live. name is a key of FIRE_COLORS in settings.py."""
        self.color = name
        self._build_palette()

    def set_brightness(self, value):
        """Change the brightness live. 1.0 = full, 0.0 = black (clamped to that range)."""
        self.brightness = max(0.0, min(1.0, value))
        self._build_palette()

    def update(self, dt, step=1 / 30):
        self.timer += dt
        if self.timer < step:
            return
        self.timer = 0.0
        below = self.heat[1:]
        shift = np.random.randint(-1, 2, size=below.shape)
        src_x = (self.cols + shift) % self.w
        decay = (np.random.random(below.shape) < self.cool_chance).astype(np.int16)
        self.heat[:-1] = np.maximum(below[self.rows, src_x] - decay, 0)

    def draw(self, screen, topleft=(0, 0)):
        rgb = self.palette[self.heat]
        pg.surfarray.blit_array(self.small, rgb.swapaxes(0, 1))
        if self.transparent:
            self.small.set_colorkey((0, 0, 0))      # black shows the wallpaper through
        big = pg.transform.scale(self.small, (self.w * self.scale, self.h * self.scale))
        screen.blit(big, topleft)