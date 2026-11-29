import re

# Convention: lowercase atom (x, y, z) = variable; Capitalised atom (Ram, Sita) = constant
# Anything followed by ( ) is a function/predicate, e.g. f(x), P(x, y)

def tokenize(s):
    return re.findall(r'[A-Za-z_]\w*|[(),]', s)

def parse(tokens):
    name = tokens.pop(0)
    if tokens and tokens[0] == '(':
        tokens.pop(0)
        args = []
        while tokens[0] != ')':
            args.append(parse(tokens))
            if tokens[0] == ',':
                tokens.pop(0)
        tokens.pop(0)
        return (name, *args)
    return name

def is_var(t):
    return isinstance(t, str) and t[0].islower()

def show(t):
    if isinstance(t, str):
        return t
    return f"{t[0]}({', '.join(show(a) for a in t[1:])})"

def substitute(t, theta):
    if is_var(t):
        return substitute(theta[t], theta) if t in theta else t
    if isinstance(t, tuple):
        return (t[0], *[substitute(a, theta) for a in t[1:]])
    return t

def occurs(var, t, theta):
    t = substitute(t, theta)
    if t == var:
        return True
    if isinstance(t, tuple):
        return any(occurs(var, a, theta) for a in t[1:])
    return False

def unify(a, b, theta):
    if theta is None:
        return None
    a, b = substitute(a, theta), substitute(b, theta)
    if a == b:
        return theta
    if is_var(a):
        if occurs(a, b, theta):
            print(f"  Occurs check fails: {a} appears in {show(b)}")
            return None
        return {**theta, a: b}
    if is_var(b):
        if occurs(b, a, theta):
            print(f"  Occurs check fails: {b} appears in {show(a)}")
            return None
        return {**theta, b: a}
    if isinstance(a, tuple) and isinstance(b, tuple):
        if a[0] != b[0] or len(a) != len(b):
            print(f"  Mismatch: {show(a)} vs {show(b)}")
            return None
        for x, y in zip(a[1:], b[1:]):
            theta = unify(x, y, theta)
            if theta is None:
                return None
        return theta
    print(f"  Mismatch: {show(a)} vs {show(b)}")
    return None

def run(e1_text, e2_text):
    print(f"Expression 1: {e1_text}")
    print(f"Expression 2: {e2_text}")
    e1 = parse(tokenize(e1_text))
    e2 = parse(tokenize(e2_text))

    result = unify(e1, e2, {})
    print()
    if result is None:
        print("Unification FAILED")
    else:
        print("Unification SUCCESSFUL")
        print("Substitution:", {k: show(substitute(v, result)) for k, v in result.items()})
        print("Unified expression:", show(substitute(e1, result)))

if __name__ == "__main__":
    questions = [
        ("Knows(x,y)",      "Knows(Ram,Sita)"),
        ("P(f(x),y)",       "P(f(Ram),Sita)"),
        ("P(x,x)",          "P(Ram,y)"),
        ("P(f(x),g(y))",    "P(f(Ram),g(Sita))"),
        ("P(x)",            "P(f(x))"),
    ]

    for number, (a, b) in enumerate(questions, start=1):
        print(f"Question {number}")
        run(a, b)
        print()

    # Optional: try any expressions given in the lab
    # (variables lowercase: x, y   constants Capitalised: Ram, Sita)
    while input("Try your own expressions? (y/n): ").strip().lower() == "y":
        a = input("Enter expression 1: ")
        b = input("Enter expression 2: ")
        print()
        run(a, b)
        print()
