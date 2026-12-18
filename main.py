# This file was created by: Patrick Von Ploennies
# Content inspired by: Chris Bradfield
# Solemnly swear to create concise and informative comments.
 
'''
# The game engine consists of 4 basic components
# Input - keys, buttons, voice, mouse, touch, breath, movement, control stick
# Process - input processed (direction of control, magnitude)
# (Store)

GOALS: Defeat every boss in sequence
RULES: Time, Movement, Health
FEEDBACK: Enemey hit sounds & effects, Health loss sounds.
FREEDOM: movement and shooting thats it
'''

'''
TODO:
Bosses & Movement patterns.
'''
 
import pygame as pg
from os import path
from settings import *
from sprites import *
from EnemyDefs import *
from utils import *
from fire import Fire
from levels import *
from EnemyDefs import *

# The Game class is a blueprint for the entire game.
class Game:

    def __init__(self):

        pg.init()
        pg.mixer.init()
        self.screen = pg.display.set_mode((WIDTH, HEIGHT), pg.SCALED | pg.FULLSCREEN)
        self.width, self.height = self.screen.get_size()

        self.clock = pg.time.Clock()

        self.running = True
        self.playing = True

        self.highscore = 0
        self.coins = 0
        self.enemies_left = 0
        self.enemies_to_spawn = 0
        self.spawn_timer = 0
        self.level_timer = 0
        self.enemy_ind = 0
        self.enemy = 0
        self.levels = list(LEVELS[1].values())
        self.current_ind = 0
        self.current_level = self.levels[self.current_ind]
        self.levels_complete = False

        self.dt = self.clock.tick(FPS) / 1000
        self.font_name = pg.font.match_font('arial')
        self.font = pg.font.Font(self.font_name,24)


    # Load relevent data like maps and sound.
    def load_data(self, map):
        self.game_dir = path.dirname(__file__)
        self.game_save_file = path.join(self.game_dir, "SaveFile.txt")
        self.img_dir = path.join(self.game_dir, 'images')
        background = pg.image.load(path.join(self.img_dir, "background.png")).convert()
        self.wallpaper = pg.transform.scale(background, (self.width, self.height))
        self.map = Map(path.join(self.game_dir,map))

        # sound handling #
        self.snd_dir = path.join(self.game_dir,'sounds')
        def sound(filepath): return pg.mixer.Sound(path.join(self.snd_dir,filepath))

        self.pickup_snd = sound('coin.wav')
        self.shoot_snd = sound('shoot.wav')
        self.death_snd = sound('explosion.wav')
        self.hit_snd = sound('player_hit.wav')
        self.background_music = path.join(self.snd_dir,'bg_music.wav')

        self.hit_snd.set_volume(1.0)

        # attempt to find file, if not build a file
        try:
            with open(self.game_save_file, "x", encoding="utf-8") as file:
                file.write("Hello, World!")
            print("File created successfully.")
        except FileExistsError:
            print("File already exists. No action taken.")

        # open file and try to set high score with except set high score to zero
        with open(self.game_save_file, 'r') as f:
            try:
                self.highscore = int(f.read())
            except:
                self.highscore = 0
                print("high score is zero")

    # Load and initialize relevant files.
    def new(self):
        self.load_data('level1.txt')
        # Initialize groups.
        self.all_sprites = pg.sprite.Group()
        self.all_particles = pg.sprite.Group()
        self.all_walls = pg.sprite.Group()
        self.projectiles = pg.sprite.Group()
        self.all_coins = pg.sprite.Group()
        self.all_tiles = pg.sprite.Group()
        self.all_ui = pg.sprite.Group()

        SCALE = 8
        self.fire = Fire(self.width // SCALE, self.height // SCALE, SCALE, reach=0.9)

        self.player = Player( self, self.screen.get_rect().centerx, self.screen.get_rect().centery - self.screen.get_rect().centery/4)

        ## Placeholder for spawning enemies.



        



        pg.mixer.music.load(self.background_music)
        pg.mixer.music.play(loops=-1)

    #  draw text on the screen somewhere
    def draw_text(self, text, size, color, x, y):
        text_surface = self.font.render(text, True, color)
        text_rect = text_surface.get_rect()
        text_rect.midtop = (x,y)
        self.screen.blit(text_surface, text_rect)

    def run(self):
        # main loop
        while self.running:
            self.dt = self.clock.tick(FPS) / 1000

            self.events() # input
            self.update() # process
            self.draw() # output

    def blank(self):
        # Kill all projectiles, used by blank ability in the future,
        for i in self.projectiles: # Shouldn't include player projectiles
            i.kill()

    # This code handles processing player input.

    def quit(self):
        with open(path.join(self.game_dir, self.game_save_file), 'w') as f:
            if self.highscore > self.coins:
                f.write(str(self.highscore))
            else:
                f.write(str(self.coins))
            if self.playing:
                self.playing = False
            self.running = False
        
    def events(self):
        for event in pg.event.get():
            if event.type == pg.QUIT:
                self.quit()

    # Update all sprites.
    def update(self):  
        self.all_sprites.update()
        self.all_coins.update()
        self.fire.update(self.dt)

        if self.levels_complete:
            return

        if self.level_timer > 0:
            self.level_timer = max(0, self.level_timer - self.dt)
            if self.level_timer > 0:
                return

        if self.enemies_left <= 0:
            if self.enemy_ind >= len(self.current_level):
                self.current_ind += 1
                self.enemy_ind = 0
                if self.current_ind >= len(self.levels):
                    self.levels_complete = True
                    return
                self.current_level = self.levels[self.current_ind]
                self.level_timer = 1
                return
            self.enemy = list(self.current_level.values())[self.enemy_ind]
            self.enemies_left = self.enemy[1]
            self.enemies_to_spawn = self.enemy[1]
            self.spawn_timer = 0
            self.enemy_ind += 1

        if self.enemies_to_spawn > 0:
            self.spawn_timer -= self.dt
            if self.spawn_timer <= 0:
                if self.enemy[0] == "FAIRY":
                    Enemy(self, self.screen.get_rect().centerx, self.screen.get_rect().centery - 100, FAIRY)
                elif self.enemy[0] == "EYEMAN":
                    Enemy(self, self.screen.get_rect().centerx, self.screen.get_rect().centery - 100, EYEMAN)
                elif self.enemy[0] == "SMALLE":
                    Enemy(self, self.screen.get_rect().centerx, self.screen.get_rect().centery - 100, SMALLE)
                elif self.enemy[0] == "CROW":
                    Boss(self, self.screen.get_rect().centerx, self.screen.get_rect().centery, CROW)
                elif self.enemy[0] == "BALLMAN":
                    Boss(self, self.screen.get_rect().centerx, self.screen.get_rect().centery, BALLMAN)
                self.enemies_to_spawn -= 1
                self.spawn_timer = 1

                        
    # Draw the current screen
    def draw(self):
        self.screen.fill(BLACK)
        self.screen.blit(self.wallpaper, (0, 0))
        self.fire.draw(self.screen, (0, 0))
        self.all_sprites.draw(self.screen)
        self.all_sprites.draw(self.screen)

        self.draw_text("FPS: " + str(floor(1/self.dt)), 24, WHITE, WIDTH/ 2, HEIGHT / 4)
        self.draw_text(f"Points: {self.coins}", 24, WHITE, WIDTH/ 2, HEIGHT / 9)
        self.draw_text(f"Highscore: {self.highscore}", 24, WHITE, WIDTH/ 2, HEIGHT / 13)
        self.draw_text(f"Arrow Keys to move, Z to shoot", 24, WHITE, WIDTH/ 2, HEIGHT / 23)
        if self.levels_complete:
            self.draw_text("You won!", 24, WHITE, WIDTH / 2, HEIGHT / 2)
        
        pg.display.flip()

if __name__ == "__main__": #mc
    g = Game()

g.new()

while g.running:

    g.run()

pg.quit()
 