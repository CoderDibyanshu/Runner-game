import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "Desktop", "Runner Game"))

from chess_logic import (
    GameState,
    get_game_status,
    get_legal_moves,
    is_in_check,
    make_move,
)


class TestChessLogic(unittest.TestCase):
    def test_initial_pawn_double_step(self):
        state = GameState()
        self.assertCountEqual(get_legal_moves(state, 6, 4), [(5, 4), (4, 4)])

    def test_fools_mate_checkmate(self):
        state = GameState()
        self.assertTrue(make_move(state, 6, 5, 5, 5))  # f3
        self.assertTrue(make_move(state, 1, 4, 3, 4))  # e5
        self.assertTrue(make_move(state, 6, 6, 4, 6))  # g4
        self.assertTrue(make_move(state, 0, 3, 4, 7))  # Qh4#
        self.assertEqual(get_game_status(state), "checkmate")

    def test_castling_kingside(self):
        state = GameState()
        state.board[7][5] = "--"
        state.board[7][6] = "--"
        self.assertIn((7, 6), get_legal_moves(state, 7, 4))
        self.assertTrue(make_move(state, 7, 4, 7, 6))
        self.assertEqual(state.board[7][6], "wk")
        self.assertEqual(state.board[7][5], "wr")

    def test_en_passant_capture(self):
        state = GameState()
        state.board = [["--"] * 8 for _ in range(8)]
        state.board[7][4] = "wk"
        state.board[0][4] = "bk"
        state.board[3][4] = "wp"
        state.board[1][3] = "bp"
        state.turn = "b"
        self.assertTrue(make_move(state, 1, 3, 3, 3))
        self.assertEqual(state.en_passant, (2, 3))
        self.assertIn((2, 3), get_legal_moves(state, 3, 4))
        self.assertTrue(make_move(state, 3, 4, 2, 3))
        self.assertEqual(state.board[3][3], "--")

    def test_pawn_promotion(self):
        state = GameState()
        state.board = [["--"] * 8 for _ in range(8)]
        state.board[7][4] = "wk"
        state.board[0][4] = "bk"
        state.board[1][0] = "wp"
        self.assertTrue(make_move(state, 1, 0, 0, 0, promotion="q"))
        self.assertEqual(state.board[0][0], "wq")
        self.assertTrue(is_in_check(state.board, "b"))

    def test_undo_restores_state(self):
        state = GameState()
        make_move(state, 6, 4, 4, 4)
        self.assertEqual(state.turn, "b")
        self.assertTrue(state.undo())
        self.assertEqual(state.turn, "w")
        self.assertEqual(state.board[6][4], "wp")
        self.assertEqual(state.board[4][4], "--")

    def test_stalemate(self):
        state = GameState()
        state.board = [["--"] * 8 for _ in range(8)]
        state.board[0][7] = "bk"
        state.board[1][5] = "wq"
        state.board[2][6] = "wk"
        state.turn = "b"
        self.assertEqual(get_game_status(state), "stalemate")


if __name__ == "__main__":
    unittest.main()
