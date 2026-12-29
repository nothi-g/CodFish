# CodFish 🐟

A small fish-themed programming language written in Python, with a terminal editor where ASCII betta fish swim as your code runs.

## Setup

Nothing much required, Just the exe.

## Run a program

```
you can just install the newest version which is just an exe that is made to connect to your browser and then you can try the code there.
```


| Key    | Action |
| ------ | ------ |
| F5     | Run    |
| Ctrl+S | Save   |
| Ctrl+Q | Quit   |

For programs that use `sonar()`, type the answers into the box under the editor, separated by commas.

## The language

```
~~ a line comment
~~~ a block comment ~~~

fish count = 3                ~~ variable
school reef = [1, 2, 3]       ~~ list
grow count by 2
shrink count

route double(n) {             ~~ function
  spawn n * 2                 ~~ return
}

hungry count > 3 {
  bubble "big", double(count)
} full {
  bubble "small"
}

tide 2 times {
  bubble "splash"
}

current count > 0 {           ~~ while loop
  shrink count
}

swim f in reef {
  hungry f == 2 { dart }      ~~ continue
  hungry f == 3 { surface }   ~~ break
  bubble f
}
```

`full` has to be on the same line as the closing `}` before it. Chain conditions with `full hungry`.

### Values

Numbers, strings, `alive` (true), `dead` (false), `plankton` (nothing) and schools. Combine conditions with `and`, `or` and `not`.

### Fish habits

- `a eats b` adds `b` into `a`, and `b` is gone.
- `pond { ... }` opens a new scope.
- `release x into river` moves `x` out one scope; `into ocean` moves it to the global scope.

### Built-ins

| Name                | What it does                         |
| ------------------- | ------------------------------------ |
| `depth(x)`          | Length of a school or string         |
| `catch(school, x)`  | Add `x` to a school                  |
| `release_one(school)` | Remove and return the last item    |
| `sonar(prompt)`     | Read input                           |
| `roll(a, b)`        | Random whole number from `a` to `b`  |
| `size(x)`           | Convert to a number                  |
| `label(x)`          | Convert to a string                  |
| `ripple(n)`         | Round a number                       |

## Tests

```bash
pip install pytest
python -m pytest
```

## License

MIT