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

@dataclass
class FishDecl(Node):
    name: str
    value: Node

@dataclass
class SchoolDecl(Node):
    name: str
    value: Node

@dataclass
class Assign(Node):
    target: Node     #name/index
    value: Node

@dataclass
class Grow(Node):
    name: str
    amount: Node | None
    sign: int        #+1 grow, -1 shrink

@dataclass
class Eat(Node):
    predator: str
    prey: str

@dataclass
class Release(Node):
    name: str
    where: str          #river/ocean

@dataclass
class Pond(Node):
    body: list

@dataclass
class If(Node):
    branches: list
    else_body: list | None

@dataclass
class Tide(Node):
    count: None
    body: list

@dataclass
class Current(Node):
    cond: Node
    body: list

@dataclass
class Swim(Node):
    var: str
    school: Node
    body: list

@dataclass
class Surface(Node):
    pass          #break

@dataclass
class Dart(Node):
    pass         #continue

@dataclass
class RouteDecl(Node):
    name: str
    params: list
    body: list

@dataclass
class Spawn(Node):
    value: Node | None

def dump(n):
    """compact s-expression view of a tree, for tests"""
    if isinstance(n, list):
        return "[" + " ".join(dump(x) for x in n) + "]"
    if is_dataclass(n):
        parts = [dump(getattr(n, f.name)) for f in fields(n)
                  if f.name not in ("line", "col")]
        return "(" + " ".join([type(n).__name__] + parts) + ")"
    return repr(n)
