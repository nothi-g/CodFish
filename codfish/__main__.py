import sys

from .errors import CodfishError
from .lexer import tokenize

def main():
    if len(sys.argv) >= 2 and sys.argv[1] == "tank":
        from .tui.app import main as tank_main
        tank_main()
        return
    if len(sys.argv) < 3:
        print("usage: codfish <tokens|run> <file.cod>")
        return
    command, path = sys.argv[1], sys.argv[2]
    with open(path, encoding="utf-8") as f:
        source = f.read()
    try:
        if command == "tokens":
            for tok in tokenize(source):
                print(tok)
                
        elif command == "parse":
            from .ast_nodes import dump
            from .parser import parse
            print(dump(parse(source)))

        elif command == "run":
            from .interpreter import run_source
            run_source(source)
            
        else:
            print("codfish is alive:", sys.argv[1:])
    except CodfishError as e:
        print(e)
        sys.exit(1)


if __name__ == "__main__":
    main()