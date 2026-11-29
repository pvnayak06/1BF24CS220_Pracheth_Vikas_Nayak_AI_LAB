# Forward and backward chaining on the same knowledge base.
# "x" in a rule stands for the person.

PERSON = "Ravi"

FACTS = {f"Infection({PERSON})", f"SoreThroat({PERSON})"}

RULES = [
    (["Infection(x)"], "Fever(x)"),            # 1. Infection -> Fever
    (["SoreThroat(x)"], "Cough(x)"),           # 2. Sore throat -> Cough
    (["Fever(x)", "Cough(x)"], "Flu(x)"),      # 3. Fever and Cough -> Flu
]

GOAL = f"Flu({PERSON})"


def bind(text):
    """Replace the variable x with the actual person."""
    return text.replace("(x)", f"({PERSON})")


# ---------------- Forward chaining ----------------
def forward_chaining(facts, rules, goal):
    print("========== FORWARD CHAINING ==========\n")
    known = set(facts)

    print("Initial Facts:")
    for fact in sorted(known):
        print(fact)

    step = 0
    while goal not in known:
        new_facts = set()
        for premises, conclusion in rules:
            conclusion = bind(conclusion)
            if conclusion not in known and all(bind(p) in known for p in premises):
                new_facts.add(conclusion)

        if not new_facts:          # nothing new can be derived
            break

        step += 1
        print(f"\nStep {step} :")
        for fact in sorted(new_facts):
            print(f"  {fact}")
        known |= new_facts

    print("\nFinal Knowledge Base:")
    for fact in sorted(known):
        print(f"  {fact}")

    if goal in known:
        print(f"\nGoal Proved: {goal}")
    else:
        print(f"\nGoal NOT Proved: {goal}")


# ---------------- Backward chaining ----------------
def backward_chaining(facts, rules, goal):
    print("\n\n========== BACKWARD CHAINING ==========\n")

    print("Initial Facts:")
    for fact in sorted(facts):
        print(fact)

    print(f"\nGoal: {goal}")

    step = [0]
    facts_used = set()

    def prove(g):
        step[0] += 1
        print(f"\nStep {step[0]} : Prove {g}")

        if g in facts:
            print(f"  {g} is a known fact")
            facts_used.add(g)
            return True

        for premises, conclusion in rules:
            if bind(conclusion) == g:
                sub_goals = [bind(p) for p in premises]
                print(f"  Rule used: {' AND '.join(sub_goals)} -> {g}")
                print(f"  New sub-goals: {', '.join(sub_goals)}")
                if all(prove(s) for s in sub_goals):
                    return True

        print(f"  {g} cannot be proved")
        return False

    proved = prove(goal)

    print("\nFacts Used:")
    for fact in sorted(facts_used):
        print(f"  {fact}")

    if proved:
        print(f"\nGoal Proved: {goal}")
    else:
        print(f"\nGoal NOT Proved: {goal}")


if __name__ == "__main__":
    forward_chaining(FACTS, RULES, GOAL)
    backward_chaining(FACTS, RULES, GOAL)
