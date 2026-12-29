"""CodFish Aquarium: a local web app around the real interpreter.  python -m codfish.ui"""
import json
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from .errors import CodfishError, CodfishRuntimeError
from .interpreter import Builtin, Interpreter, Route, show
from .parser import parse

PAGE = Path(__file__).with_name("ui.html")
PORT = 8765
MAX_EVENTS = 2000
MAX_TEXT = 500


def run(code, stdin=""):
    events = []
    lines = iter(stdin.splitlines())

    def emit(kind, a="", b=""):
        if len(events) >= MAX_EVENTS:
            raise CodfishRuntimeError("too much splashing: output limit reached")
        events.append([kind, str(a)[:MAX_TEXT], str(b)[:MAX_TEXT]])

    fish = Interpreter(on_print=lambda text: emit("print", text))
    fish.on_assign = lambda name, value: emit("fish", name, show(value))
    fish.on_eat = lambda predator, prey: emit("eat", predator, prey)
    fish.on_release = lambda name, where: emit("release", name, where)

    def sonar(prompt=""):  # read from the input box, never from the server's terminal
        answer = next(lines, None)
        if answer is None:
            raise CodfishRuntimeError("sonar heard nothing: add a line to the input box")
        emit("print", f"{prompt}{answer}")
        return answer

    fish.ocean.fish["sonar"] = Builtin("sonar", sonar, None)

    error = None
    try:
        fish.run(parse(code))
    except CodfishError as e:
        error = str(e)
    except RecursionError:
        error = "Codfish got hooked: the routes dove too deep (too much recursion)"
    except Exception as e:  # includes surface/dart/spawn used out of place
        error = f"Codfish got hooked: interpreter crashed with {type(e).__name__}"

    # final values, so changes made through catch() or school[i] show up too
    tank = {}
    for name, value in fish.ocean.fish.items():
        if not isinstance(value, (Builtin, Route)):
            try:
                tank[name] = show(value)[:MAX_TEXT]
            except (RecursionError, ValueError):
                tank[name] = "(too big to show)"
    return {"events": events, "error": error, "tank": tank}


class Handler(BaseHTTPRequestHandler):
    def reply(self, status, body, kind="application/json"):
        self.send_response(status)
        self.send_header("Content-Type", f"{kind}; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def local(self):  # blocks other sites that point a hostname at 127.0.0.1
        return self.headers.get("Host") in (f"127.0.0.1:{PORT}", f"localhost:{PORT}")

    def do_GET(self):
        if self.path == "/" and self.local():
            self.reply(200, PAGE.read_bytes(), "text/html")
        else:
            self.reply(404, b"{}")

    def do_POST(self):
        # requiring JSON stops other websites from posting code here
        if not (self.path == "/run" and self.local()
                and self.headers.get("Content-Type") == "application/json"):
            return self.reply(403, b"{}")
        data = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        result = run(data.get("code", ""), data.get("stdin", ""))
        self.reply(200, json.dumps(result).encode())

    def log_message(self, *args):
        pass


def main():
    server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    url = f"http://127.0.0.1:{PORT}"
    print(f"CodFish Aquarium is at {url}  (Ctrl+C to stop)")
    webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
