import os
import sys
import time
import random
import select
import tty
import termios
import json
from collections import deque


# ─────────────────────── COLORS ───────────────────────

class Color:
    RESET    = "\033[0m"
    BOLD     = "\033[1m"
    DIM      = "\033[2m"
    RED      = "\033[91m"
    GREEN    = "\033[92m"
    YELLOW   = "\033[93m"
    BLUE     = "\033[94m"
    MAGENTA  = "\033[95m"
    CYAN     = "\033[96m"
    WHITE    = "\033[97m"
    BG_GREEN = "\033[42m"
    BG_RED   = "\033[41m"
    BG_BLUE  = "\033[44m"
    BG_YELLOW = "\033[43m"
    BG_MAGENTA = "\033[45m"


# ─────────────────────── SETTINGS ─────────────────────

BANNER = f"""
{Color.CYAN}{Color.BOLD}
   ╔═══════════════════════════════════════╗
   ║                                       ║
   ║     🐍  S N A K E   G A M E  🐍      ║
   ║                                       ║
   ╚═══════════════════════════════════════╝
{Color.RESET}"""

HIGH_SCORE_FILE = os.path.expanduser("~/.snake_highscores.json")

DIFFICULTIES = {
    1: {"name": "Easy",   "speed": 0.15, "color": Color.GREEN,  "walls_kill": False},
    2: {"name": "Medium", "speed": 0.10, "color": Color.YELLOW, "walls_kill": False},
    3: {"name": "Hard",   "speed": 0.07, "color": Color.RED,    "walls_kill": True},
    4: {"name": "Insane", "speed": 0.05, "color": Color.MAGENTA,"walls_kill": True},
}

FOOD_TYPES = [
    {"symbol": "●", "color": Color.RED,    "points": 10, "weight": 60},
    {"symbol": "★", "color": Color.YELLOW, "points": 25, "weight": 25},
    {"symbol": "◆", "color": Color.CYAN,   "points": 50, "weight": 10},
    {"symbol": "♥", "color": Color.MAGENTA,"points": -1, "weight": 5},   # extra life
]


# ─────────────────────── TERMINAL ─────────────────────

def clear_screen():
    sys.stdout.write("\033[2J\033[H")
    sys.stdout.flush()


def move_cursor(r, c):
    sys.stdout.write(f"\033[{r};{c}H")


def hide_cursor():
    sys.stdout.write("\033[?25l")


def show_cursor():
    sys.stdout.write("\033[?25h")


def get_key_nonblocking(timeout=0.05):
    """Non-blocking key read."""
    dr, _, _ = select.select([sys.stdin], [], [], timeout)
    if dr:
        ch = sys.stdin.read(1)
        if ch == "\033":
            ch2 = sys.stdin.read(1)
            if ch2 == "[":
                ch3 = sys.stdin.read(1)
                return {"A": "UP", "B": "DOWN", "C": "RIGHT", "D": "LEFT"}.get(ch3)
        elif ch in ("w", "W"):
            return "UP"
        elif ch in ("s", "S"):
            return "DOWN"
        elif ch in ("a", "A"):
            return "LEFT"
        elif ch in ("d", "D"):
            return "RIGHT"
        elif ch in ("q", "Q"):
            return "QUIT"
        elif ch in ("p", "P"):
            return "PAUSE"
    return None


# ─────────────────────── HIGH SCORES ─────────────────

def load_high_scores():
    try:
        with open(HIGH_SCORE_FILE) as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def save_high_score(difficulty, score):
    scores = load_high_scores()
    key = str(difficulty)
    if key not in scores or score > scores[key]["score"]:
        scores[key] = {"score": score, "date": time.strftime("%Y-%m-%d %H:%M")}
        with open(HIGH_SCORE_FILE, "w") as f:
            json.dump(scores, f, indent=2)
        return True
    return False


def get_high_score(difficulty):
    scores = load_high_scores()
    entry = scores.get(str(difficulty))
    return entry["score"] if entry else 0


# ─────────────────────── GAME ────────────────────────

