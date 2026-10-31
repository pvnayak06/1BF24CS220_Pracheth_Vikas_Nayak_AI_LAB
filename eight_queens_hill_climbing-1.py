import random

N = 8


def h(board):
    n = len(board)
    conflicts = 0
    for i in range(n):
        for j in range(i + 1, n):
            same_row = board[i] == board[j]
            same_diag = abs(board[i] - board[j]) == j - i
            if same_row or same_diag:
                conflicts += 1
    return conflicts


def hill_climb(n=N, verbose=False):
    board = [random.randrange(n) for _ in range(n)]
    steps = 0

    while True:
        current_h = h(board)
        if verbose:
            print(f"step {steps}: {board}  h={current_h}")

        if current_h == 0:
            return board, steps

        best_h = current_h
        best_moves = []
        for col in range(n):
            for row in range(n):
                if row == board[col]:
                    continue
                neighbor = board[:]
                neighbor[col] = row
                v = h(neighbor)
                if v < best_h:
                    best_h = v
                    best_moves = [neighbor]
                elif v == best_h and v < current_h:
                    best_moves.append(neighbor)

        if not best_moves:
            return None, steps

        board = random.choice(best_moves)
        steps += 1


def solve_with_restarts(n=N):
    restarts = 0
    while True:
        solution, steps = hill_climb(n)
        if solution is not None:
            return solution, restarts
        restarts += 1


def print_board(board):
    n = len(board)
    for r in range(n):
        print(" ".join("Q" if board[c] == r else "." for c in range(n)))


if __name__ == "__main__":
    solution, restarts = solve_with_restarts()
    print(f"Solution (row for each column): {solution}")
    print(f"Conflicts (h): {h(solution)}")
    print(f"Restarts needed: {restarts}\n")
    print_board(solution)
