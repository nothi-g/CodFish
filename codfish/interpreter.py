from . import ast_nodes as ast
from .errors import CodfishRuntimeError
import random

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
    if isinstance(v, Route):
        return f"<route {v.name}>"
    if isinstance(v, Builtin):
        return f"<built-in {v.name}"
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    return str(v)

class SurfaceSignal(Exception):
    pass

class DartSignal(Exception):
    pass

MAX_STEPS = 1_000_000

class SpawnSignal(Exception):
    def __init__(self, value):
        self.value = value

class Route:
    def __init__(self, name, params, body, closure):
        self.name = name
        self.params = params
        self.body = body
        self.closure = closure      #habitat where it was declared

class Builtin:
    def __init__(self, name, fn, arity):
        self.name = name
        self.fn = fn
        self.arity = arity   #none means number of arguments (trust any amount)

class Habitat:
    def __init__(self, parent=None, name="pond"):
        self.fish = {}
        self.parent = parent
        self.name = name

    def lookup(self,name):
        h = self
        while h:
            if name in h.fish:
                return h
            h = h.parent
        return None

    def get(self, name):
        h = self.lookup(name)
        return h.fish[name] if h else None

    def root(self):
        h = self
        while h.parent:
            h = h.parent
        return h

class Interpreter:
    def __init__(self, on_print=print):
        self.on_print = on_print
        self.ocean = Habitat(name="ocean")
        self.env = self.ocean
        self.eaten = {}   #name for predator
        self.on_assign = lambda name, value: None
        self.on_eat = lambda predator, prey: None
        self.on_release = lambda name, where: None
        self.steps = 0
        self.install_builtins()

    def install_builtins(self):
        def depth(x):
            if not isinstance(x, (list, str)):
                raise CodfishRuntimeError("depth needs a school or a string")
            return len(x)

        def catch(s, v):
            if not isinstance(s, list):
                raise CodfishRuntimeError("you can only catch into a school")
            s.append(v)
            return None

        def release_one(s):
            if not isinstance(s, list) or not s:
                raise CodfishRuntimeError("there is no fish left to release")
            return s.pop()

        def sonar(prompt=""):
            return input(prompt)

        def roll(a, b):
            return random.randint(int(a), int(b))

        def size(x):
            try:
                n = float(x)
            except (TypeError, ValueError):
                raise CodfishRuntimeError(f"can't turn {show(x)} into a size")
            return int(n) if n.is_integer() else n

        def label(x):
            return show(x) if not isinstance(x, str) else x

        def ripple(n):
            return round(n)

        table = {
            "depth": (depth, 1), "catch": (catch, 2),
            "release_one": (release_one, 1), "sonar": (sonar, None),
            "roll": (roll, 2), "size": (size, 1),
            "label": (label, 1), "ripple": (ripple, 1),
        }
        for name, (fn, arity) in table.items():
            self.ocean.fish[name] = Builtin(name, fn, arity)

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
            case ast.FishDecl():
                value = self.evaluate(stmt.value)
                self.env.fish[stmt.name] = value
                self.eaten.pop(stmt.name, None)
                self.on_assign(stmt.name, value)
            case ast.SchoolDecl():
                value = self.evaluate(stmt.value)
                if not isinstance(value, list):
                    self.fail(stmt, f'"{stmt.name}" is a school, so it needs a [list]')
                self.env.fish[stmt.name] = value
                self.on_assign(stmt.name, value)
            case ast.Assign():
                self.assign(stmt)
            case ast.Grow():
                self.grow(stmt)
            case ast.Eat():
                self.eat(stmt)
            case ast.Release():
                self.release(stmt)
            case ast.Pond():
                outer = self.env
                self.env = Habitat(outer)
                try:
                    for s in stmt.body:
                        self.execute(s)
                finally:
                    self.env = outer
            case ast.If():
                for cond, body in stmt.branches:
                    if truthy(self.evaluate(cond)):
                        self.run_block(body)
                        break
                else:
                    if stmt.else_body is not None:
                        self.run_block(stmt.else_body)
            case ast.Tide():
                n = self.evaluate(stmt.count)
                if not is_number(n) or int(n) != n or n < 0:
                    self.fail(stmt, "a tide needs a whole number of times")
                for _ in range(int(n)):
                    self.tick(stmt)
                    try:
                        self.run_block(stmt.body)
                    except SurfaceSignal:
                        break
                    except DartSignal:
                        continue
            case ast.Current():
                while truthy(self.evaluate(stmt.cond)):
                    self.tick(stmt)
                    try:
                        self.run_block(stmt.body)
                    except SurfaceSignal:
                        break
                    except DartSignal:
                        continue
            case ast.Swim():
                school = self.evaluate(stmt.school)
                if not isinstance(school, (list, str)):
                    self.fail(stmt, "you can only swim through a school or a string")
                for item in list(school):
                    self.tick(stmt)
                    outer = self.env
                    self.env = Habitat(outer)
                    self.env.fish[stmt.var] = item
                    self.on_assign(stmt.var, item)
                    try:
                        for s in stmt.body:
                            self.execute(s)
                    except SurfaceSignal:
                        break
                    except DartSignal:
                        continue
                    finally:
                        self.env = outer
            case ast.Surface():
                raise SurfaceSignal()
            case ast.Dart():
                raise DartSignal()
            case ast.RouteDecl():
                self.env.fish[stmt.name] = Route(stmt.name, stmt.params, stmt.body, self.env)
            case ast.Spawn():
                value = None if stmt.value is None else self.evaluate(stmt.value)
                raise SpawnSignal(value)            
            case _:
                self.fail(stmt, f"I don't know how to swim through {type(stmt).__name__} yet")

    def call(self, node):
        callee = self.evaluate(node.callee)
        args = [self.evaluate(a) for a in node.args]
        if isinstance(callee, Builtin):
            if callee.arity is not None and len(args) != callee.arity:
                self.fail(node, f'"{callee.name}" expected {callee.arity} fish, got {len(args)}')
            try:
                return callee.fn(*args)
            except CodfishRuntimeError as e:
                self.fail(node, e.message)
        if not isinstance(callee, Route):
            self.fail(node, "that isnt a route, so it can't be called")
        if len(args) != len(callee.params):
            self.fail(node, f'route "{callee.name}" expected {len(callee.params)} fish, got {len(args)}')
        outer = self.env
        self.env = Habitat(callee.closure)
        for p, a in zip(callee.params, args):
            self.env.fish[p] = a
        self.tick(node)
        try:
            for s in callee.body:
                self.execute(s)
        except SpawnSignal as sig:
            return sig.value
        finally:
            self.env = outer
        return None

    def number_of(self, node, name):
        h = self.env.lookup(name)
        if not h:
            self.fail(node, f'no fish named "{name}" in this habitat')
        return h, h.fish[name]

    def assign(self, stmt):
        value = self.evaluate(stmt.value)
        target = stmt.target
        if isinstance(target, ast.Name):
            h = self.env.lookup(target.name)
            if not h:
                self.fail(stmt,f'no fish named "{target.name}" yet. Declare it with "fish {target.name} = ..."')
            h.fish[target.name] = value
            self.on_assign(target.name, value)
        else:  #schooll
            school = self.evaluate(target.target)
            i = self.evaluate(target.index)
            if not isinstance(school, list):
                self.fail(stmt, "only a school has slots")
            if not is_number(i) or int(i) != i or not 0 <= int(i) <len(school):
                self.fail(stmt, "that slot is outside school")
            school[int(i)] = value

    def grow(self, stmt):
        h, current = self.number_of(stmt, stmt.name)
        amount = 1 if stmt.amount is None else self.evaluate(stmt.amount)
        if not is_number(current) or not is_number(amount):
            self.fail(stmt, "only number fish can grow or shrink")
        h.fish[stmt.name] = current + stmt.sign * amount
        self.on_assign(stmt.name, h.fish[stmt.name])

    def eat(self,stmt):
        ph, predator = self.number_of(stmt, stmt.predator)
        yh, prey = self.number_of(stmt, stmt.prey)
        if stmt.predator == stmt.prey:
            self.fail(stmt, "a fish cannot eat itself")
        try:
            result = predator + prey
        except TypeError:
            self.fail(stmt, f"{stmt.predator} can't eat {stmt.prey}: they're different kinds of fish")
        ph.fish[stmt.predator] = result
        del yh.fish[stmt.prey]
        self.eaten[stmt.prey] = stmt.predator
        self.on_assign(stmt.predator, result)
        self.on_eat(stmt.predator, stmt.prey)

    def tick(self, node):
        self.steps += 1
        if self.steps > MAX_STEPS:
            self.fail(node, "the tide never went out: step limit reached")

    def run_block(self, body):
        outer = self.env
        self.env = Habitat(outer)
        try:
            for s in body:
                self.execute(s)
        finally:
            self.env = outer

    def release(self, stmt):
        h = self.env.lookup(stmt.name)
        if not h:
            self.fail(stmt, f'no fish named "{stmt.name}" to release')
        target = self.env.root() if stmt.where == "ocean" else h.parent
        if target is None:
            self.fail(stmt, "this fish is already in the outermost habitat")
        target.fish[stmt.name] = h.fish.pop(stmt.name)
        self.on_release(stmt.name, stmt.where)
        
    #experssion
    def evaluate(self, node):
        match node:
            case ast.Number() | ast.String() | ast.Boolean():
                return node.value
            case ast.Plankton():
                return None
            case ast.Name():
                if self.env.lookup(node.name):
                    return self.env.get(node.name)
                if node.name in self.eaten:
                    self.fail(node, f'"{node.name}" was weaten by {self.eaten[node.name]} and is gone') 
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
                return self.call(node)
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