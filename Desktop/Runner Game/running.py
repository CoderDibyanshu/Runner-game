"""Pygame UI for the chess game powered by chess_logic."""

import sys
import pygame

from chess_logic import (
    GameState,
    find_king,
    get_game_status,
    get_legal_moves,
    is_in_check,
    make_move,
)

WIDTH, HEIGHT = 640, 688
BOARD_SIZE = 640
SQ = BOARD_SIZE // 8
STATUS_H = HEIGHT - BOARD_SIZE

LIGHT_SQ = (240, 217, 181)
DARK_SQ = (181, 136, 99)
LAST_MOVE_COLOR = (205, 210, 106)
SELECTED_COLOR = (246, 246, 105)
HINT_COLOR = (50, 100, 200)
CHECK_COLOR = (220, 60, 60)
STATUS_BG = (38, 36, 33)
STATUS_FG = (240, 240, 240)
BLACK = (0, 0, 0)

UNICODE = {
    "wp": "♙", "wr": "♖", "wn": "♘", "wb": "♗", "wq": "♕", "wk": "♔",
    "bp": "♟", "br": "♜", "bn": "♞", "bb": "♝", "bq": "♛", "bk": "♚",
}


def board_to_screen(r: int, c: int, flipped: bool):
    if flipped:
        return (7 - r) * SQ, (7 - c) * SQ
    return r * SQ, c * SQ


def screen_to_board(mx: int, my: int, flipped: bool):
    r, c = my // SQ, mx // SQ
    if not (0 <= r < 8 and 0 <= c < 8):
        return None
    if flipped:
        return 7 - r, 7 - c
    return r, c


def draw_board(win, piece_font, status_font, state: GameState, selected, valid_moves, flipped: bool, status: str):
    for r in range(8):
        for c in range(8):
            sy, sx = board_to_screen(r, c, flipped)
            color = LIGHT_SQ if (r + c) % 2 == 0 else DARK_SQ
            if state.last_move and (r, c) in state.last_move:
                color = LAST_MOVE_COLOR
            if selected == (r, c):
                color = SELECTED_COLOR
            pygame.draw.rect(win, color, (sx, sy, SQ, SQ))

    if is_in_check(state.board, state.turn):
        kp = find_king(state.board, state.turn)
        if kp:
            sy, sx = board_to_screen(kp[0], kp[1], flipped)
            pygame.draw.rect(win, CHECK_COLOR, (sx, sy, SQ, SQ), 5)

    for rr, cc in valid_moves:
        sy, sx = board_to_screen(rr, cc, flipped)
        center = (sx + SQ // 2, sy + SQ // 2)
        if state.board[rr][cc] == "--":
            pygame.draw.circle(win, HINT_COLOR, center, 10)
        else:
            pygame.draw.rect(win, HINT_COLOR, (sx, sy, SQ, SQ), 4)

    for r in range(8):
        for c in range(8):
            piece = state.board[r][c]
            if piece != "--":
                sy, sx = board_to_screen(r, c, flipped)
                text = piece_font.render(UNICODE[piece], True, BLACK)
                win.blit(text, (sx + 15, sy + 8))

    pygame.draw.rect(win, STATUS_BG, (0, BOARD_SIZE, WIDTH, STATUS_H))
    turn_label = "White" if state.turn == "w" else "Black"
    if status == "checkmate":
        winner = "Black" if state.turn == "w" else "White"
        msg = f"Checkmate! {winner} wins  |  R: Restart  U: Undo"
    elif status == "stalemate":
        msg = "Stalemate! Draw  |  R: Restart  U: Undo"
    elif status == "check":
        msg = f"{turn_label} to move (CHECK)  |  U: Undo  F: Flip  R: Restart"
    else:
        msg = f"{turn_label} to move  |  U: Undo  F: Flip  R: Restart"
    label = status_font.render(msg, True, STATUS_FG)
    win.blit(label, (16, BOARD_SIZE + 14))
    pygame.display.update()


def main():
    pygame.init()
    win = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Ayushman Chess – Full Logic")
    piece_font = pygame.font.SysFont("arial", 48)
    status_font = pygame.font.SysFont("arial", 18)

    state = GameState()
    selected = None
    valid_moves = []
    flipped = False
    status = get_game_status(state)
    clock = pygame.time.Clock()

    while True:
        draw_board(win, piece_font, status_font, state, selected, valid_moves, flipped, status)
        clock.tick(60)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    state = GameState()
                    selected = None
                    valid_moves = []
                    status = get_game_status(state)
                elif event.key in (pygame.K_u, pygame.K_z):
                    if state.undo():
                        selected = None
                        valid_moves = []
                        status = get_game_status(state)
                elif event.key == pygame.K_f:
                    flipped = not flipped

            if event.type == pygame.MOUSEBUTTONDOWN and status not in ("checkmate", "stalemate"):
                pos = screen_to_board(*pygame.mouse.get_pos(), flipped)
                if pos is None:
                    continue
                r, c = pos
                if selected is None:
                    piece = state.board[r][c]
                    if piece != "--" and piece[0] == state.turn:
                        selected = (r, c)
                        valid_moves = get_legal_moves(state, r, c)
                else:
                    if (r, c) in valid_moves:
                        make_move(state, selected[0], selected[1], r, c)
                        status = get_game_status(state)
                    selected = None
                    valid_moves = []


if __name__ == "__main__":
    main()
