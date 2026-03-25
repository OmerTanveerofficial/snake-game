"""Obstacle and level system for Snake game."""
import random


LEVELS = {
    1: {
        "name": "Open Field",
        "obstacles": [],
    },
    2: {
        "name": "The Corridor",
        "obstacles": [(r, 10) for r in range(3, 12)] + [(r, 20) for r in range(3, 12)],
    },
    3: {
        "name": "The Box",
        "obstacles": (
            [(5, c) for c in range(8, 23)] +
            [(10, c) for c in range(8, 23)] +
            [(r, 8) for r in range(5, 11)] +
            [(r, 22) for r in range(5, 11)]
        ),
    },
    4: {
        "name": "Zigzag",
        "obstacles": (
            [(4, c) for c in range(0, 20)] +
            [(8, c) for c in range(10, 30)] +
            [(12, c) for c in range(0, 20)]
        ),
    },
    5: {
        "name": "Random Maze",
        "obstacles": None,  # generated dynamically
    },
}


def get_level_obstacles(level, width, height):
    level_data = LEVELS.get(level, LEVELS[1])
    if level_data["obstacles"] is None:
        # Generate random obstacles
        obstacles = set()
        num = random.randint(15, 30)
        for _ in range(num):
            r = random.randint(1, height - 2)
            c = random.randint(1, width - 2)
            # Add small clusters
            obstacles.add((r, c))
            if random.random() > 0.5:
                obstacles.add((r + 1, c))
            if random.random() > 0.5:
                obstacles.add((r, c + 1))
        return list(obstacles)

    # Filter obstacles that fit within bounds
    return [(r, c) for r, c in level_data["obstacles"] if 0 <= r < height and 0 <= c < width]


def get_level_name(level):
    return LEVELS.get(level, LEVELS[1])["name"]
