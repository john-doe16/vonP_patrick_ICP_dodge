from settings import *
from utils import *
import pygame as pg
import math
from pygame.sprite import Sprite
from os import path
from random import randint
from EnemyDefs import *
from patterns import PATTERNS, SHOT_PATTERNS

vec = pg.math.Vector2

def get_sprite_scale(sprite):
    return SPRITE_SCALE * sprite.SCALE

def scale_sprite_image(image, scale):
    if scale == 1:
        return image
    size = (max(1, round(image.get_width() * scale)),
            max(1, round(image.get_height() * scale)))
    return pg.transform.scale(image, size)

# Hit Rect
def collide_hit_rect(one,two):
    return one.hit_rect.colliderect(two.rect)

# Check if the player is touching a wall
def collide_with_walls(sprite,group,dir):
    if dir == 'x':
        hits = pg.sprite.spritecollide(sprite,group,False, collide_hit_rect)

        if hits:

            if hits[0].rect.centerx > sprite.rect.centerx:
                sprite.pos.x = hits[0].rect.left - sprite.hit_rect.width / 2
            if hits[0].rect.centerx < sprite.hit_rect.centerx:
                sprite.pos.x = hits[0].rect.right + sprite.hit_rect.width / 2

            sprite.vel.x = 0
        sprite.hit_rect.centerx = sprite.pos.x

    if dir == 'y':
        hits = pg.sprite.spritecollide(sprite,group,False, collide_hit_rect)

        if len(hits) > 0:

            if hits[0].rect.centery > sprite.hit_rect.centery:
                sprite.pos.y = hits[0].rect.top - sprite.hit_rect.height / 2
            if hits[0].rect.centery < sprite.hit_rect.centery:
                sprite.pos.y = hits[0].rect.bottom + sprite.hit_rect.height / 2

            sprite.vel.y = 0
        sprite.hit_rect.centery = sprite.pos.y

def create_sprite(game,scale,image):
    spritesheet = Spritesheet(path.join(game.img_dir,image))
    original_image = spritesheet.get_image(0,0,TILESIZE,TILESIZE)
    image = spritesheet.get_image(0,0,TILESIZE,TILESIZE)
    image = scale_sprite_image(image, scale)
    image.set_colorkey((0,0,0))
    rect = image.get_rect()
    return spritesheet,original_image,image,rect

# Repeated spawned particles
class Particle(Sprite):
    SCALE = 0.8
    LIFETIME = 0.5

    # Custom function designed to interpolate values from one to another based off a lifetime
    @staticmethod
    def tween(start, end, age, lifetime):
        t = min(age / lifetime, 1)
        return start + (end - start) * t

    # Initalize the particle
    def __init__(self, game, x, y,params = None):
        self.params = params
        self.game = game
        self.groups = game.all_sprites, game.all_particles
        Sprite.__init__(self, self.groups)

        self.size_goal = False
        self.alpha_goal = 0

        # Various particle types, Switch maybe for future?
        self.image_name = params["Image"]
        self.LIFETIME = params["Lifetime"]
        self.size_goal = params["Size"]
        self.alpha_goal = params["Alpha"]

        # Scale and define the image
        self.scale = get_sprite_scale(self)
        self.original_image = pg.image.load(
            path.join(self.game.img_dir, self.image_name)
        ).convert()
        self.original_image.set_colorkey((0,0,0))
        self.image = scale_sprite_image(self.original_image, self.SCALE)
        self.image.set_colorkey((0,0,0))
        self.rect = self.image.get_rect()

        # Relevant initialization
        self.age = 0
        self.pos = vec(x, y)
        self.vel = vec(0,0)
        self.rect.center = self.pos

        self.countdown = Cooldown()
        self.countdown.event_time = math.floor(pg.time.get_ticks() / 1000)


    def update(self):
        # Move based on countdown class.
        self.countdown.ticking()
        self.pos += (self.vel * self.game.dt)
        self.age += self.game.dt

        # I don't know why "is not false" works but true doesn't.
        if self.size_goal is not False:
            scale = self.tween(self.scale, self.size_goal, self.age, self.LIFETIME)
            self.image = scale_sprite_image(self.original_image, scale)
            self.image.set_colorkey((0,0,0))
        if self.alpha_goal is not False:
            self.image.set_alpha(self.tween(255,0, self.age, self.LIFETIME))
        self.rect = self.image.get_rect(center=self.pos)

        if self.age >= self.LIFETIME:
            self.kill()

