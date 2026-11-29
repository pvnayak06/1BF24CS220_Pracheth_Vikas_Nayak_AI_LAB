# Program 12(b): Coloured Checkers (Red vs Yellow, 6x6 board) using Alpha-Beta Pruning.
# Red is MAX, Yellow is MIN.  Red moves up the board, Yellow moves down.
# Rules: diagonal moves on dark squares, compulsory capture, multi-jumps,
#        a piece reaching the far row becomes a king (kings move both ways).
# Pieces: r / y = normal piece, R / Y = king.   Each side starts with 6 pieces.
# (Change ROWS_OF_PIECES if your lab sheet gives a different starting setup.)

SIZE = 6
ROWS_OF_PIECES = 2
RED, YELLOW = 'r', 'y'
SEARCH_DEPTH = 4
MAX_PLIES = 80                      # stop very long games (draw)

def new_board():
    b = [[' '] * SIZE for _ in range(SIZE)]
    for r in range(SIZE):
        for c in range(SIZE):
            if (r + c) % 2 == 1:
                if r < ROWS_OF_PIECES:           b[r][c] = 'y'
                elif r >= SIZE - ROWS_OF_PIECES: b[r][c] = 'r'
                else:                            b[r][c] = '.'
    return b

def owner(p):     return p.lower()
def is_piece(p):  return p in ('r', 'y', 'R', 'Y')
def inside(r, c): return 0 <= r < SIZE and 0 <= c < SIZE
def promo_row(player): return 0 if player == RED else SIZE - 1

def directions(p):
    if p in ('R', 'Y'): return [(-1, -1), (-1, 1), (1, -1), (1, 1)]
    if p == 'r':        return [(-1, -1), (-1, 1)]
    return [(1, -1), (1, 1)]

def print_board(b):
    print("\n     " + " ".join(str(c) for c in range(SIZE)))
    for r in range(SIZE):
        print(f"  {r}  " + " ".join(b[r][c] for c in range(SIZE)))
    print()

# ---------- move generation ----------
def find_jumps(board, r0, c0):
    tmp = [row[:] for row in board]
    piece0 = tmp[r0][c0]
    tmp[r0][c0] = '.'
    results = []

    def dfs(r, c, piece, path, captured):
        me, found = owner(piece), False
        for dr, dc in directions(piece):
            mr, mc, lr, lc = r + dr, c + dc, r + 2 * dr, c + 2 * dc
            if (inside(lr, lc) and (mr, mc) not in captured
                    and is_piece(tmp[mr][mc]) and owner(tmp[mr][mc]) != me
                    and tmp[lr][lc] == '.'):
                found = True
                new_piece = piece
                if piece in ('r', 'y') and lr == promo_row(me):
                    new_piece = piece.upper()
                new_path, new_cap = path + [(lr, lc)], captured + [(mr, mc)]
                if new_piece != piece:                 # crowned: the move ends
                    results.append((new_path, new_cap))
                else:
                    dfs(lr, lc, new_piece, new_path, new_cap)
        if not found and captured:
            results.append((path, captured))

    dfs(r0, c0, piece0, [(r0, c0)], [])
    return results

def legal_moves(board, player):
    jumps, simple = [], []
    for r in range(SIZE):
        for c in range(SIZE):
            p = board[r][c]
            if is_piece(p) and owner(p) == player:
                jumps += find_jumps(board, r, c)
                for dr, dc in directions(p):
                    nr, nc = r + dr, c + dc
                    if inside(nr, nc) and board[nr][nc] == '.':
                        simple.append(([(r, c), (nr, nc)], []))
    return jumps if jumps else simple          # capturing is compulsory

def apply_move(board, move, player):
    new = [row[:] for row in board]
    path, captured = move
    r0, c0 = path[0]
    piece = new[r0][c0]
    new[r0][c0] = '.'
    for cr, cc in captured:
        new[cr][cc] = '.'
    r1, c1 = path[-1]
    if piece in ('r', 'y') and r1 == promo_row(player):
        piece = piece.upper()
    new[r1][c1] = piece
    return new

def describe(move):
    path, captured = move
    text = f"({path[0][0]},{path[0][1]})"
    sep = " x " if captured else " -> "
    for r, c in path[1:]:
        text += f"{sep}({r},{c})"
    if captured:
        text += f"   [captures {len(captured)}]"
    return text

