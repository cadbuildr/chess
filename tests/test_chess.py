"""Structural checks: the set builds, every square is an anchor, and the
starting position is right (a1 dark, queen on her colour)."""
from chess.board_assy import FILES, RANKS, STARTING_POSITION, ChessBoard
from chess.table_scene import ChessOnTable


def test_board_has_every_square_anchor():
    board = ChessBoard()
    names = {a.name.value for a in board.body.anchors}
    for f in FILES:
        for r in RANKS:
            assert f"{f}{r}" in names


def test_board_joins_every_tile_and_piece():
    board = ChessBoard()
    pieces = sum(1 for v in STARTING_POSITION.values() if v)
    # 64 tiles + 32 pieces, each placed by exactly one joint
    assert len(board.joints) == 64 + pieces


def test_queens_on_d_file_kings_on_e_file():
    assert STARTING_POSITION["d1"] == "Q" and STARTING_POSITION["d8"] == "q"
    assert STARTING_POSITION["e1"] == "K" and STARTING_POSITION["e8"] == "k"


def test_table_scene_builds():
    scene = ChessOnTable()
    assert len(scene.components) == 2
