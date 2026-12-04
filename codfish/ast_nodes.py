from dataclasses import dataclass, fields, is_dataclass

@dataclass
class Node:
    line: int
    col: int

#expressions
@dataclass 
class Number(Node):
    value: float | int

@dataclass
class String(Node):
    value: str

@dataclass
class Boolean(Node):
    value: bool

@dataclass
class Plankton(Node):
    pass

@dataclass
class Name(Node):
    name: str

@dataclass
class SchoolLiteral(Node):
    items: list

@dataclass
class Unary(Node):
    op: str
    operand: Node

@dataclass
class Binary(Node):
    op: str
    left: Node
    right: Node

@dataclass
class Call(Node):
    callee: Node
    args: list

@dataclass
class Index(Node):
    target: Node
    index: Node

#statements
@dataclass
class Bubble(Node):
    values: list

@dataclass
class ExprStmt(Node):
    expr: Node

@dataclass
class Program(Node):
    statements: list

def dump(n):
    """compact s-expression view of a tree, for tests"""
    if isinstance(n, list):
        return "[" + " ".join(dump(x) for x in n) + "]"
    if is_dataclass(n):
        parts = [dump(getattr(n, f.name)) for f in fields(n)
                  if f.name not in ("line", "col")]
        return "(" + " ".join([type(n).__name__] + parts) + ")"
    return repr(n)