# Define a pick-up able coin, should be replaced ltr.
class Coin(Sprite):
    SCALE = 1

    def __init__ (self, game, x,y, sx,sy):

        self.game = game
        self.groups = game.all_sprites, game.all_coins
        Sprite.__init__(self, self.groups)

        self.scale = get_sprite_scale(self)
    # Draw the image
        self.image = pg.image.load(path.join(self.game.img_dir, "coin.png"))
        self.image = pg.transform.scale(
            self.image,
            (max(1, round(TILESIZE * sx * self.scale)),
             max(1, round(TILESIZE * sy * self.scale))),
        )
        self.rect = self.image.get_rect()
        self.image.set_colorkey((0,0,0))


        self.x, self.y = x,y

        self.x = x
        self.y = y

    # Makes the coin fall down, prolly should use a constant.
    def update (self):
        self.y += 50 * self.game.dt
        self.rect.x = self.x
        self.rect.y = self.y

# Define the user-controlled player sprite
class Player(Sprite):
    SCALE = 2.0

    def __init__ (self, game, x,y):

        print("player created")

        self.game = game
        #provides us with raster images for use in animation
        self.groups = game.all_sprites
        Sprite.__init__(self, self.groups)

        self.scale = get_sprite_scale(self)
        self.spritesheet, self.original_image, self.image, self.rect = create_sprite(self.game,self.SCALE,"sprite_sheet.png")

        self.x = x
        self.y = y

        self.total_shots = 0
        self.lives = 5
        self.invincibility = False
        self.BulletTime = False

        for i in range(self.lives):
            Heart(self.game, 15 + (i * TILESIZE), 15)

        # cooldowns:
        self.countdown = Cooldown(50)
        self.invincibility_cooldown = Cooldown(1000)
        self.last_shot = 0

        # Define movement parameters.
        self.vel = vec(0,0)
        self.acc = vec(0,0)
        self.pos = vec(x,y)
        self.cofric = - 0.1
        self.current_tile = None

        # Hitbox code 
        self.hit_rect = PLAYER_HIT_RECT.copy()
        self.hit_rect.width = max(1, round(self.hit_rect.width * self.scale))
        self.hit_rect.height = max(1, round(self.hit_rect.height * self.scale))
        self.hit_rect.center = self.pos
        self.rect.center = self.pos

        # initialize animation related variables
        # init frame at 0
        self.current_frame = 0
        self.last_update = 0
        self.last_pause = False

        self.load_images()

    # Fire projectiles
    def shoot(self):
        self.total_shots += 1
        if self.total_shots % 2 == 0:
            x_offset = - 5
        else:
            x_offset = 5
        self.game.shoot_snd.play()
        PlayerProjectile(self.game,self.pos.x + x_offset,self.pos.y - 25,-90,800)

    # get player input
    def get_keys(self):

        self.acc = vec(0,0)

        keys = pg.key.get_pressed()

        # Custom Keybinds 
        if keys[KEYBINDS["MoveLeft"]]:
            self.acc.x = -PLAYER_ACC
        if keys[KEYBINDS["MoveRight"]]:
            self.acc.x = PLAYER_ACC

        if keys[KEYBINDS["MoveUp"]]:
            self.acc.y = -PLAYER_ACC
        if keys[KEYBINDS["MoveDown"]]:
            self.acc.y = PLAYER_ACC
        self.BulletTime = keys[KEYBINDS["BulletTime"]]

        if keys[KEYBINDS["Shoot"]]:
            delta = self.countdown.current_time - self.last_shot
            if delta > 1:
                self.shoot()
                self.last_shot = self.countdown.current_time

    def load_images(self):
        self.idle_frames = [
            scale_sprite_image(self.spritesheet.get_image(0, 0, TILESIZE, TILESIZE), self.scale),
            scale_sprite_image(self.spritesheet.get_image(32, 0, TILESIZE, TILESIZE), self.scale),
        ]

    def damage(self):
        if self.invincibility: # Slightly useless
            return

        self.lives -= 1

        if len(self.game.all_ui.sprites()) > 1:
            self.game.blank()
            params = PARTICLE_DEFS["Expand"].copy()
            params["Size"] = 2.6
            params["Image"] = "broken_heart.png"
            Particle(self.game,self.rect.centerx,self.rect.centery,params)
            self.game.hit_snd.play()
            self.game.all_ui.sprites()[-1].kill()
            self.invincibility = True
            self.last_pause = self.invincibility_cooldown.current_time
        else:
            self.game.quit()
            
    # Bloated update def.
    def update(self):
        self.get_keys()
        self.countdown.ticking()
        self.invincibility_cooldown.ticking()

        self.acc.x += self.vel.x * self.cofric
        self.acc.y += self.vel.y * self.cofric
        if self.BulletTime:
            self.vel += self.acc / 4
        else:
            self.vel += self.acc

        # Check walls on each axis.
        self.pos.x += (self.vel.x + 0.5 * self.acc.x) * self.game.dt
        self.hit_rect.centerx = self.pos.x
        collide_with_walls(self, self.game.all_walls, 'x')

        self.pos.y += (self.vel.y + 0.5 * self.acc.y) * self.game.dt
        self.hit_rect.centery = self.pos.y
        collide_with_walls(self, self.game.all_walls, 'y')

        screen_rect = self.game.screen.get_rect()
        before = self.hit_rect.center

        # Clamp the player position to prevent them from leaving the screen
        self.hit_rect.clamp_ip(screen_rect)

        # Recent the player. 
        if self.hit_rect.centerx != before[0]:
            self.pos.x = self.hit_rect.centerx
            self.vel.x = 0
        if self.hit_rect.centery != before[1]:
            self.pos.y = self.hit_rect.centery
            self.vel.y = 0

        self.rect.center = self.hit_rect.center

        hits = pg.sprite.spritecollide(self,self.game.all_coins,False, pg.sprite.collide_rect)

        delta = self.invincibility_cooldown.current_time - self.last_pause
        if delta > 1:
            self.invincibility = False
            self.last_pause = self.invincibility_cooldown.current_time

        # check hits.
        if hits:
            Particle(self.game,hits[0].rect.centerx,hits[0].rect.centery,PARTICLE_DEFS["Coin"])
            hits[0].kill()
            self.game.coins += 1
            self.game.pickup_snd.play()