# ---------- evaluation and alpha-beta ----------
def evaluate(board):
    score = 0
    for row in board:
        for p in row:
            if p == 'r': score += 1
            elif p == 'R': score += 2
            elif p == 'y': score -= 1
            elif p == 'Y': score -= 2
    return score

def alpha_beta(board, depth, alpha, beta, is_max, stats):
    stats['nodes'] += 1
    player = RED if is_max else YELLOW
    moves = legal_moves(board, player)
    if not moves:                                    # blocked or no pieces: loses
        return -1000 - depth if is_max else 1000 + depth
    if depth == 0:
        return evaluate(board)

    if is_max:
        best = float('-inf')
        for k, m in enumerate(moves):
            best = max(best, alpha_beta(apply_move(board, m, player), depth - 1,
                                        alpha, beta, False, stats))
            alpha = max(alpha, best)
            if alpha >= beta:                        # prune
                stats['pruned'] += len(moves) - k - 1
                break
        return best
    else:
        best = float('inf')
        for k, m in enumerate(moves):
            best = min(best, alpha_beta(apply_move(board, m, player), depth - 1,
                                        alpha, beta, True, stats))
            beta = min(beta, best)
            if alpha >= beta:                        # prune
                stats['pruned'] += len(moves) - k - 1
                break
        return best

def best_move(board, player, depth):
    stats = {'nodes': 0, 'pruned': 0}
    moves = legal_moves(board, player)
    best, best_score = None, None
    alpha, beta = float('-inf'), float('inf')
    for m in moves:
        child = apply_move(board, m, player)
        score = alpha_beta(child, depth - 1, alpha, beta, player == YELLOW, stats)
        if player == RED:
            if best is None or score > best_score:
                best, best_score = m, score
            alpha = max(alpha, best_score)
        else:
            if best is None or score < best_score:
                best, best_score = m, score
            beta = min(beta, best_score)
    return best, best_score, stats

# ---------- playing ----------
def count(board):
    red = sum(1 for row in board for p in row if p in ('r', 'R'))
    yellow = sum(1 for row in board for p in row if p in ('y', 'Y'))
    return red, yellow

def human_move(board):
    moves = legal_moves(board, YELLOW)
    print("Your legal moves (Yellow):")
    for i, m in enumerate(moves, 1):
        print(f"  {i}. {describe(m)}")
    while True:
        try:
            k = int(input("Choose a move number: "))
            if 1 <= k <= len(moves):
                return moves[k - 1]
        except ValueError:
            pass
        print("Invalid choice.")

def play(human_plays_yellow):
    board = new_board()
    player = RED
    print("\nRed (r) moves up, Yellow (y) moves down. Kings are R / Y.")
    print("Squares are written as (row,column).")
    print_board(board)

    for ply in range(MAX_PLIES):
        moves = legal_moves(board, player)
        name = "Red" if player == RED else "Yellow"
        if not moves:
            print(f"{name} has no legal moves. {'Yellow' if player == RED else 'Red'} wins!")
            return

        if player == YELLOW and human_plays_yellow:
            move = human_move(board)
            print(f"You (Yellow) play {describe(move)}")
        else:
            move, score, stats = best_move(board, player, SEARCH_DEPTH)
            print(f"{name} plays {describe(move)}")
            print(f"   [score = {score}, nodes searched = {stats['nodes']}, "
                  f"branches pruned = {stats['pruned']}]")

        board = apply_move(board, move, player)
        print_board(board)
        player = YELLOW if player == RED else RED

    red, yellow = count(board)
    print(f"Move limit reached. Red = {red} pieces, Yellow = {yellow} pieces.")
    print("Red leads." if red > yellow else "Yellow leads." if yellow > red else "It's a draw.")

if __name__ == "__main__":
    print("=" * 55)
    print("COLOURED CHECKERS (6x6) USING ALPHA-BETA PRUNING")
    print("=" * 55)
    print("1. Play against the computer (you are Yellow, Red = computer)")
    print("2. Watch computer vs computer")
    choice = input("Choose (1/2): ").strip()
    play(human_plays_yellow=(choice == '1'))
