from dataclasses import dataclass
from enum import Enum, auto

from .errors import CodfishSyntaxError


class TokenType(Enum):
    # literals
    NUMBER = auto()
    STRING = auto()
    IDENT = auto()

    # declarations
    FISH = auto()
    SCHOOL = auto()
    ROUTE = auto()

    # habitats
    POND = auto()
    RIVER = auto()
    OCEAN = auto()

    # control flow
    HUNGRY = auto()
    FULL = auto()
    TIDE = auto()
    TIMES = auto()
    CURRENT = auto()
    SWIM = auto()
    IN = auto()
    SURFACE = auto()
    DART = auto()

    # actions
    BUBBLE = auto()
    SPAWN = auto()
    EAT = auto()
    EATS = auto()
    RELEASE = auto()
    INTO = auto()
    GROW = auto()
    SHRINK = auto()
    BY = auto()

    # literal words
    ALIVE = auto()
    DEAD = auto()
    PLANKTON = auto()

    # logic
    AND = auto()
    OR = auto()
    NOT = auto()

    # operators
    PLUS = auto()
    MINUS = auto()
    STAR = auto()
    SLASH = auto()
    PERCENT = auto()
    EQ = auto()          # =
    EQEQ = auto()        # ==
    NOTEQ = auto()       # !=
    LT = auto()
    GT = auto()
    LTE = auto()
    GTE = auto()

    # punctuation
    LPAREN = auto()
    RPAREN = auto()
    LBRACE = auto()
    RBRACE = auto()
    LBRACKET = auto()
    RBRACKET = auto()
    COMMA = auto()

    NEWLINE = auto()
    EOF = auto()


KEYWORDS = {
    "fish": TokenType.FISH,
    "school": TokenType.SCHOOL,
    "route": TokenType.ROUTE,
    "pond": TokenType.POND,
    "river": TokenType.RIVER,
    "ocean": TokenType.OCEAN,
    "hungry": TokenType.HUNGRY,
    "full": TokenType.FULL,
    "tide": TokenType.TIDE,
    "times": TokenType.TIMES,
    "current": TokenType.CURRENT,
    "swim": TokenType.SWIM,
    "in": TokenType.IN,
    "surface": TokenType.SURFACE,
    "dart": TokenType.DART,
    "bubble": TokenType.BUBBLE,
    "spawn": TokenType.SPAWN,
    "eat": TokenType.EAT,
    "eats": TokenType.EATS,
    "release": TokenType.RELEASE,
    "into": TokenType.INTO,
    "grow": TokenType.GROW,
    "shrink": TokenType.SHRINK,
    "by": TokenType.BY,
    "alive": TokenType.ALIVE,
    "dead": TokenType.DEAD,
    "plankton": TokenType.PLANKTON,
    "and": TokenType.AND,
    "or": TokenType.OR,
    "not": TokenType.NOT,
}

SINGLE_CHARS = {
    "+": TokenType.PLUS,
    "-": TokenType.MINUS,
    "*": TokenType.STAR,
    "/": TokenType.SLASH,
    "%": TokenType.PERCENT,
    "(": TokenType.LPAREN,
    ")": TokenType.RPAREN,
    "{": TokenType.LBRACE,
    "}": TokenType.RBRACE,
    "[": TokenType.LBRACKET,
    "]": TokenType.RBRACKET,
    ",": TokenType.COMMA,
}

ESCAPES = {"n": "\n", "t": "\t", '"': '"', "\\": "\\"}


@dataclass
class Token:
    type: TokenType
    value: object
    line: int
    col: int

    def __repr__(self):
        return f"Token({self.type.name}, {self.value!r}, {self.line}:{self.col})"


