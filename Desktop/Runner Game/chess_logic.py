"""Pure chess rules engine without pygame dependency."""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

Square = Tuple[int, int]
Board = List[List[str]]
Move = Tuple[Square, Square]


def create_initial_board() -> Board:
    return [
        ["br", "bn", "bb", "bq", "bk", "bb", "bn", "br"],
        ["bp"] * 8,
        ["--"] * 8,
        ["--"] * 8,
        ["--"] * 8,
        ["--"] * 8,
        ["wp"] * 8,
        ["wr", "wn", "wb", "wq", "wk", "wb", "wn", "wr"],
    ]


def clone_board(board: Board) -> Board:
    return [row[:] for row in board]


def inside(r: int, c: int) -> bool:
    return 0 <= r < 8 and 0 <= c < 8


def enemy_of(color: str) -> str:
    return "b" if color == "w" else "w"


@dataclass
class GameState:
    board: Board = field(default_factory=create_initial_board)
    turn: str = "w"
    castling: Dict[str, bool] = field(
        default_factory=lambda: {"wK": True, "wQ": True, "bK": True, "bQ": True}
    )
    en_passant: Optional[Square] = None
    last_move: Optional[Move] = None
    history: List[dict] = field(default_factory=list)

    def snapshot(self) -> dict:
        return {
            "board": clone_board(self.board),
            "turn": self.turn,
            "castling": dict(self.castling),
            "en_passant": self.en_passant,
            "last_move": self.last_move,
        }

    def undo(self) -> bool:
        if not self.history:
            return False
        prev = self.history.pop()
        self.board = prev["board"]
        self.turn = prev["turn"]
        self.castling = prev["castling"]
        self.en_passant = prev["en_passant"]
        self.last_move = prev["last_move"]
        return True


def find_king(board: Board, color: str) -> Optional[Square]:
    target = color + "k"
    for r in range(8):
        for c in range(8):
            if board[r][c] == target:
                return (r, c)
    return None


def _pseudo_attacks(board: Board, r: int, c: int) -> List[Square]:
    piece = board[r][c]
    if piece == "--":
        return []
    color, piece_type = piece[0], piece[1]
    moves: List[Square] = []

    if piece_type == "p":
        step = -1 if color == "w" else 1
        for dc in (-1, 1):
            nr, nc = r + step, c + dc
            if inside(nr, nc):
                moves.append((nr, nc))
        return moves

    if piece_type in ("r", "q"):
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            x, y = r + dr, c + dc
            while inside(x, y):
                moves.append((x, y))
                if board[x][y] != "--":
                    break
                x += dr
                y += dc

    if piece_type in ("b", "q"):
        for dr, dc in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
            x, y = r + dr, c + dc
            while inside(x, y):
                moves.append((x, y))
                if board[x][y] != "--":
                    break
                x += dr
                y += dc

    if piece_type == "n":
        for dr, dc in ((2, 1), (2, -1), (-2, 1), (-2, -1), (1, 2), (1, -2), (-1, 2), (-1, -2)):
            x, y = r + dr, c + dc
            if inside(x, y):
                moves.append((x, y))

    if piece_type == "k":
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            x, y = r + dr, c + dc
            if inside(x, y):
                moves.append((x, y))

    return moves


def is_square_attacked(board: Board, r: int, c: int, attacker_color: str) -> bool:
    for rr in range(8):
        for cc in range(8):
            piece = board[rr][cc]
            if piece != "--" and piece[0] == attacker_color:
                if (r, c) in _pseudo_attacks(board, rr, cc):
                    return True
    return False


def is_in_check(board: Board, color: str) -> bool:
    king_pos = find_king(board, color)
    if king_pos is None:
        return False
    return is_square_attacked(board, king_pos[0], king_pos[1], enemy_of(color))


