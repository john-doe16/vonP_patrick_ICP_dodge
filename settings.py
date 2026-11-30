# Game settings'
import pygame as pg

WIDTH = 800
HEIGHT = 800

TILESIZE = 32
SPRITE_SCALE = 1.0

FPS = 60

# Colors
WHITE = (255 , 255 , 255)
BLUE = (0, 0, 255)
GREEN = (0,255,0)
RED = (255,0,0)
BLUE = (0,0,255)
CYAN = (0,0,125)
BLACK = (0,0,0)
YELLOW = (255,255,0)

FIRE_BRIGHTNESS = 0.6
FIRE_COLOR = "blue"
FIRE_COLORS = {
    "red":    (0, 1, 2),
    "blue":   (2, 1, 0),
    "green":  (1, 0, 2),
    "purple": (1, 2, 0),
    "pink":   (0, 2, 1),
}

# Player Settings
PLAYER_SPEED = 300
PLAYER_ACC = 30

        # if self.part_type == "Expand":
        #     self.image_name = "Wave1.png"
        #     self.LIFETIME = 0.5
        #     self.size_goal = 1.3
        #     self.alpha_goal = 0
        # if self.part_type == "Coin":
        #     self.image_name = "coin.png"
        #     self.spritesheet = Spritesheet(path.join(self.game.img_dir,"coin.png"))
        #     self.LIFETIME = 0.25
        #     self.size_goal = 1.1
        #     self.alpha_goal = 0

PARTICLE_DEFS = {
    "Expand" : {
        "Image" : "Wave1.png",
        "Lifetime" : 0.5,
        "Size" : 1.3,
        "Alpha" : 0
    },
    "Coin" : {
        "Image" : "coin.png",
        "Lifetime" : 0.25,
        "Size" : 1.1,
        "Alpha" : 0
    },
}

PLAYER_HIT_RECT = pg.Rect(0,0, TILESIZE - 20, TILESIZE - 20)
ENEMY_HIT_RECT = pg.Rect(0,0, TILESIZE - 5, TILESIZE - 5)

KEYBINDS = {
    "MoveUp" : pg.K_UP,
    "MoveDown" : pg.K_DOWN,
    "MoveLeft" : pg.K_LEFT,
    "MoveRight" : pg.K_RIGHT,
    "Shoot" : pg.K_z,
    "Bomb" : pg.K_x
}