## Reusable boss glass
class Boss(Sprite):
    SCALE = 3.0

    def __init__ (self, game, x,y,boss_type):

        self.center = vec(x, y)
        self.game = game
        self.x,self.y = x,y
        self.t = 0
        self.health = 1000
        self.phase = 1

        self.scale = get_sprite_scale(self)
        self.boss_type = boss_type

        self.groups = game.all_sprites
        Sprite.__init__(self, self.groups)

        # Define boss sprites.
        self.spritesheet, self.original_image, self.image, self.rect = create_sprite(self.game,self.SCALE,boss_type["Sprite"])

        self.pos = vec(x, y)
        self.vel = vec(0, 0)
        self.rect.center = self.pos
        self.hit_rect = self.rect.copy()

        self.pattern = PATTERNS[boss_type["Pattern"]]
        self.pattern_args = boss_type.get("PatternArgs", {})
        self.pattern_speed = boss_type.get("PatternSpeed", 1)

        self.shot_name = boss_type["Phases"][self.phase]["ShotPattern"]
        self.shot_pattern = SHOT_PATTERNS[self.shot_name]
        self.volley = 0
        self.shot_queue = []
        self.shot_args = boss_type["Phases"][self.phase].get("ShotArgs", {})
        self.shot_interval = boss_type["Phases"][self.phase]["ShotInterval"]

        self.shoot_cooldown = Cooldown(1)
        self.last_shot = pg.time.get_ticks()
        self.rain_cooldown = Cooldown(200)
        self.phase_cooldown = Cooldown(5000)
        self.phase_cooldown.ticking()
        self.phase_cooldown.event_time = self.phase_cooldown.current_time



    def shoot(self):
        self.shoot_cooldown.ticking()
        if self.shoot_cooldown.current_time - self.last_shot >= self.shot_interval:
            args = self.shot_args.copy()

            if self.shot_name in ("AimedFan", "AimedVolley"):
                to_player = self.game.player.pos - self.pos
                args["aim"] = math.degrees(math.atan2(to_player.y, to_player.x))
            if self.shot_name in ("Spiral", "AlternatingFan"):
                args["volley"] = self.volley

            for angle, speed, *delay in self.shot_pattern(**args):
                wait = delay[0] if delay else 0
                self.shot_queue.append((self.shoot_cooldown.current_time + wait, angle, speed))
            self.volley += 1
            self.last_shot = self.shoot_cooldown.current_time

        for shot in self.shot_queue.copy():
            fire_time, angle, speed = shot
            if self.shoot_cooldown.current_time >= fire_time:
                EnemyProjectile(self.game, self.pos.x, self.pos.y, angle, speed,self.boss_type["BulletSprite"],.8)
                self.shot_queue.remove(shot)


        if self.rain_cooldown.delta >= 1:
            EnemyProjectile(self.game, randint(0,WIDTH), 0, -90, -100,"raindrop.png",.8,accel=1.5)
            self.rain_cooldown.event_time = self.rain_cooldown.current_time

    def update(self):
        self.rain_cooldown.ticking()
        self.phase_cooldown.ticking()
        if self.phase_cooldown.delta >= 1:
            self.phase += 1
            params = PARTICLE_DEFS["Expand"].copy()
            params["Size"] = 2.6
            params["Image"] = "SpellCircle.png"
            params["Lifetime"] = 2
            Particle(self.game,self.rect.x,self.rect.y,params)
            if self.phase > len(self.boss_type["Phases"]):
                self.phase = 1
            print("pattern change",self.phase)

            self.shot_name = self.boss_type["Phases"][self.phase]["ShotPattern"]
            self.shot_pattern = SHOT_PATTERNS[self.shot_name]
            self.volley = 0
            self.shot_queue = []
            self.shot_args = self.boss_type["Phases"][self.phase].get("ShotArgs", {})
            self.shot_interval = self.boss_type["Phases"][self.phase]["ShotInterval"]
            self.phase_cooldown.event_time = self.phase_cooldown.current_time

        self.t += self.game.dt * self.pattern_speed
        self.pos = self.center - vec(0,self.center.y/2) + self.pattern(self.t, **self.pattern_args)
        self.rect.center = self.pos
        self.hit_rect.center = self.rect.center
        self.shoot()

        if self.health <= 0:
            self.game.enemies_left -= 1
            self.kill()

    def damage(self):
        self.health -= 10

