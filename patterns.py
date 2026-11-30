import math
from pygame.math import Vector2 as vec

def circle(t, r=100):
    return vec(r * math.cos(t), r * math.sin(t))

def figure8(t, ax=250, ay=120):
    return vec(ax * math.sin(t), ay * math.sin(2 * t))

PATTERNS = {
    "Circle": circle,
    "Figure8": figure8,
}

## Patterns for bullets.

def ring(count=20, speed=150, offset=0):
    return [(offset + 360 / count * i, speed) for i in range(count)]

def fan(count=5, speed=200, spread=60, aim=90):
    if count == 1:
        return [(aim, speed)]
    step = spread / (count - 1)
    return [(aim - spread / 2 + step * i, speed) for i in range(count)]

SHOT_PATTERNS = {
    "Ring": ring,
    "Fan": fan,
}