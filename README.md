# Snake Game 🐍

A feature-rich, terminal-based Snake game built with Python.

## Features

- **Colorized Terminal UI** — ANSI-colored board with Unicode graphics
- **4 Difficulty Levels** — Easy, Medium, Hard, and Insane
- **Multiple Food Types** — Regular, bonus, rare, and extra life pickups
- **Power-Up System** — Speed boost, slow motion, shield, double points, shrink
- **Level System** — 5 unique maps with obstacles (Open Field, Corridor, Box, Zigzag, Random Maze)
- **High Score Tracking** — Persistent high scores per difficulty
- **Pause/Resume** — Press P to pause mid-game
- **Game Stats** — Score, lives, time played, snake length
- **Smooth Controls** — Arrow keys and WASD support
- **Progressive Speed** — Game speeds up as you eat more

## How to Play

```bash
python snake.py
```

### Controls

| Key | Action |
|-----|--------|
| ↑ / W | Move Up |
| ↓ / S | Move Down |
| ← / A | Move Left |
| → / D | Move Right |
| P | Pause/Resume |
| Q | Quit |

### Food Types

| Symbol | Points | Rarity |
|--------|--------|--------|
| ● | 10 pts | Common |
| ★ | 25 pts | Uncommon |
| ◆ | 50 pts | Rare |
| ♥ | Extra Life | Very Rare |

## Requirements

- Python 3.6+
- Unix/macOS terminal (uses `termios` for raw input)
- Terminal with ANSI color and Unicode support

