# Runner-game (Ayushman Chess)

Pygame chess game with a decoupled, tested pure-Python rules engine.

## Features
- Full legal move validation (pins, checks, checkmate, stalemate)
- Pawn double-step, en passant captures, castling (kingside & queenside), and pawn promotion
- Move highlights: selected square, last move, legal targets, and king-in-check indicator
- Status bar with turn indicator and keyboard shortcuts (`U`/`Z`: Undo, `F`: Flip board, `R`: Restart)
- Pure rules engine in `Desktop/Runner Game/chess_logic.py` with unit tests in `tests/test_logic.py`

## Setup & Run
```bash
pip install -r requirements.txt
python "Desktop/Runner Game/running.py"
```

## Run Tests
```bash
python3 -m unittest discover -s tests -v
```

## Project Structure
- `Desktop/Runner Game/chess_logic.py` — Pure game rules & state management
- `Desktop/Runner Game/running.py` — Pygame UI loop and rendering
- `tests/test_logic.py` — Automated unit tests (no display required)
- `requirements.txt` — Python dependency (`pygame>=2.5.0`)
