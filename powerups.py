"""Power-up system for Snake game."""
import random
import time


class PowerUp:
    def __init__(self, name, symbol, color, duration, effect):
        self.name = name
        self.symbol = symbol
        self.color = color
        self.duration = duration
        self.effect = effect
        self.position = None
        self.spawn_time = 0

    def spawn(self, r, c):
        self.position = (r, c)
        self.spawn_time = time.time()

    def is_expired(self):
        return time.time() - self.spawn_time > 8  # disappears after 8 seconds


POWERUP_DEFS = [
    {"name": "Speed Boost",  "symbol": "⚡", "color": "\033[93m", "duration": 5,  "effect": "speed_up"},
    {"name": "Slow Motion",  "symbol": "🐌", "color": "\033[96m", "duration": 5,  "effect": "slow_down"},
    {"name": "Shield",       "symbol": "🛡", "color": "\033[94m",  "duration": 7,  "effect": "invincible"},
    {"name": "Double Points", "symbol": "×2", "color": "\033[95m", "duration": 8,  "effect": "double_points"},
    {"name": "Shrink",       "symbol": "📏", "color": "\033[92m", "duration": 0,  "effect": "shrink"},
]


def create_random_powerup():
    defn = random.choice(POWERUP_DEFS)
    return PowerUp(**defn)


class ActiveEffect:
    def __init__(self, effect_name, duration):
        self.effect_name = effect_name
        self.end_time = time.time() + duration

    def is_active(self):
        return time.time() < self.end_time

    def remaining(self):
        return max(0, self.end_time - time.time())