class Lexer:
    def __init__(self, source: str):
        self.src = source
        self.pos = 0
        self.line = 1
        self.col = 1
        self.tokens: list[Token] = []
        self.depth = 0  # nesting of ( and [, newlines are ignored inside

    # ---- helpers ----
    def peek(self, offset=0):
        i = self.pos + offset
        return self.src[i] if i < len(self.src) else ""

    def advance(self):
        ch = self.src[self.pos]
        self.pos += 1
        if ch == "\n":
            self.line += 1
            self.col = 1
        else:
            self.col += 1
        return ch

    def add(self, type_, value, line, col):
        self.tokens.append(Token(type_, value, line, col))

    # ---- main loop ----
    def tokenize(self) -> list[Token]:
        while self.pos < len(self.src):
            ch = self.peek()
            line, col = self.line, self.col

            if ch in " \t\r":
                self.advance()
            elif ch == "\n":
                self.advance()
                if self.depth == 0 and self.tokens and self.tokens[-1].type != TokenType.NEWLINE:
                    self.add(TokenType.NEWLINE, "\\n", line, col)
            elif ch == "~" and self.peek(1) == "~":
                self.comment(line, col)
            elif ch.isdigit():
                self.number(line, col)
            elif ch == '"':
                self.string(line, col)
            elif ch.isalpha() or ch == "_":
                self.word(line, col)
            else:
                self.operator(ch, line, col)

        if self.tokens and self.tokens[-1].type != TokenType.NEWLINE:
            self.add(TokenType.NEWLINE, "\\n", self.line, self.col)
        self.add(TokenType.EOF, None, self.line, self.col)
        return self.tokens

    # ---- pieces ----
    def comment(self, line, col):
        if self.peek(2) == "~":  # ~~~ block comment (kelp forest)
            for _ in range(3):
                self.advance()
            while self.pos < len(self.src):
                if self.peek() == "~" and self.peek(1) == "~" and self.peek(2) == "~":
                    for _ in range(3):
                        self.advance()
                    return
                self.advance()
            raise CodfishSyntaxError("the kelp forest never ends (unclosed ~~~ comment)", line, col)
        while self.pos < len(self.src) and self.peek() != "\n":
            self.advance()

    def number(self, line, col):
        start = self.pos
        while self.peek().isdigit():
            self.advance()
        if self.peek() == "." and self.peek(1).isdigit():
            self.advance()
            while self.peek().isdigit():
                self.advance()
        text = self.src[start:self.pos]
        value = float(text) if "." in text else int(text)
        self.add(TokenType.NUMBER, value, line, col)

    def string(self, line, col):
        self.advance()  # opening quote
        chars = []
        while True:
            if self.pos >= len(self.src) or self.peek() == "\n":
                raise CodfishSyntaxError("this string drifted away (unterminated string)", line, col)
            ch = self.advance()
            if ch == '"':
                break
            if ch == "\\":
                esc = self.peek()
                if esc not in ESCAPES:
                    raise CodfishSyntaxError(f"unknown escape \\{esc}", self.line, self.col)
                self.advance()
                chars.append(ESCAPES[esc])
            else:
                chars.append(ch)
        self.add(TokenType.STRING, "".join(chars), line, col)

    def word(self, line, col):
        start = self.pos
        while self.peek().isalnum() or self.peek() == "_":
            self.advance()
        text = self.src[start:self.pos]
        type_ = KEYWORDS.get(text, TokenType.IDENT)
        self.add(type_, text, line, col)

    def operator(self, ch, line, col):
        two = ch + self.peek(1)
        pairs = {"==": TokenType.EQEQ, "!=": TokenType.NOTEQ,
                 "<=": TokenType.LTE, ">=": TokenType.GTE}
        if two in pairs:
            self.advance(); self.advance()
            self.add(pairs[two], two, line, col)
            return
        singles = {"=": TokenType.EQ, "<": TokenType.LT, ">": TokenType.GT}
        if ch in singles:
            self.advance()
            self.add(singles[ch], ch, line, col)
            return
        if ch in SINGLE_CHARS:
            self.advance()
            if ch in "([":
                self.depth += 1
            elif ch in ")]":
                self.depth = max(0, self.depth - 1)
            self.add(SINGLE_CHARS[ch], ch, line, col)
            return
        raise CodfishSyntaxError(f'something\'s fishy near "{ch}"', line, col)


def tokenize(source: str) -> list[Token]:
    return Lexer(source).tokenize()