## Not Friend
class Enemy(Sprite):
    SCALE = 1.0

    def __init__ (self, game,x,y,enemy_def):
        self.game = game
        self.center = vec(x, y)
        self.t = 0
        #provides us with raster images for use in animation

        self.groups = game.all_sprites
        Sprite.__init__(self, self.groups)

        self.scale = get_sprite_scale(self)
        # Sprite and size defs

        # Create the sprite.
        self.SCALE = enemy_def["DrawSize"]
        self.spritesheet, self.original_image, self.image, self.rect = create_sprite(self.game,self.SCALE,enemy_def["Sprite"])

        self.x = x
        self.y = y

        self.age = 0
        self.fade_age = 0
        self.fade_duration = 0.5
        self.image.set_alpha(0)
        self.current_frame = 0
        self.pattern = PATTERNS[enemy_def["Pattern"]]
        self.pattern_args = enemy_def.get("PatternArgs", {})
        self.pattern_speed = enemy_def.get("PatternSpeed", 1)

        self.shot_name = enemy_def["ShotPattern"]
        self.shot_pattern = SHOT_PATTERNS[self.shot_name]
        self.volley = 0
        self.shot_queue = []
        self.shot_args = enemy_def.get("ShotArgs", {})
        self.shot_interval = enemy_def["ShotInterval"]

        self.shoot_cooldown = Cooldown(1)
        self.last_shot = pg.time.get_ticks()

        self.health = enemy_def["Health"]
        self.hit_effect = False

        self.vel = vec(0,0)
        self.pos = vec(x,y)
        self.did_effect = False

        self.hit_rect = ENEMY_HIT_RECT.copy()
        # self.hit_rect.width = max(1, round(self.hit_rect.width * self.scale))
        # self.hit_rect.height = max(1, round(self.hit_rect.height * self.scale))

        self.last_update = 0

    def die(self):
        Particle(self.game,self.rect.centerx,self.rect.centery,PARTICLE_DEFS["Expand"])
        self.game.death_snd.play()
        for i in range(5):
            Coin(self.game, self.rect.x + randint(-35, 35), self.rect.y + randint(-35, 35), 0.5, 0.5)
        self.game.enemies_left -= 1
        self.kill()

    def damage(self):
        self.health -= 10

        self.hit_effect = True
        self.hit_time = self.current_frame

        self.image = self.original_image.copy()
        self.image.fill((255, 255, 255), special_flags=pg.BLEND_RGB_MAX) # Turns the sprite white when hit.

        if self.health <= 0:
            self.die()

    ## Prompted AI to migrate existing boss attack patterns to enemy
    def shoot(self):
        self.shoot_cooldown.ticking()
        if self.shoot_cooldown.current_time - self.last_shot >= self.shot_interval:
            args = self.shot_args.copy()

            if self.shot_name in ("AimedFan", "AimedVolley"):
                to_player = self.game.player.pos - self.pos
                args["aim"] = math.degrees(math.atan2(to_player.y, to_player.x))
            if self.shot_name in ("Spiral", "AlternatingFan"):
                args["volley"] = self.volley

            for angle, speed, *delay in self.shot_pattern(**args):
                wait = delay[0] if delay else 0
                self.shot_queue.append((self.shoot_cooldown.current_time + wait, angle, speed))
            self.volley += 1
            self.last_shot = self.shoot_cooldown.current_time

        for shot in self.shot_queue.copy():
            fire_time, angle, speed = shot
            if self.shoot_cooldown.current_time >= fire_time:
                EnemyProjectile(self.game, self.pos.x, self.pos.y, angle, speed)
                self.shot_queue.remove(shot)

    def update(self):
        self.t += self.game.dt * self.pattern_speed
        self.pos = self.center - vec(0, self.center.y / 2) + self.pattern(self.t, **self.pattern_args)
        self.rect.center = self.pos
        self.hit_rect.center = self.rect.center
        self.age += 1
        self.shoot()

        if self.hit_effect:
            if pg.time.get_ticks() - self.hit_time >= 150:
                self.image = self.original_image.copy()
                self.hit_effect = False
                self.image.set_colorkey(BLACK)

        self.fade_age = min(self.fade_age + self.game.dt, self.fade_duration)
        self.image.set_alpha(Particle.tween(0, 255, self.fade_age, self.fade_duration))

        self.hit_rect.centerx = self.pos.x
        collide_with_walls(self, self.game.all_walls, 'x')


        self.hit_rect.centery = self.pos.y
        collide_with_walls(self, self.game.all_walls, 'y')

        self.rect.center = self.hit_rect.center

        if not self.did_effect:
            params = PARTICLE_DEFS["Expand"].copy()
            params["Size"] = 2.6
            params["Image"] = "SpellCircle.png"
            params["Lifetime"] = 2
            Particle(self.game,self.rect.x,self.rect.y,params)
            self.did_effect = True

