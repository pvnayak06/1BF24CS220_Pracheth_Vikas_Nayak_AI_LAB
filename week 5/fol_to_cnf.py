import re
from itertools import count

# ---------- Parser ----------
def tokenize(s):
    return re.findall(r'<->|->|[()~&|,]|[A-Za-z_]\w*', s)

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
        left = self.unary()
        while self.peek() == '&':
            self.eat(); left = ('and', left, self.unary())
        return left
    def unary(self):
        tok = self.peek()
        if tok == '~':
            self.eat(); return ('not', self.unary())
        if tok in ('forall', 'exists'):
            self.eat(); var = self.eat()
            return (tok, var, self.unary())
        if tok == '(':
            self.eat(); tree = self.iff()
            if self.eat() != ')':
                raise ValueError("Missing )")
            return tree
        return self.predicate()
    def predicate(self):
        name = self.eat()
        if self.peek() != '(':
            raise ValueError("Predicate needs brackets: " + str(name))
        self.eat(); args = []
        while self.peek() != ')':
            args.append(self.term())
            if self.peek() == ',': self.eat()
        self.eat()
        return ('pred', name, tuple(args))
    def term(self):
        name = self.eat()
        if self.peek() == '(':
            self.eat(); args = []
            while self.peek() != ')':
                args.append(self.term())
                if self.peek() == ',': self.eat()
            self.eat()
            return ('fn', name, tuple(args))
        return ('var', name) if name[0].islower() else ('const', name)

# ---------- Printing ----------
def show_term(t):
    if t[0] in ('var', 'const'): return t[1]
    return f"{t[1]}({', '.join(show_term(a) for a in t[2])})"

def show(f):
    op = f[0]
    if op == 'pred': return f"{f[1]}({', '.join(show_term(a) for a in f[2])})"
    if op == 'not':  return "~" + show(f[1])
    if op in ('forall', 'exists'):
        body = show(f[2])
        return f"{op} {f[1]} " + (body if f[2][0] in ('and', 'or', 'imp', 'iff') else "(" + body + ")")
    sym = {'and': ' & ', 'or': ' | ', 'imp': ' -> ', 'iff': ' <-> '}[op]
    return "(" + show(f[1]) + sym + show(f[2]) + ")"

# ---------- Step 1: eliminate -> and <-> ----------
def eliminate(f):
    op = f[0]
    if op == 'pred': return f
    if op == 'not': return ('not', eliminate(f[1]))
    if op in ('forall', 'exists'): return (op, f[1], eliminate(f[2]))
    a, b = eliminate(f[1]), eliminate(f[2])
    if op == 'imp': return ('or', ('not', a), b)
    if op == 'iff': return ('and', ('or', ('not', a), b), ('or', ('not', b), a))
    return (op, a, b)

# ---------- Step 2: move negation inwards ----------
def push_not(f):
    op = f[0]
    if op == 'pred': return f
    if op in ('forall', 'exists'): return (op, f[1], push_not(f[2]))
    if op == 'not':
        g = f[1]
        if g[0] == 'pred': return f
        if g[0] == 'not': return push_not(g[1])
        if g[0] == 'and': return ('or', push_not(('not', g[1])), push_not(('not', g[2])))
        if g[0] == 'or':  return ('and', push_not(('not', g[1])), push_not(('not', g[2])))
        if g[0] == 'forall': return ('exists', g[1], push_not(('not', g[2])))
        if g[0] == 'exists': return ('forall', g[1], push_not(('not', g[2])))
    return (op, push_not(f[1]), push_not(f[2]))

# ---------- substitution helper ----------
def sub_term(t, var, new):
    if t[0] == 'var': return new if t[1] == var else t
    if t[0] == 'fn': return ('fn', t[1], tuple(sub_term(a, var, new) for a in t[2]))
    return t

def substitute(f, var, new):
    op = f[0]
    if op == 'pred': return ('pred', f[1], tuple(sub_term(a, var, new) for a in f[2]))
    if op == 'not': return ('not', substitute(f[1], var, new))
    if op in ('forall', 'exists'):
        return f if f[1] == var else (op, f[1], substitute(f[2], var, new))
    return (op, substitute(f[1], var, new), substitute(f[2], var, new))

# ---------- Step 3: standardize variables apart ----------
def standardize(f, counter):
    op = f[0]
    if op == 'pred': return f
    if op == 'not': return ('not', standardize(f[1], counter))
    if op in ('forall', 'exists'):
        new_name = f"{f[1]}{next(counter)}"
        body = substitute(f[2], f[1], ('var', new_name))
        return (op, new_name, standardize(body, counter))
    return (op, standardize(f[1], counter), standardize(f[2], counter))

# ---------- Step 4: Skolemize (remove exists) ----------
def skolemize(f, universals, counter):
    op = f[0]
    if op == 'forall':
        return ('forall', f[1], skolemize(f[2], universals + [f[1]], counter))
    if op == 'exists':
        name = f"Sk{next(counter)}"
        term = ('fn', name, tuple(('var', u) for u in universals)) if universals else ('const', name)
        return skolemize(substitute(f[2], f[1], term), universals, counter)
    if op == 'not': return ('not', skolemize(f[1], universals, counter))
    if op == 'pred': return f
    return (op, skolemize(f[1], universals, counter), skolemize(f[2], universals, counter))

# ---------- Step 5: drop universal quantifiers ----------
def drop_forall(f):
    op = f[0]
    if op == 'forall': return drop_forall(f[2])
    if op == 'pred': return f
    if op == 'not': return ('not', drop_forall(f[1]))
    return (op, drop_forall(f[1]), drop_forall(f[2]))

# ---------- Step 6: distribute | over & ----------
def clauses_of(f):
    if f[0] == 'and': return clauses_of(f[1]) + clauses_of(f[2])
    if f[0] == 'or':
        return [a + b for a in clauses_of(f[1]) for b in clauses_of(f[2])]
    return [[f]]

def convert(text):
    f = Parser(text).parse()
    f = eliminate(f)
    f = push_not(f)
    f = standardize(f, count(1))
    f = skolemize(f, [], count(1))
    f = drop_forall(f)
    cl = clauses_of(f)

    print("FOL:", text)
    print("\nCNF:")
    for i, c in enumerate(cl, 1):
        print(f"  {i}. " + " | ".join(show(l) for l in c))

QUESTIONS = [
    ("Every employee who is assigned to a project has a manager who supervises that employee.",
     "forall x forall p (Employee(x) & Project(p) & AssignedTo(x, p) -> "
     "exists m (Manager(m) & Supervises(m, x)))"),

    ("For every project assigned to an employee, the manager allocates at least one resource.",
     "forall x forall p forall m (Employee(x) & Project(p) & AssignedTo(x, p) & "
     "Manager(m) & Supervises(m, x) -> exists r (Resource(r) & Allocates(m, p, r)))"),

    ("Every student is eligible if and only if the student has completed all the mandatory "
     "courses and has no disciplinary record.",
     "forall x (Student(x) -> (Eligible(x) <-> "
     "(forall c (Mandatory(c) -> Completed(x, c)) & ~Disciplinary(x))))"),
]

if __name__ == "__main__":
    print("=" * 70)
    print("PROGRAM 10 : FIRST ORDER LOGIC TO CNF")
    print("=" * 70)

    for english, fol in QUESTIONS:
        print(f"\n{'-' * 70}")
        convert(fol)

    # Try your own statement
    # (forall x (...)   exists y (...)   ~  &  |  ->  <->)
    while input("\nTry your own statement? (y/n): ").strip().lower() == "y":
        print()
        convert(input("Enter FOL statement: "))
