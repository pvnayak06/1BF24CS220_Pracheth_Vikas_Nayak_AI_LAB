# Forward and backward chaining in one program.
# Facts are (Predicate, person). Rules use the variable 'x'.
# Rule format: (list of premises, conclusion)

rules = [
    ([("Fever", "x"), ("Cough", "x")], ("MayHaveFlu", "x")),   # 1. Fever and Cough -> MayHaveFlu
    ([("Infection", "x")], ("Fever", "x")),                    # 2. Infection -> Fever
    ([("SoreThroat", "x")], ("Cough", "x")),                   # 3. Sore throat -> Cough
]

facts = {("Infection", "Pracheth"), ("SoreThroat", "Pracheth")}

def fill(literal, person):
    return (literal[0], person)

# ---------------- Forward chaining ----------------
def forward_chaining(facts, rules, query):
    known = set(facts)
    people = {p for _, p in known}
    step = 0
    changed = True
    while changed:
        changed = False
        for number, (premises, conclusion) in enumerate(rules, start=1):
            for person in people:
                needed = [fill(p, person) for p in premises]
                new_fact = fill(conclusion, person)
                if all(n in known for n in needed) and new_fact not in known:
                    step += 1
                    print(f"Step {step}: Rule {number} fires: "
                          f"{' & '.join(f'{p}({person})' for p, _ in needed)} -> {new_fact[0]}({person})")
                    known.add(new_fact)
                    changed = True
                    if new_fact == query:
                        return True
    return query in known

# ---------------- Backward chaining ----------------
def backward_chaining(goal, facts, rules, depth=0):
    indent = "  " * depth
    print(f"{indent}Goal: {goal[0]}({goal[1]})")
    if goal in facts:
        print(f"{indent}  -> known FACT")
        return True
    for number, (premises, conclusion) in enumerate(rules, start=1):
        if conclusion[0] == goal[0]:
            print(f"{indent}  Using Rule {number}")
            if all(backward_chaining(fill(p, goal[1]), facts, rules, depth + 2) for p in premises):
                return True
    print(f"{indent}  -> cannot be proved")
    return False

def report(proved, person):
    if proved:
        print(f"\nResult: MayHaveFlu({person}) is PROVED")
    else:
        print(f"\nResult: MayHaveFlu({person}) CANNOT be proved")

if __name__ == "__main__":
    person = input("Enter person to check: ").strip()
    query = ("MayHaveFlu", person)

    print("\n1. Forward chaining")
    print("2. Backward chaining")
    print("3. Both")
    choice = input("Choose (1/2/3): ").strip()

    if choice in ("1", "3"):
        print("\n=== FORWARD CHAINING ===")
        print("Initial facts:", sorted(facts))
        print(f"Query: MayHaveFlu({person})\n")
        report(forward_chaining(facts, rules, query), person)

    if choice in ("2", "3"):
        print("\n=== BACKWARD CHAINING ===\n")
        report(backward_chaining(query, facts, rules), person)
