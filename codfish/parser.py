from .import ast_nodes as ast
from .errors import CodfishSyntaxError
from .lexer import TokenType as T, tokenize

class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    #helper
    def peek(self):
        return self.tokens[self.pos]

    def advance(self):
        tok = self.tokens[self.pos]
        if tok.type != T.EOF:
            self.pos += 1
        return tok

    def check(self, *types):
        return self.peek().type in types

    def match(self, *types):
        if self.check(*types):
            return self.advance()
        return None

    def error(self, message=None, tok=None):
        tok = tok or self.peek()
        if message is None:
            shown = "the end of the water" if tok.type == T.EOF else tok.value
            message = f"something's fishy near {shown!r}"
        raise CodfishSyntaxError(message, tok.line, tok.col)

    def expect(self, type_, message):
        if self.check(type_):
            return self.advance()
        self.error(message)

    def expect_one(self, *types_and_message):
        *types, message = types_and_message
        if self.check(*types):
            return self.advance()
        self.error(message)

    def skip_newlines(self):
        while self.match(T.NEWLINE):
            pass

    #program & statement
    def parse(self):
        first = self.peek()
        statements = []
        self.skip_newlines()
        while not self.check(T.EOF):
            statements.append(self.statement())
            if not self.check(T.EOF):
                self.expect(T.NEWLINE, "expected the end of the line here")
            self.skip_newlines()
        return ast.Program(first.line, first.col, statements)

    def block(self):
        self.expect(T.LBRACE, "expected '{' to open the habitat")
        self.skip_newlines()
        body=[]
        while not self.check(T.RBRACE, T.EOF):
            body.append(self.statement())
            if not self.check(T.RBRACE):
                self.expect(T.NEWLINE, "expected the end of line here")
            self.skip_newlines()
        self.expect(T.RBRACE, "this habitat is missing its closing '}'")
        return body

    def statement(self):
        tok = self.peek()
        line, col = tok.line, tok.col

        if self.match(T.BUBBLE):
            values = [self.expression()]
            while self.match(T.COMMA):
                values.append(self.expression())
            return ast.Bubble(line, col, values)

        if self.match(T.FISH):
            name = self.expect(T.IDENT, "a fish needs a name").value
            self.expect(T.EQ, "expected '=' after the fish's name")
            return ast.FishDecl(line, col, name, self.expression())

        if self.match(T.SCHOOL):
            name = self.expect(T.IDENT, "a school needs a name").value
            self.expect(T.EQ, "expected '=' after the school's name")
            return ast.SchoolDecl(line, col, name, self.expression())

        if self.check(T.GROW, T.SHRINK):
            sign = 1 if self.advance().type == T.GROW else -1
            name = self.expect(T.IDENT, "which fish should change size").value
            amount = self.expression() if self.match(T.BY) else None
            return ast.Grow(line, col, name, amount, sign)

        if self.match(T.RELEASE):
            name = self.expect(T.IDENT, "which fish are you releasing?").value
            self.expect(T.INTO, "expected 'into' (release x into river)")
            where = self.expect_one(T.RIVER, T.OCEAN, "release into 'river' or 'ocean'")
            return ast.Release(line, col, name, where.value)

        if self.match(T.POND):
            return ast.Pond(line, col, self.block())

        if self.match(T.HUNGRY):
            branches = []
            cond = self.expression()
            branches.append((cond, self.block()))
            else_body = None
            while self.check(T.FULL):
                self.advance()
                if self.match(T.HUNGRY):
                    cond = self.expression()
                    branches.append((cond, self.block()))
                else:
                    else_body = self.block()
                    break
            return ast.If(line, col, branches, else_body)

        if self.match(T.TIDE):
            count = self.expression()
            self.expect(T.TIMES, "expected 'times' (tide 5 times { ... })")
            return ast.Tide(line, col, count, self.block())

        if self.match(T.CURRENT):
            cond = self.expression()
            return ast.Current(line, col, cond, self.block())

        if self.match(T.SWIM):
            var = self.expect(T.IDENT, "which fish is swimming?").value
            self.expect(T.IN, "expected 'in' (swim f in school { ... })")
            school = self.expression()
            return ast.Swim(line, col, var, school, self.block())

        if self.match(T.SURFACE):
            return ast.Surface(line, col)

        if self.match(T.DART):
            return ast.Dart(line, col)

        if self.match(T.ROUTE):
            name = self.expect(T.IDENT, "a route needs a name").value
            self.expect(T.LPAREN, "expected '()' after the route's name")
            params = []
            if not self.check(T.RPAREN):
                params.append(self.expect(T.IDENT, "expected a parameter name").value)
                while self.match(T.COMMA):
                    params.append(self.expect(T.IDENT, "expected a parameter name").value)
            self.expect(T.RPAREN, "expected ')' after the parameters")
            return ast.RouteDecl(line, col, name, params, self.block())

        if self.match(T.SPAWN):
            value = None
            if not self.check(T.NEWLINE, T.RBRACE, T.EOF):
                value = self.expression()
            return ast.Spawn(line, col, value)

        #IDENT eat IDENT (if im sure)
        if self.check(T.IDENT) and self.tokens[self.pos + 1].type == T.EATS:
            predator = self.advance().value
            self.advance()    # eats
            prey = self.expect(T.IDENT, "what is being eaten?").value
            return ast.Eat(line, col, predator, prey)

        #assignment
        expr = self.expression()
        if self.match(T.EQ):
            if not isinstance(expr, (ast.Name, ast.Index)):
                self.error("you can only asssign to a fish or a school slot", tok)
            return ast.Assign(line, col, expr, self.expression())
        return ast.ExprStmt(line, col, expr)
    
    #expressions
    def expression(self):
        return self.or_expr()

    def binary_left(self, next_rule, *op_types):
        left = next_rule()
        while self.check(*op_types):
            op = self.advance()
            right = next_rule()
            left = ast.Binary(op.line, op.col, op.value, left, right)
        return left

    def or_expr(self):
        return self.binary_left(self.and_expr, T.OR)

    def and_expr(self):
        return self.binary_left(self.not_expr, T.AND)

    def not_expr(self):
        if tok := self.match(T.NOT):
            return ast.Unary(tok.line, tok.col, "not", self.not_expr())
        return self.comparison()

    def comparison(self):
        return self.binary_left(self.term, T.EQEQ, T.NOTEQ, T.LT, T.GT, T.LTE, T.GTE)

    def term(self):
        return self.binary_left(self.factor, T.PLUS, T.MINUS)

    def factor(self):
        return self.binary_left(self.unary, T.STAR, T.SLASH, T.PERCENT)

    def unary(self):
        if tok := self.match(T.MINUS):
            return ast.Unary(tok.line, tok.col, "-", self.unary())
        return self.postfix()

    def postfix(self):
        node = self.primary()
        while True:
            if tok := self.match(T.LPAREN):
                args = []
                if not self.check(T.RPAREN):
                    args.append(self.expression())
                    while self.match(T.COMMA):
                        args.append(self.expression())
                self.expect(T.RPAREN, "this route call is missing its closing ')'")
                node = ast.Call(tok.line, tok.col, node, args)
            elif tok := self.match(T.LBRACKET):
                index = self.expression()
                self.expect(T.RBRACKET, "expected ']' after the school index")
                node = ast.Index(tok.line, tok.col, node, index)
            else:
                return node

    def primary(self):
        tok = self.peek()
        if self.match(T.NUMBER):
            return ast.Number(tok.line, tok.col, tok.value)
        if self.match(T.STRING):
            return ast.String(tok.line, tok.col, tok.value)
        if self.match(T.ALIVE):
            return ast.Boolean(tok.line,tok.col, True)
        if self.match(T.DEAD):
            return ast.Boolean(tok.line, tok.col, False)
        if self.match(T.PLANKTON):
            return ast.Plankton(tok.line, tok.col)
        if self.match(T.IDENT):
            return ast.Name(tok.line, tok.col, tok.value)
        if self.match(T.LBRACKET):
            items = []
            if not self.check(T.RBRACKET):
                items.append(self.expression())
                while self.match(T.COMMA):
                    items.append(self.expression())
            self.expect(T.RBRACKET, "this school is missing its closing ']'")
            return ast.SchoolLiteral(tok.line, tok.col, items)
        if self.match(T.LPAREN):
            expr = self.expression()
            self.expect(T.RPAREN, "expected ')' to close the bubble")
            return expr
        self.error()

def parse(source: str) -> ast.Program:
    return Parser(tokenize(source)).parse()