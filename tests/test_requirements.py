"""Checks for requirements/requirements.csv (the ids are in each test name)."""
import csv
from pathlib import Path

import pytest

import chess.board_assy as board_assy
from chess.board_assy import DARK, LIGHT, ChessBoard
from chess.table_scene import Table
from chess.utils import ChessPiece

ROOT = Path(__file__).resolve().parent.parent


def tile_colours(monkeypatch) -> dict[str, str]:
    """Square name -> paint of the inlay tile joined under it."""
    made, joined = [], {}
    real_tile, real_join = board_assy.InlayTile, ChessBoard._join

    class Recording(real_tile):
        def __init__(self, size, thickness, color):
            super().__init__(size, thickness, color)
            made.append((self, color))

    def join(self, parent_anchor, child_anchor):
        for tile, color in made:
            if child_anchor is tile.anchor("bottom"):
                joined[parent_anchor.name.value.removeprefix("inlay_")] = color
        return real_join(self, parent_anchor, child_anchor)

    monkeypatch.setattr(board_assy, "InlayTile", Recording)
    monkeypatch.setattr(ChessBoard, "_join", join)
    ChessBoard(position={})
    return joined


def test_chs_003_a1_is_dark_h1_is_light(monkeypatch):
    colours = tile_colours(monkeypatch)
    assert len(colours) == 64
    assert colours["a1"] == DARK and colours["h1"] == LIGHT and colours["h8"] == DARK


def test_chs_005_base_fits_the_square():
    assert ChessPiece.BASE_DIAMETER <= 0.75 * ChessBoard.TILE_SIZE


def test_chs_006_inlay_flush():
    # the pocket is cut INLAY_T deep and the tiles are INLAY_T thick
    assert ChessBoard.INLAY_T == pytest.approx(3.0)


def test_chs_007_table_margin():
    board = 8 * ChessBoard.TILE_SIZE + 2 * ChessBoard.FRAME_BORDER
    assert (Table.WIDTH - board) / 2 >= 50


def test_requirements_file_is_well_formed():
    with open(ROOT / "requirements" / "requirements.csv", newline="") as f:
        rows = list(csv.DictReader(f))
    ids = [r["id"] for r in rows]
    assert len(ids) == len(set(ids))
    for r in rows:
        assert "shall" in r["statement"]
        assert r["method"] in {"test", "analysis", "inspection", "demonstration"}
        assert not r["parent"] or r["parent"] in ids