# Basic Player Projectile code
class PlayerProjectile(Sprite):
    SCALE = 0.8

    def __init__(self,game,x,y ,angle,speed):

        self.game = game
        self.groups = game.all_sprites, game.projectiles
        Sprite.__init__(self, self.groups)

        self.scale = get_sprite_scale(self)
        self.vel = vec(0,0)
        self.pos = vec(x,y)


        self.angle = math.radians(angle)
        self.speed = speed

        self.spritesheet = Spritesheet(path.join(self.game.img_dir,"PlayerBullet.png"))
        self.image = self.spritesheet.get_image(0,0,TILESIZE,TILESIZE)
        self.image = scale_sprite_image(self.image, self.scale)
        self.image.set_colorkey((0,0,0))
        self.rect = self.image.get_rect()
        self.hit_rect = self.rect

        self.rect.x,self.rect.y = self.pos.x,self.pos.y

    def update(self):
        self.pos.x += math.cos(self.angle) * self.speed * self.game.dt
        self.pos.y += math.sin(self.angle) * self.speed * self.game.dt

        self.rect.centerx = self.pos.x
        self.rect.centery = self.pos.y

        hits = pg.sprite.spritecollide(self,self.game.all_sprites,False,collide_hit_rect)

        if hits and hits[0]:
            hit_name = type(hits[0]).__name__
            if hit_name == "Enemy" or hit_name == "Boss":
                hits[0].damage()
                self.kill()

        if not self.rect.colliderect(self.game.screen.get_rect()):
            self.kill()

