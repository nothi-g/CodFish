<p align="center">
  <img src="assets/banner.png" alt="CodFish logo" width="100%">
</p>

<h1 align="center">CodFish</h1>

<p align="center">
  A small fish-themed programming language written in Python, with a web editor where ASCII betta fish swim as your code runs.
</p>

## Setup

Nothing much required, Just the exe.

## Download (Windows)

Get `CodFish.exe` from the [releases page](https://github.com/nothi-g/CodFish/releases).
Double-click it to write and test CodFish code in your browser.
Keep the console window open while you use it.

## Run a program


you can just install the newest version which is just an exe that is made to connect to your browser and then you can try the code there. I compiled it into an exe that just opens the tesing page in your browser. (I dont mainly know how to make the app work on the device......)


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

## Contributing

Everyone is welcome to contribute into making this the best programming language on earth.
Trust we will make it the best together.

## Credits

The atworks you see int the banner and the icon of the exe where done by my frend "DuskyDust". All thanks to him I can successfuly have a good icon for it..

## License

MIT