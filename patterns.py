import math
from random import uniform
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

def double_ring(count=20, speed=150, offset=0, separation=None):
    if count <= 0:
        return []
    if separation is None:
        separation = 180 / count # Half a gap, so the rings don't overlap
    first = ring(count, speed, offset)
    second = ring(count, speed, offset + separation)
    return first + second

def cross(count=4, speed=150, offset=0):
    if count <= 0:
        return []
    angles = []
    step = 360 / count
    for i in range(count):
        angles.append((offset + step * i, speed))
    return angles

# Turns a bit further each volley.
def spiral(count=12, speed=150, offset=0, spacing=15, speed_step=0, volley=0, turn=10):
    if count <= 0:
        return []
    offset += turn * volley
    return [
        (offset + spacing * i, speed + speed_step * i)
        for i in range(count)
    ]

def aimed_fan(count=5, speed=200, spread=60, aim=90):
    return fan(count, speed, spread, aim)


def aimed_volley(count=5, speed=200, spread=20, delay=100, aim=90):
    return [
        (aim + uniform(-spread / 2, spread / 2), speed, delay * i)
        for i in range(count)
    ]

def alternating_fan(count=5, speed=200, spread=60, aim=90, volley=0):
    if count <= 0:
        return []
    if count > 1 and volley % 2 == 1:
        aim += spread / (count - 1) / 2
    return fan(count, speed, spread, aim)

def burst(count=16, speed=150, offset=0, inner_ratio=0.5):
    if count <= 0:
        return []
    shots = []
    for i in range(count):
        angle = offset + 360 / count * i
        shots.append((angle, speed))
        shots.append((angle, speed * inner_ratio))
    return shots

SHOT_PATTERNS = {
    "Ring": ring,
    "Fan": fan,
    "DoubleRing": double_ring,
    "Cross": cross,
    "Spiral": spiral,
    "AimedFan": aimed_fan,
    "AimedVolley": aimed_volley,
    "AlternatingFan": alternating_fan,
    "Burst": burst,
}