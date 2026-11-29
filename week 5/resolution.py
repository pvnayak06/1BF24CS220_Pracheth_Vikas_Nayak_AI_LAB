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

# ---------- Resolution (keeps track of how each clause was made) ----------
def resolution(clauses):
    clauses = list(clauses)
    seen = set(clauses)
    parents = {}                         # index -> (i, j, literal)
    n_original = len(clauses)

    while True:
        added = False
        for i, j in combinations(range(len(clauses)), 2):
            for lit in clauses[i]:
                if neg(lit) in clauses[j]:
                    new = frozenset((clauses[i] | clauses[j]) - {lit, neg(lit)})
                    if any(neg(l) in new for l in new):
                        continue                         # tautology
                    if new in seen:
                        continue
                    clauses.append(new); seen.add(new); added = True
                    parents[len(clauses) - 1] = (i, j, lit.lstrip('~'))
                    if not new:
                        return clauses, parents, n_original
        if not added:
            return None, None, n_original

def print_proof(clauses, parents, n_original):
    # collect only the steps that lead to the empty clause
    needed, stack = set(), [len(clauses) - 1]
    while stack:
        k = stack.pop()
        if k in parents and k not in needed:
            needed.add(k)
            stack.extend(parents[k][:2])
    order = sorted(needed)
    number = {k: k + 1 for k in range(n_original)}
    for new_no, k in enumerate(order, start=n_original + 1):
        number[k] = new_no
    for k in order:
        a, b, lit = parents[k]
        print(f"  {number[k]}. Resolve {number[a]} and {number[b]} on {lit}:  {show(clauses[k])}")

def solve(kb_statements, query, names=None):
    print("\nKnowledge Base in CNF:")
    kb = []
    for s in kb_statements:
        cl = to_cnf(s)
        kb += cl
        print(f"   {s:<18} ->  " + " & ".join(show(c) for c in cl))
    negated = to_cnf("~(" + query + ")")
    print(f"\nQuery: {query}")
    print("Negated query (added to KB):", " & ".join(show(c) for c in negated))

    allc = kb + negated
    print("\nAll clauses:")
    for i, c in enumerate(allc, 1):
        print(f"  {i}. {show(c)}")

    clauses, parents, n_original = resolution(allc)
    print("\nResolution steps (only the steps that lead to the contradiction):")
    if clauses is None:
        print("  No new clauses can be made and no empty clause was found.")
        print(f"\nResult: {query} CANNOT be proved.")
    else:
        print_proof(clauses, parents, n_original)
        print(f"\nEmpty clause {{ }} reached -> contradiction.")
        print(f"Result: {query} is PROVED.")

if __name__ == "__main__":
    print("=" * 60)
    print("PROGRAM 8 : PROVING A QUERY USING RESOLUTION")
    print("=" * 60)
    print("""
Problem:
  1. If a user enters a valid username and password, authentication succeeds.
  2. If authentication succeeds and OTP is verified, access is granted.
  3. If access is granted, a transaction can be performed.
  4. The username and password are valid.
  5. The OTP is verified.
  Prove: a transaction can be performed.

Symbols:
  V = valid username and password     A = authentication succeeds
  O = OTP is verified                 G = access is granted
  T = a transaction can be performed
""")
    kb = ["V -> A", "A & O -> G", "G -> T", "V", "O"]
    solve(kb, "T")

    # Try your own problem (type statements using ~ & | -> <->)
    while input("\nTry your own problem? (y/n): ").strip().lower() == "y":
        n = int(input("Number of KB statements: "))
        kb = [input(f"KB statement {i+1}: ") for i in range(n)]
        q = input("Query: ")
        solve(kb, q)
