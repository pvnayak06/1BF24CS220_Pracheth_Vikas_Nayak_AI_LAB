# Program 8: Propositional logic - prove a query using resolution.
# Syntax:  ~ NOT,  & AND,  | OR,  -> IMPLIES,  <-> IF AND ONLY IF
# Example KB statement:  A -> C      Example query:  B | C
import re
from itertools import combinations

# ---------- Parser ----------
def tokenize(s):
    return re.findall(r'<->|->|[()~&|]|[A-Za-z_]\w*', s)

class Parser:
    def __init__(self, text):
        self.t, self.i = tokenize(text), 0
    def peek(self):
        return self.t[self.i] if self.i < len(self.t) else None
    def eat(self):
        tok = self.peek(); self.i += 1; return tok
    def parse(self):
        tree = self.iff()
        if self.peek() is not None:
            raise ValueError("Unexpected token: " + self.peek())
        return tree
    def iff(self):
        left = self.imp()
        while self.peek() == '<->':
            self.eat(); left = ('iff', left, self.imp())
        return left
    def imp(self):
        left = self.or_()
        if self.peek() == '->':
            self.eat(); return ('imp', left, self.imp())
        return left
    def or_(self):
        left = self.and_()
        while self.peek() == '|':
            self.eat(); left = ('or', left, self.and_())
        return left
    def and_(self):
        left = self.not_()
        while self.peek() == '&':
            self.eat(); left = ('and', left, self.not_())
        return left
    def not_(self):
        if self.peek() == '~':
            self.eat(); return ('not', self.not_())
        return self.atom()
    def atom(self):
        tok = self.eat()
        if tok == '(':
            tree = self.iff()
            if self.eat() != ')':
                raise ValueError("Missing )")
            return tree
        if tok is None or not re.match(r'[A-Za-z_]', tok):
            raise ValueError("Invalid expression")
        return ('var', tok)

# ---------- Convert to CNF ----------
def eliminate(f):                       # remove -> and <->
    op = f[0]
    if op == 'var': return f
    if op == 'not': return ('not', eliminate(f[1]))
    a, b = eliminate(f[1]), eliminate(f[2])
    if op == 'imp': return ('or', ('not', a), b)
    if op == 'iff': return ('and', ('or', ('not', a), b), ('or', ('not', b), a))
    return (op, a, b)

def push_not(f):                        # move ~ inwards (De Morgan)
    op = f[0]
    if op == 'var': return f
    if op == 'not':
        g = f[1]
        if g[0] == 'var': return f
        if g[0] == 'not': return push_not(g[1])
        if g[0] == 'and': return ('or', push_not(('not', g[1])), push_not(('not', g[2])))
        if g[0] == 'or':  return ('and', push_not(('not', g[1])), push_not(('not', g[2])))
    return (op, push_not(f[1]), push_not(f[2]))

def clauses_of(f):                      # distribute | over &
    if f[0] == 'and': return clauses_of(f[1]) + clauses_of(f[2])
    if f[0] == 'or':
        return [a | b for a in clauses_of(f[1]) for b in clauses_of(f[2])]
    if f[0] == 'not': return [frozenset(['~' + f[1][1]])]
    return [frozenset([f[1]])]

def to_cnf(text):
    return [c for c in clauses_of(push_not(eliminate(Parser(text).parse())))
            if not any(('~' + l) in c for l in c)]       # drop tautologies

def neg(lit):
    return lit[1:] if lit.startswith('~') else '~' + lit

def show(c):
    return "{ " + ", ".join(sorted(c)) + " }" if c else "{ } (EMPTY)"

# ---------- Resolution ----------
def resolution(clauses):
    clauses = list(clauses)
    seen = set(clauses)
    print("\nClauses:")
    for i, c in enumerate(clauses, 1):
        print(f"  {i}. {show(c)}")
    print("\nResolution steps:")
    while True:
        added = False
        for i, j in combinations(range(len(clauses)), 2):
            for lit in clauses[i]:
                if neg(lit) in clauses[j]:
                    new = frozenset((clauses[i] | clauses[j]) - {lit, neg(lit)})
                    if any(neg(l) in new for l in new):
                        continue                             # tautology
                    if new in seen:
                        continue
                    clauses.append(new); seen.add(new); added = True
                    print(f"  {len(clauses)}. Resolve {i+1} and {j+1} on {lit.lstrip('~')}: {show(new)}")
                    if not new:
                        return True
        if not added:
            return False

if __name__ == "__main__":
    n = int(input("Number of KB statements: "))
    kb = []
    for i in range(n):
        s = input(f"KB statement {i+1}: ")
        cl = to_cnf(s)
        print("   CNF:", " & ".join(show(c) for c in cl))
        kb += cl
    q = input("Query: ")
    negated_query = to_cnf("~(" + q + ")")
    print("Negated query CNF:", " & ".join(show(c) for c in negated_query))

    if resolution(kb + negated_query):
        print("\nEmpty clause reached -> Query is PROVED (KB entails the query).")
    else:
        print("\nNo empty clause -> Query CANNOT be proved.")
