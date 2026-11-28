# Program 12: Alpha-Beta Pruning.
# The game tree is a nested list. Numbers are leaf values; the root is a MAX node.
# Example:  [[[3, 5], [6, 9]], [[1, 2], [0, -1]]]
import ast

nodes_visited = 0
pruned_count = 0

def alpha_beta(node, depth, alpha, beta, is_max):
    global nodes_visited, pruned_count
    indent = "  " * depth
    nodes_visited += 1

    if not isinstance(node, list):                      # leaf node
        print(f"{indent}Leaf {node}")
        return node

    kind = "MAX" if is_max else "MIN"
    print(f"{indent}{kind} node  (alpha={alpha}, beta={beta})")

    if is_max:
        value = float('-inf')
        for i, child in enumerate(node):
            value = max(value, alpha_beta(child, depth + 1, alpha, beta, False))
            alpha = max(alpha, value)
            if alpha >= beta:
                left = len(node) - i - 1
                if left > 0:
                    pruned_count += left
                    print(f"{indent}  PRUNED {left} remaining branch(es)  (alpha={alpha} >= beta={beta})")
                break
        print(f"{indent}{kind} returns {value}")
        return value
    else:
        value = float('inf')
        for i, child in enumerate(node):
            value = min(value, alpha_beta(child, depth + 1, alpha, beta, True))
            beta = min(beta, value)
            if alpha >= beta:
                left = len(node) - i - 1
                if left > 0:
                    pruned_count += left
                    print(f"{indent}  PRUNED {left} remaining branch(es)  (alpha={alpha} >= beta={beta})")
                break
        print(f"{indent}{kind} returns {value}")
        return value

if __name__ == "__main__":
    default = "[[[3, 5], [6, 9]], [[1, 2], [0, -1]]]"
    text = input(f"Enter game tree as nested list (press Enter for {default}): ").strip()
    tree = ast.literal_eval(text if text else default)

    print()
    result = alpha_beta(tree, 0, float('-inf'), float('inf'), True)

    print(f"\nOptimal value at the root (MAX) = {result}")
    print(f"Nodes visited = {nodes_visited}")
    print(f"Branches pruned = {pruned_count}")
