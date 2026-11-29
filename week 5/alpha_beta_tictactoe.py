# Program 12(a): Tic-Tac-Toe using Alpha-Beta Pruning.
# The computer is MAX (wants the highest score), the human is MIN.
# Score: +10 (computer wins), -10 (human wins), 0 (draw).
# A win is scored 10 - depth (faster wins are better) and a loss depth - 10.

WIN_LINES = [(0, 1, 2), (3, 4, 5), (6, 7, 8),
             (0, 3, 6), (1, 4, 7), (2, 5, 8),
             (0, 4, 8), (2, 4, 6)]

def winner(b):
    for x, y, z in WIN_LINES:
        if b[x] != ' ' and b[x] == b[y] == b[z]:
            return b[x]
    return None

def print_board(b):
    print()
    for r in range(3):
        print(" " + " | ".join(b[r * 3:r * 3 + 3]) + "      " +
              " | ".join(str(r * 3 + c + 1) for c in range(3)))
        if r < 2:
            print("---+---+---    ---+---+---")
    print()

# ---------- plain minimax (no pruning), only used to compare node counts ----------
def minimax(b, depth, is_max, comp, hum, stats):
    stats['nodes'] += 1
    w = winner(b)
    if w == comp: return 10 - depth
    if w == hum:  return depth - 10
    if ' ' not in b: return 0
    best = -100 if is_max else 100
    for i in range(9):
        if b[i] == ' ':
            b[i] = comp if is_max else hum
            v = minimax(b, depth + 1, not is_max, comp, hum, stats)
            b[i] = ' '
            best = max(best, v) if is_max else min(best, v)
    return best

# ---------- alpha-beta pruning ----------
def alpha_beta(b, depth, alpha, beta, is_max, comp, hum, stats):
    stats['nodes'] += 1
    w = winner(b)
    if w == comp: return 10 - depth
    if w == hum:  return depth - 10
    if ' ' not in b: return 0

    cells = [i for i in range(9) if b[i] == ' ']
    if is_max:
        best = -100
        for k, i in enumerate(cells):
            b[i] = comp
            best = max(best, alpha_beta(b, depth + 1, alpha, beta, False, comp, hum, stats))
            b[i] = ' '
            alpha = max(alpha, best)
            if alpha >= beta:                       # prune
                stats['pruned'] += len(cells) - k - 1
                break
        return best
    else:
        best = 100
        for k, i in enumerate(cells):
            b[i] = hum
            best = min(best, alpha_beta(b, depth + 1, alpha, beta, True, comp, hum, stats))
            b[i] = ' '
            beta = min(beta, best)
            if alpha >= beta:                       # prune
                stats['pruned'] += len(cells) - k - 1
                break
        return best

def best_move(b, comp, hum):
    stats = {'nodes': 0, 'pruned': 0}
    best_score, move = -100, None
    alpha = -100
    for i in range(9):
        if b[i] == ' ':
            b[i] = comp
            score = alpha_beta(b, 1, alpha, 100, False, comp, hum, stats)
            b[i] = ' '
            if score > best_score:
                best_score, move = score, i
            alpha = max(alpha, best_score)
    return move, best_score, stats

def compare_on_empty_board():
    b = [' '] * 9
    s1 = {'nodes': 0}
    minimax(b, 0, True, 'X', 'O', s1)
    s2 = {'nodes': 0, 'pruned': 0}
    alpha_beta(b, 0, -100, 100, True, 'X', 'O', s2)
    print("\nSearching the complete game tree from an empty board:")
    print(f"  Minimax (no pruning)    : {s1['nodes']:>8} nodes")
    print(f"  Alpha-beta pruning      : {s2['nodes']:>8} nodes")
    print(f"  Nodes saved             : {s1['nodes'] - s2['nodes']:>8}"
          f"  ({100 * (s1['nodes'] - s2['nodes']) / s1['nodes']:.1f}% fewer)")

def play():
    choice = ''
    while choice not in ('X', 'O'):
        choice = input("Do you want to be X or O? (X moves first): ").strip().upper()
    hum = choice
    comp = 'O' if hum == 'X' else 'X'
    b = [' '] * 9
    turn = 'X'
    print("\nBoard positions are numbered 1-9 (shown on the right).")

    while True:
        print_board(b)
        if turn == hum:
            try:
                pos = int(input("Your move (1-9): ")) - 1
            except ValueError:
                print("Enter a number 1-9."); continue
            if pos not in range(9) or b[pos] != ' ':
                print("Invalid move, try again."); continue
            b[pos] = hum
        else:
            move, score, stats = best_move(b, comp, hum)
            b[move] = comp
            print(f"Computer ({comp}) plays {move + 1}   "
                  f"[score = {score}, nodes searched = {stats['nodes']}, "
                  f"branches pruned = {stats['pruned']}]")

        w = winner(b)
        if w or ' ' not in b:
            print_board(b)
            if w == hum:   print("You win!")
            elif w == comp: print("Computer wins!")
            else:           print("It's a draw!")
            break
        turn = 'O' if turn == 'X' else 'X'

if __name__ == "__main__":
    print("=" * 50)
    print("TIC-TAC-TOE USING ALPHA-BETA PRUNING")
    print("=" * 50)
    print("1. Play against the computer")
    print("2. Compare minimax and alpha-beta (node count)")
    choice = input("Choose (1/2): ").strip()
    if choice == '2':
        compare_on_empty_board()
    else:
        play()
