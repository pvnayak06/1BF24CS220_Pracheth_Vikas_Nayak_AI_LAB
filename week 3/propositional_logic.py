from itertools import product

SYMBOLS = ["R", "W", "A", "S", "P", "D"]

NAMES = {"R": "It rains", "W": "Road is wet", "A": "Accident happens",
         "S": "You study", "P": "You pass", "D": "You get the degree"}

RULES = [("R", "W"), ("W", "A"), ("S", "P"), ("P", "D")]


def implies(a, b):
    return (not a) or b


def kb(m):
    return all(implies(m[p], m[c]) for p, c in RULES)


def implication_table():
    print("Truth table for  p -> q")
    print(" p      q      p->q")
    for p, q in product([True, False], repeat=2):
        print(f" {str(p):6} {str(q):6} {implies(p, q)}")
    print()


def entails(query):
    for values in product([True, False], repeat=len(SYMBOLS)):
        model = dict(zip(SYMBOLS, values))
        if kb(model) and not query(model):
            return False
    return True


def forward_chain(facts):
    known = set(facts)
    changed = True
    while changed:
        changed = False
        for premise, conclusion in RULES:
            if premise in known and conclusion not in known:
                known.add(conclusion)
                print(f"  {premise} is true, rule {premise}->{conclusion} fires "
                      f"=> {conclusion} ({NAMES[conclusion]})")
                changed = True
    return known


if __name__ == "__main__":
    implication_table()

    print("Model checking (KB entails query?)")
    tests = {
        "R -> A  (rain leads to accident)":   lambda m: implies(m["R"], m["A"]),
        "S -> D  (study leads to degree)":    lambda m: implies(m["S"], m["D"]),
        "A -> R  (accident means rain)":      lambda m: implies(m["A"], m["R"]),
        "D -> S  (degree means studied)":     lambda m: implies(m["D"], m["S"]),
        "R -> D  (rain leads to degree)":     lambda m: implies(m["R"], m["D"]),
    }
    for text, q in tests.items():
        print(f"  {text:40} {entails(q)}")

    print("\nForward chaining, facts = {R}")
    result = forward_chain({"R"})
    print("  Known:", sorted(result))

    print("\nForward chaining, facts = {S}")
    result = forward_chain({"S"})
    print("  Known:", sorted(result))