class Heart(Sprite):
    SCALE = 1

    def __init__ (self, game, x,y):

        self.game = game
        self.groups = game.all_sprites, game.all_ui
        Sprite.__init__(self, self.groups)

        self.scale = get_sprite_scale(self)

        # Draw the image

        self.image = pg.image.load(path.join(self.game.img_dir, "Heart.png"))
        self.image = pg.transform.scale(
            self.image,
            (max(1, round(TILESIZE * self.scale)),
             max(1, round(TILESIZE * self.scale))),
        )
        self.rect = self.image.get_rect()
        self.image.set_colorkey((0,0,0))


        self.x, self.y = x,y
        self.rect.x = self.x
        self.rect.y = self.y


    def update (self):
        pass


# Prolly change later, basic code for enemy projects.
class EnemyProjectile(Sprite):
    SCALE = 0.5

    def __init__(self,game,x,y,angle,speed,spriteN="Projectile1.png",spritescale=SCALE,accel=1):
        self.SCALE = spritescale

        self.game = game
        self.groups = game.all_sprites, game.projectiles
        Sprite.__init__(self, self.groups)

        self.scale = get_sprite_scale(self)
        self.vel = vec(0,0)
        self.pos = vec(x,y) * TILESIZE

        self.x = x
        self.y = y

        self.angle = math.radians(angle)
        self.speed = speed
        self.accel = accel

        size = max(1, round(TILESIZE * self.scale))
        self.spritesheet = Spritesheet(path.join(self.game.img_dir,spriteN))
        self.image = self.spritesheet.get_image(0,0,TILESIZE,TILESIZE)
        self.image = scale_sprite_image(self.image, self.scale)
        self.image.set_colorkey((0,0,0))
        self.rect = self.image.get_rect()
        self.rect.center = (self.x, self.y)

        self.hit_rect = self.rect

    def update(self):
        self.speed *= self.accel ** self.game.dt
        self.x += math.cos(self.angle) * self.speed * self.game.dt
        self.y += math.sin(self.angle) * self.speed * self.game.dt

        self.rect.center = (self.x, self.y)

        if self.rect.colliderect(self.game.player.hit_rect):
            self.hit()
        if not self.rect.colliderect(self.game.screen.get_rect()):
            self.kill()

    def hit(self):
        self.game.player.damage()
        self.kill()
