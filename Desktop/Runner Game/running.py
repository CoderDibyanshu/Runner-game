import pygame
import sys
import copy

pygame.init()


WIDTH, HEIGHT = 640, 640
ROWS, COLS = 8, 8
SQ = WIDTH // 8

WIN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Ayushman Chess – Full Logic")


WHITE = (240, 217, 181)
BROWN = (181, 136, 99)
BLUE = (50, 100, 200)
BLACK = (0, 0, 0)


UNICODE = {
    "wp": "♙", "wr": "♖", "wn": "♘", "wb": "♗", "wq": "♕", "wk": "♔",
    "bp": "♟", "br": "♜", "bn": "♞", "bb": "♝", "bq": "♛", "bk": "♚",
}

FONT = pygame.font.SysFont("arial", 48)


board = [
    ["br","bn","bb","bq","bk","bb","bn","br"],
    ["bp","bp","bp","bp","bp","bp","bp","bp"],
    ["--","--","--","--","--","--","--","--"],
    ["--","--","--","--","--","--","--","--"],
    ["--","--","--","--","--","--","--","--"],
    ["--","--","--","--","--","--","--","--"],
    ["wp","wp","wp","wp","wp","wp","wp","wp"],
    ["wr","wn","wb","wq","wk","wb","wn","wr"],
]

selected = None
valid_moves = []


def get_moves(r, c):
    piece = board[r][c]
    if piece == "--":
        return []
    color = piece[0]
    type = piece[1]

    moves = []
    inside = lambda x, y: 0 <= x < 8 and 0 <= y < 8

    # Pawn
    if type == "p":
        step = -1 if color == "w" else 1
        nr = r + step
        if inside(nr, c) and board[nr][c] == "--":
            moves.append((nr, c))
        for dc in [-1, 1]:
            nc = c + dc
            if inside(nr, nc) and board[nr][nc] != "--" and board[nr][nc][0] != color:
                moves.append((nr, nc))

    # Rook / Queen
    if type in "rq":
        for dr, dc in [(1,0),(-1,0),(0,1),(0,-1)]:
            x, y = r, c
            while True:
                x += dr; y += dc
                if not inside(x, y): break
                if board[x][y] == "--":
                    moves.append((x, y))
                else:
                    if board[x][y][0] != color:
                        moves.append((x, y))
                    break

    # Bishop / Queen
    if type in "bq":
        for dr, dc in [(1,1),(1,-1),(-1,1),(-1,-1)]:
            x, y = r, c
            while True:
                x += dr; y += dc
                if not inside(x, y): break
                if board[x][y] == "--":
                    moves.append((x, y))
                else:
                    if board[x][y][0] != color:
                        moves.append((x, y))
                    break

    # Knight
    if type == "n":
        for dr, dc in [
            (2,1),(2,-1),(-2,1),(-2,-1),
            (1,2),(1,-2),(-1,2),(-1,-2)
        ]:
            x, y = r+dr, c+dc
            if inside(x, y) and (board[x][y] == "--" or board[x][y][0] != color):
                moves.append((x, y))

    # King
    if type == "k":
        for dr, dc in [
            (1,0),(-1,0),(0,1),(0,-1),
            (1,1),(1,-1),(-1,1),(-1,-1)
        ]:
            x, y = r+dr, c+dc
            if inside(x, y) and (board[x][y] == "--" or board[x][y][0] != color):
                moves.append((x, y))

    return moves

# ─────────────────────────────────────────────
# CHECK + LEGAL MOVE LOGIC
# ─────────────────────────────────────────────
def find_king(color):
    for r in range(8):
        for c in range(8):
            if board[r][c] == color + "k":
                return (r, c)

def square_attacked(r, c, attacker_color):
    for rr in range(8):
        for cc in range(8):
            if board[rr][cc] != "--" and board[rr][cc][0] == attacker_color:
                if (r, c) in get_moves(rr, cc):
                    return True
    return False

def in_check(color):
    kr, kc = find_king(color)
    enemy = "b" if color == "w" else "w"
    return square_attacked(kr, kc, enemy)

def simulate_move(sr, sc, tr, tc):
    tmp = copy.deepcopy(board)
    tmp[tr][tc] = tmp[sr][sc]
    tmp[sr][sc] = "--"
    return tmp

def get_legal_moves(r, c):
    piece = board[r][c]
    color = piece[0]
    pseudo = get_moves(r, c)
    legal = []

    for tr, tc in pseudo:
        tmp = simulate_move(r, c, tr, tc)
        saved = copy.deepcopy(board)
        globals()["board"] = tmp

        if not in_check(color):
            legal.append((tr, tc))

        globals()["board"] = saved

    return legal

def no_moves(color):
    for r in range(8):
        for c in range(8):
            if board[r][c] != "--" and board[r][c][0] == color:
                if len(get_legal_moves(r, c)) > 0:
                    return False
    return True

def checkmate_or_stalemate(color):
    if no_moves(color):
        if in_check(color):
            return "checkmate"
        else:
            return "stalemate"
    return None

# ─────────────────────────────────────────────
# DRAW
# ─────────────────────────────────────────────
def draw():
    for r in range(8):
        for c in range(8):
            color = WHITE if (r+c) % 2 == 0 else BROWN
            pygame.draw.rect(WIN, color, (c*SQ, r*SQ, SQ, SQ))

    # Highlight valid moves
    for rr, cc in valid_moves:
        pygame.draw.rect(WIN, BLUE, (cc*SQ, rr*SQ, SQ, SQ), 4)

    # Draw pieces
    for r in range(8):
        for c in range(8):
            p = board[r][c]
            if p != "--":
                text = FONT.render(UNICODE[p], True, BLACK)
                WIN.blit(text, (c*SQ + 15, r*SQ + 8))

    pygame.display.update()

# ─────────────────────────────────────────────
# GAME LOOP
# ─────────────────────────────────────────────
turn = "w"
running = True

while running:
    draw()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if event.type == pygame.MOUSEBUTTONDOWN:
            x, y = pygame.mouse.get_pos()
            r, c = y // SQ, x // SQ

            if selected is None:
                if board[r][c] != "--" and board[r][c][0] == turn:
                    selected = (r, c)
                    valid_moves = get_legal_moves(r, c)
            else:
                if (r, c) in valid_moves:
                    sr, sc = selected
                    board[r][c] = board[sr][sc]
                    board[sr][sc] = "--"
                    turn = "b" if turn == "w" else "w"

                    # Checkmate / Stalemate check
                    result = checkmate_or_stalemate(turn)
                    if result == "checkmate":
                        print("CHECKMATE! Winner:", "white" if turn == "b" else "black")
                        running = False
                    elif result == "stalemate":
                        print("STALEMATE!")
                        running = False

                selected = None
                valid_moves = []