def _pseudo_moves(state: GameState, r: int, c: int) -> List[Square]:
    board = state.board
    piece = board[r][c]
    if piece == "--":
        return []
    color, piece_type = piece[0], piece[1]
    moves: List[Square] = []

    if piece_type == "p":
        step = -1 if color == "w" else 1
        start_row = 6 if color == "w" else 1
        nr = r + step
        if inside(nr, c) and board[nr][c] == "--":
            moves.append((nr, c))
            nr2 = r + 2 * step
            if r == start_row and inside(nr2, c) and board[nr2][c] == "--":
                moves.append((nr2, c))
        for dc in (-1, 1):
            nc = c + dc
            if not inside(nr, nc):
                continue
            target = board[nr][nc]
            if target != "--" and target[0] != color:
                moves.append((nr, nc))
            elif state.en_passant == (nr, nc):
                moves.append((nr, nc))
        return moves

    for x, y in _pseudo_attacks(board, r, c):
        target = board[x][y]
        if target == "--" or target[0] != color:
            moves.append((x, y))

    if piece_type == "k" and not is_in_check(board, color):
        home_row = 7 if color == "w" else 0
        enemy = enemy_of(color)
        if r == home_row and c == 4:
            if state.castling.get(color + "K") and board[home_row][5] == "--" and board[home_row][6] == "--":
                if board[home_row][7] == color + "r":
                    if not is_square_attacked(board, home_row, 5, enemy) and not is_square_attacked(board, home_row, 6, enemy):
                        moves.append((home_row, 6))
            if (
                state.castling.get(color + "Q")
                and board[home_row][1] == "--"
                and board[home_row][2] == "--"
                and board[home_row][3] == "--"
            ):
                if board[home_row][0] == color + "r":
                    if not is_square_attacked(board, home_row, 2, enemy) and not is_square_attacked(board, home_row, 3, enemy):
                        moves.append((home_row, 2))

    return moves


def _apply_to_board(board: Board, sr: int, sc: int, tr: int, tc: int, en_passant: Optional[Square], promotion: str = "q") -> Board:
    tmp = clone_board(board)
    piece = tmp[sr][sc]
    color, piece_type = piece[0], piece[1]
    tmp[sr][sc] = "--"

    # En passant capture
    if piece_type == "p" and en_passant == (tr, tc) and board[tr][tc] == "--" and sc != tc:
        tmp[sr][tc] = "--"

    # Castling rook shift
    if piece_type == "k" and abs(tc - sc) == 2:
        if tc == 6:
            tmp[tr][5] = tmp[tr][7]
            tmp[tr][7] = "--"
        elif tc == 2:
            tmp[tr][3] = tmp[tr][0]
            tmp[tr][0] = "--"

    # Pawn promotion
    if piece_type == "p" and tr in (0, 7):
        piece = color + promotion

    tmp[tr][tc] = piece
    return tmp


def get_legal_moves(state: GameState, r: int, c: int) -> List[Square]:
    piece = state.board[r][c]
    if piece == "--" or piece[0] != state.turn:
        return []
    color = piece[0]
    legal: List[Square] = []
    for tr, tc in _pseudo_moves(state, r, c):
        candidate = _apply_to_board(state.board, r, c, tr, tc, state.en_passant)
        if not is_in_check(candidate, color):
            legal.append((tr, tc))
    return legal


def make_move(state: GameState, sr: int, sc: int, tr: int, tc: int, promotion: str = "q") -> bool:
    if (tr, tc) not in get_legal_moves(state, sr, sc):
        return False

    piece = state.board[sr][sc]
    captured = state.board[tr][tc]
    color, piece_type = piece[0], piece[1]
    state.history.append(state.snapshot())

    old_ep = state.en_passant
    state.board = _apply_to_board(state.board, sr, sc, tr, tc, old_ep, promotion)

    # Update castling rights
    if piece == "wk":
        state.castling["wK"] = state.castling["wQ"] = False
    elif piece == "bk":
        state.castling["bK"] = state.castling["bQ"] = False
    if (sr, sc) == (7, 0) or (tr, tc) == (7, 0):
        state.castling["wQ"] = False
    if (sr, sc) == (7, 7) or (tr, tc) == (7, 7):
        state.castling["wK"] = False
    if (sr, sc) == (0, 0) or (tr, tc) == (0, 0):
        state.castling["bQ"] = False
    if (sr, sc) == (0, 7) or (tr, tc) == (0, 7):
        state.castling["bK"] = False

    # Update en passant square
    if piece_type == "p" and abs(tr - sr) == 2:
        state.en_passant = ((sr + tr) // 2, sc)
    else:
        state.en_passant = None

    state.last_move = ((sr, sc), (tr, tc))
    state.turn = enemy_of(color)
    return True


def has_any_legal_move(state: GameState, color: str) -> bool:
    probe = GameState(
        board=state.board,
        turn=color,
        castling=state.castling,
        en_passant=state.en_passant,
    )
    for r in range(8):
        for c in range(8):
            piece = state.board[r][c]
            if piece != "--" and piece[0] == color and get_legal_moves(probe, r, c):
                return True
    return False


def get_game_status(state: GameState) -> str:
    in_check = is_in_check(state.board, state.turn)
    if not has_any_legal_move(state, state.turn):
        return "checkmate" if in_check else "stalemate"
    return "check" if in_check else "ongoing"
