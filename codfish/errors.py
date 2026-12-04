class CodfishError(Exception):
    def __init__(self, message, line=None, col=None):
        self.message = message
        self.line = line
        self.col = col
        super().__init__(self.format())

    def format(self):
        where = ""
        if self.line is not None:
            where = f"line {self.line}"
            if self.col is not None:
                where += f", col {self.col}"
            where += ": "
        return f"Codfish got hooked at {where}{self.message}"

class CodfishSyntaxError(CodfishError):
    pass

class CodfishRuntimeError(CodfishError):
    pass