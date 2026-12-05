from . import ast_nodes as ast
from .errors import CodfishRuntimeError

def is_number(v):
    return isinstance (v, (int, float)) and not isinstance(v, bool)

def truthy(v):
    #dead, plankton, 0 and "" are supposed to be false if im sure
    if v is None or v is False:
        return False
    if is_number(v) and v == 0:
        return False
    if v == "":
        return False
    return True

def show(v):
    if v is True:
        return "alive"
    if v is False:
        return "dead"
    if v is None:
        return "plankton"
    if isinstance(v, list):
        return "[" + ", ".join(show(x) if not isinstance(x, str) else f'"{x}"' for x in v) + "]"
    return str(v)

class Interpreter:
    def __init__(self, on_print=print):
        self.on_print = on_print
        self.env = {}   #fish on here

    def fail(self, node, message):
        raise CodfishRuntimeError(message, node.line, node.col)

    #statement
    def run(self, program):
        for stmt in program.statements:
            self.execute(stmt)

    def execute(self, stmt):
        match stmt:
            case ast.Bubble():
                self.on_print(" ".join(show(self.evaluate(v)) for v in stmt.values))
            case ast.ExprStmt():
                self.evaluate(stmt.expr)
            case _:
                self.fail(stmt, f"I don't know how to swim through {type(stmt).__name__} yet")

    #experssion
    def evaluate(self, node):
        match node:
            case ast.Number() | ast.String() | ast.Boolean():
                return node.value
            case ast.Plankton():
                return None
            case ast.Name():
                if node.name in self.env:
                    return self.env[node.name]
                self.fail(node, f'no fish named "{node.name}" in this habitat')
            case ast.SchoolLiteral():
                return [self.evaluate(i) for i in node.items]
            case ast.Unary():
                return self.unary(node)
            case ast.Binary():
                return self.binary(node)
            case ast.Index():
                return self.index(node)
            case ast.Call():
                self.fail(node, "routes aren't built yet")
            case _:
                self.fail(node, f"can't evaluate {type(node).__name__}")

    def unary(self, node):
        value = self.evaluate(node.operand)
        if node.op == "not":
            return not truthy(value)
        if not is_number(value):
            self.fail(node, "you can only negete a number")
        return -value

    def binary(self, node):
        op = node.op
        left = self.evaluate(node.left)
        if op == "and":
            return self.evaluate(node.right) if truthy(left) else left
        if op == "or":
            return left if truthy(left) else self.evaluate(node.right)
        right = self.evaluate(node.right)

        if op == "==":
            return left == right
        if op == "!=":
            return left != right

        if op == "+" and isinstance(left, str) and isinstance(right, str):
            return left + right
        if op == "+" and isinstance(left, list) and isinstance(right, list):
            return left + right

        if not (is_number(left) and is_number(right)):
            if op in ("<", ">", "<=", ">=") and isinstance(left, str) and isinstance(right, str):
                pass #strings go on alphabetically(trust)
            else:
                self.fail(node, f"you can't use '{op}' on {show(left)} and {show(right)}")

        match op:
            case "+": return left + right
            case "-": return left - right
            case "*": return left * right
            case "/":
                if right == 0:
                    self.fail(node, "the current can't flow into zero (division by zero)")
                result = left / right
                return int(result) if result.is_integer() else result
            case "%":
                if right == 0:
                    self.fail(node, "the current can't flow into zero (modulo by zero)")
                return left % right
            case "<": return left < right
            case ">": return left > right
            case "<=": return left <= right
            case ">=": return left >= right

    def index(self,node):
        target = self.evaluate(node.target)
        i = self.evaluate(node.index)
        if not isinstance(target, (list, str)):
            self.fail(node, "only a school or a string can be indexed")
        if not is_number(i) or int(i) != i:
            self.fail(node, "a school index must be a whole number")
        i = int(i)
        if not 0 <= i <  len(target):
            self.fail(node, f"index {i} is outside the school (size {len(target)})")
        return target[i]

def run_source(source, on_print=print):
    from .parser import parse
    Interpreter(on_print).run(parse(source))