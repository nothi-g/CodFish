"""CodFish terminal editor:  python -m codfish.tui.app [file.cod]"""
import random
import sys
from pathlib import Path

from rich.text import Text
from textual.app import App, ComposeResult
from textual.containers import Horizontal
from textual.widgets import Footer, Input, RichLog, Static, TextArea

from codfish.ui import run

# two tail frames, facing right
FRAMES = [
    [r"`.   __", r" \`./  `-._", r"  )  )  ( o>", r" / .'\__.-'", r"/.'   \\\ "],
    [r" .   __", r" (`../ `-._", r"  )  )  ( o>", r" (_.'\__.-'", r"      /// "],
]
SWAP = str.maketrans("()<>/\\`'", ")(><\\/'`")
COLORS = ["#ff4d6d", "#4cc9f0", "#ffd166", "#80ffdb", "#c77dff", "#ff6b35"]
WIDE = 14  # width of one fish
MAX_FISH = 10
SAMPLE = '''~~ hatch some fish
fish salmon = 5
fish trout = 3
bubble "hello, sea!"
salmon eats trout
bubble "salmon is now", salmon
'''


def flip(rows):
    return [row.ljust(WIDE)[::-1].translate(SWAP) for row in rows]


class Fish:
    def __init__(self, color, name=""):
        self.color, self.name, self.label = color, name, name
        self.x, self.y = random.uniform(0, 60), random.randint(0, 4)
        self.speed = random.choice([-1, 1]) * random.uniform(0.4, 1.0)
        self.prey = None


class Tank(Static):
    def on_mount(self):
        self.fish, self.tick = [], 0
        self.reset([])
        self.set_interval(0.15, self.swim)

    def reset(self, names):
        names = names[:MAX_FISH] or ["", "", ""]
        self.fish = [Fish(COLORS[i % len(COLORS)], n) for i, n in enumerate(names)]

    def swim(self):
        self.tick += 1
        width, height = self.size.width, self.size.height
        if width <= WIDE or height < 6:
            return
        for f in list(self.fish):
            if f not in self.fish:
                continue
            if f.prey:  # chase, then eat
                dx, dy = f.prey.x - f.x, f.prey.y - f.y
                f.speed = 1 if dx >= 0 else -1
                f.x += max(-2, min(2, dx))
                f.y += (dy > 0) - (dy < 0)
                if abs(dx) < 3 and dy == 0:
                    self.fish.remove(f.prey)
                    f.prey = None
            else:
                f.x += f.speed
                if f.x <= 0:
                    f.speed = abs(f.speed)
                elif f.x >= width - WIDE:
                    f.speed = -abs(f.speed)
            f.x = max(0, min(width - WIDE, f.x))
            f.y = max(0, min(height - 6, f.y))
        self.draw(width, height)

    def draw(self, width, height):
        grid = [[(" ", "")] * width for _ in range(height)]

        def stamp(x, y, text, style):
            for i, ch in enumerate(text):
                if ch != " " and 0 <= y < height and 0 <= x + i < width:
                    grid[y][x + i] = (ch, style)

        for f in self.fish:
            art = FRAMES[(self.tick // 3) % 2]
            if f.speed < 0:
                art = flip(art)
            for row, line in enumerate(art):
                stamp(int(f.x), f.y + row, line, f"bold {f.color}")
            stamp(int(f.x), f.y + 5, f.label[:30], f.color)
        out = Text(no_wrap=True)
        for i, row in enumerate(grid):
            for ch, style in row:
                out.append(ch, style)
            if i < height - 1:
                out.append("\n")
        self.update(out)


class CodFishApp(App):
    TITLE = "CodFish"
    CSS = """
    Screen { background: #06263a; }
    #top { height: 1fr; }
    #code { width: 3fr; border: round #7fd6a8; }
    #out { width: 2fr; border: round #4cc9f0; }
    #sonar { border: round #2b7a8c; }
    #tank { height: 12; background: #0b4560; }
    """
    BINDINGS = [
        ("f5", "run", "Run"),
        ("ctrl+s", "save", "Save"),
        ("ctrl+q", "quit", "Quit"),
    ]

    def __init__(self, path="main.cod"):
        super().__init__()
        self.path = Path(path)

    def compose(self) -> ComposeResult:
        text = self.path.read_text(encoding="utf-8") if self.path.exists() else SAMPLE
        with Horizontal(id="top"):
            yield TextArea(text, id="code", show_line_numbers=True, tab_behavior="indent")
            yield RichLog(id="out", wrap=True, markup=False)
        yield Input(placeholder="sonar() answers, separated by commas", id="sonar")
        yield Tank(id="tank")
        yield Footer()

    def on_mount(self):
        code = self.query_one("#code", TextArea)
        code.border_title = str(self.path)
        code.focus()
        self.query_one("#out").border_title = "output"

    def action_run(self):
        code = self.query_one("#code", TextArea).text
        answers = self.query_one("#sonar", Input).value.replace(",", "\n")
        result = run(code, answers)
        log = self.query_one("#out", RichLog)
        log.clear()
        meals = []
        for kind, a, b in result["events"]:
            if kind == "print":
                log.write(a)
            elif kind == "eat":
                meals.append((a, b))
            elif kind == "release":
                log.write(f"{a} was released into the {b}")
        if result["error"]:
            log.write(Text(result["error"], style="bold #ff7a6b"))

        values = result["tank"]
        eaten = [prey for _, prey in meals if prey not in values]
        tank = self.query_one(Tank)
        tank.reset(list(dict.fromkeys([*values, *eaten])))
        by_name = {f.name: f for f in tank.fish}
        for f in tank.fish:
            f.label = f"{f.name} = {values[f.name]}" if f.name in values else f"{f.name} (eaten)"
        for hunter, prey in meals:
            if hunter in by_name and prey in by_name and prey not in values:
                by_name[hunter].prey = by_name[prey]

    def action_save(self):
        try:
            self.path.write_text(self.query_one("#code", TextArea).text, encoding="utf-8")
            self.notify(f"Saved {self.path}")
        except OSError as e:
            self.notify(f"Couldn't save: {e}", severity="error")


def main():
    CodFishApp(*sys.argv[1:2]).run()


if __name__ == "__main__":
    main()