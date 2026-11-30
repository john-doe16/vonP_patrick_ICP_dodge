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

def double_ring(count=20, speed=150, offset=0, separation=180):
    if count <= 0:
        return []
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

def spiral(count=12, speed=150, offset=0, spacing=15, speed_step=0):
    if count <= 0:
        return []
    return [
        (offset + spacing * i, speed + speed_step * i)
        for i in range(count)
    ]

def aimed_fan(count=5, speed=200, spread=60, aim=90):
    return fan(count, speed, spread, aim)

def alternating_fan(count=5, speed=200, spread=60, aim=90):
    if count <= 0:
        return []
    shots = []
    for i in range(count):
        side = 1 if i % 2 == 0 else -1
        if count == 1:
            distance = 0
        else:
            distance = spread / 2 * i / (count - 1)
        shots.append((aim + side * distance, speed))
    return shots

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
    "AlternatingFan": alternating_fan,
    "Burst": burst,
}