class SnakeGame:
    def __init__(self, width=40, height=20, difficulty=2):
        self.width = width
        self.height = height
        self.difficulty = difficulty
        self.settings = DIFFICULTIES[difficulty]
        self.speed = self.settings["speed"]
        self.walls_kill = self.settings["walls_kill"]

        # Snake starts in the middle
        mid_r = height // 2
        mid_c = width // 2
        self.snake = deque([(mid_r, mid_c), (mid_r, mid_c + 1), (mid_r, mid_c + 2)])
        self.direction = "LEFT"
        self.next_direction = "LEFT"

        self.score = 0
        self.lives = 1
        self.food = None
        self.food_type = None
        self.special_food = None
        self.special_timer = 0
        self.game_over = False
        self.paused = False
        self.moves = 0
        self.start_time = time.time()

        self._place_food()

    def _random_empty(self):
        while True:
            r = random.randint(0, self.height - 1)
            c = random.randint(0, self.width - 1)
            if (r, c) not in self.snake:
                return (r, c)

    def _pick_food_type(self):
        total = sum(f["weight"] for f in FOOD_TYPES)
        roll = random.randint(1, total)
        cumulative = 0
        for ft in FOOD_TYPES:
            cumulative += ft["weight"]
            if roll <= cumulative:
                return ft
        return FOOD_TYPES[0]

    def _place_food(self):
        self.food = self._random_empty()
        self.food_type = self._pick_food_type()

    def update_direction(self, key):
        opposites = {"UP": "DOWN", "DOWN": "UP", "LEFT": "RIGHT", "RIGHT": "LEFT"}
        if key in opposites and key != opposites.get(self.direction):
            self.next_direction = key

    def tick(self):
        if self.game_over or self.paused:
            return

        self.direction = self.next_direction
        head_r, head_c = self.snake[0]

        dr = {"UP": -1, "DOWN": 1, "LEFT": 0, "RIGHT": 0}
        dc = {"UP": 0, "DOWN": 0, "LEFT": -1, "RIGHT": 1}

        new_r = head_r + dr[self.direction]
        new_c = head_c + dc[self.direction]

        # Wall handling
        if self.walls_kill:
            if new_r < 0 or new_r >= self.height or new_c < 0 or new_c >= self.width:
                self.lives -= 1
                if self.lives <= 0:
                    self.game_over = True
                return
        else:
            new_r %= self.height
            new_c %= self.width

        # Self collision
        if (new_r, new_c) in self.snake:
            self.lives -= 1
            if self.lives <= 0:
                self.game_over = True
            return

        self.snake.appendleft((new_r, new_c))
        self.moves += 1

        # Food check
        ate = False
        if (new_r, new_c) == self.food:
            if self.food_type["points"] == -1:
                self.lives += 1
            else:
                self.score += self.food_type["points"]
            self._place_food()
            ate = True

            # Speed up slightly
            self.speed = max(0.03, self.speed - 0.001)

        if not ate:
            self.snake.pop()

    def draw(self):
        clear_screen()
        diff = self.settings
        high = get_high_score(self.difficulty)
        elapsed = int(time.time() - self.start_time)
        mins, secs = elapsed // 60, elapsed % 60

        # Header
        print(f"  {Color.CYAN}{Color.BOLD}{'─' * (self.width + 2)}{Color.RESET}")
        print(f"  {Color.GREEN}Score: {self.score}{Color.RESET}  │  "
              f"{Color.YELLOW}High: {high}{Color.RESET}  │  "
              f"{Color.RED}Lives: {'♥ ' * self.lives}{Color.RESET}  │  "
              f"{Color.DIM}{mins:02d}:{secs:02d}{Color.RESET}  │  "
              f"{diff['color']}{diff['name']}{Color.RESET}")
        print(f"  {Color.CYAN}{Color.BOLD}{'─' * (self.width + 2)}{Color.RESET}")

        # Build board
        board = [["  "] * self.width for _ in range(self.height)]

        # Food
        if self.food:
            fr, fc = self.food
            ft = self.food_type
            board[fr][fc] = f"{ft['color']}{ft['symbol']} {Color.RESET}"

        # Snake
        for i, (sr, sc) in enumerate(self.snake):
            if i == 0:
                # Head
                heads = {"UP": "▲ ", "DOWN": "▼ ", "LEFT": "◄ ", "RIGHT": "► "}
                board[sr][sc] = f"{Color.GREEN}{Color.BOLD}{heads[self.direction]}{Color.RESET}"
            else:
                board[sr][sc] = f"{Color.GREEN}██{Color.RESET}"

        # Walls
        wall = f"{Color.CYAN}║{Color.RESET}"
        top_bottom = f"  {Color.CYAN}╔{'══' * self.width}╗{Color.RESET}"
        bottom = f"  {Color.CYAN}╚{'══' * self.width}╝{Color.RESET}"

        print(top_bottom)
        for row in board:
            print(f"  {wall}{''.join(row)}{wall}")
        print(bottom)

        # Controls
        print(f"\n  {Color.DIM}↑↓←→ / WASD: Move  │  P: Pause  │  Q: Quit{Color.RESET}")

        if self.paused:
            move_cursor(self.height // 2 + 5, self.width // 2 - 2)
            print(f"{Color.YELLOW}{Color.BOLD}  ⏸  PAUSED — Press P to resume  {Color.RESET}")

        sys.stdout.flush()

    def draw_game_over(self):
        clear_screen()
        elapsed = int(time.time() - self.start_time)
        mins, secs = elapsed // 60, elapsed % 60
        is_new_high = save_high_score(self.difficulty, self.score)

        print(BANNER)
        print(f"  {Color.RED}{Color.BOLD}{'═' * 38}{Color.RESET}")
        print(f"  {Color.RED}{Color.BOLD}        💀  G A M E   O V E R  💀{Color.RESET}")
        print(f"  {Color.RED}{Color.BOLD}{'═' * 38}{Color.RESET}")
        print()
        print(f"  {Color.WHITE}{Color.BOLD}Final Score:{Color.RESET}  {Color.GREEN}{self.score}{Color.RESET}")
        print(f"  {Color.WHITE}{Color.BOLD}Snake Length:{Color.RESET}  {Color.CYAN}{len(self.snake)}{Color.RESET}")
        print(f"  {Color.WHITE}{Color.BOLD}Total Moves:{Color.RESET}  {Color.YELLOW}{self.moves}{Color.RESET}")
        print(f"  {Color.WHITE}{Color.BOLD}Time Played:{Color.RESET}  {Color.DIM}{mins:02d}:{secs:02d}{Color.RESET}")
        print(f"  {Color.WHITE}{Color.BOLD}Difficulty:{Color.RESET}   {self.settings['color']}{self.settings['name']}{Color.RESET}")

        if is_new_high:
            print(f"\n  {Color.YELLOW}{Color.BOLD}🏆  NEW HIGH SCORE!  🏆{Color.RESET}")

        print(f"\n  {Color.BOLD}{'─' * 38}{Color.RESET}")


# ─────────────────────── MENUS ───────────────────────

def animated_text(text, delay=0.03):
    for char in text:
        print(char, end="", flush=True)
        time.sleep(delay)
    print()


def show_menu():
    clear_screen()
    print(BANNER)
    animated_text(f"  {Color.WHITE}{Color.BOLD}Welcome to Snake!{Color.RESET}", 0.03)

    print(f"\n  {Color.BOLD}{Color.WHITE}Select Difficulty:{Color.RESET}\n")
    for key, diff in DIFFICULTIES.items():
        high = get_high_score(key)
        walls = "Walls kill" if diff["walls_kill"] else "Wrap around"
        high_str = f"  {Color.DIM}(Best: {high}){Color.RESET}" if high > 0 else ""
        print(f"  {diff['color']}[{key}]{Color.RESET} {diff['name']:8s} {Color.DIM}— {walls}{Color.RESET}{high_str}")

    print()
    while True:
        try:
            choice = input(f"  {Color.CYAN}➤ {Color.WHITE}Choose (1-4): {Color.RESET}")
            if choice in ("1", "2", "3", "4"):
                return int(choice)
            print(f"  {Color.RED}✗ Enter 1, 2, 3, or 4.{Color.RESET}")
        except (EOFError, KeyboardInterrupt):
            return None


def show_high_scores():
    scores = load_high_scores()
    print(f"\n  {Color.YELLOW}{Color.BOLD}🏆 High Scores:{Color.RESET}")
    for key, diff in DIFFICULTIES.items():
        entry = scores.get(str(key))
        if entry:
            print(f"  {diff['color']}{diff['name']:8s}{Color.RESET} — {Color.WHITE}{entry['score']}{Color.RESET}  {Color.DIM}({entry['date']}){Color.RESET}")
        else:
            print(f"  {diff['color']}{diff['name']:8s}{Color.RESET} — {Color.DIM}No score yet{Color.RESET}")
    print()


# ─────────────────────── MAIN ────────────────────────

def main():
    while True:
        difficulty = show_menu()
        if difficulty is None:
            print(f"\n  {Color.CYAN}Thanks for playing! 🐍{Color.RESET}\n")
            return

        game = SnakeGame(width=30, height=15, difficulty=difficulty)

        # Set terminal to raw mode
        old_settings = termios.tcgetattr(sys.stdin)
        try:
            tty.setraw(sys.stdin.fileno())
            hide_cursor()

            while not game.game_over:
                key = get_key_nonblocking(game.speed)

                if key == "QUIT":
                    break
                elif key == "PAUSE":
                    game.paused = not game.paused
                elif key:
                    game.update_direction(key)

                if not game.paused:
                    game.tick()

                game.draw()

        finally:
            termios.tcsetattr(sys.stdin, termios.TCSADRAIN, old_settings)
            show_cursor()

        game.draw_game_over()
        show_high_scores()

        try:
            again = input(f"  {Color.CYAN}➤ {Color.WHITE}Play again? (y/n): {Color.RESET}").lower()
        except (EOFError, KeyboardInterrupt):
            again = "n"

        if again != "y":
            print(f"\n  {Color.CYAN}{Color.BOLD}Thanks for playing! See you next time! 🐍{Color.RESET}\n")
            break


if __name__ == "__main__":
    main()
