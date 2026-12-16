# %%
"""A framed chess board with inlaid squares and the 32 pieces in their
starting position, put together with anchors: every square is an anchor
named like the square (``a1`` ... ``h8``), and a piece stands on a square by
name."""

from typing import ClassVar

from cadbuildr.foundation import (
    Assembly,
    Extrusion,
    Part,
    Point,
    RigidJoint,
    Sketch,
    Square,
    make_anchor,
    show,
)

from chess.bishop_part import Bishop
from chess.king_part import King
from chess.knight_part import Knight
from chess.pawn_part import Pawn
from chess.queen_part import Queen
from chess.rook_part import Rook

__all__ = ["ChessBoard", "FILES", "RANKS", "STARTING_POSITION"]

FILES = "abcdefgh"
RANKS = "12345678"

PIECES = {"K": King, "Q": Queen, "R": Rook, "B": Bishop, "N": Knight, "P": Pawn}

#: Square -> piece letter, upper case for white, lower case for black.
STARTING_POSITION = {
    **{f"{f}1": p for f, p in zip(FILES, "RNBQKBNR")},
    **{f"{f}2": "P" for f in FILES},
    **{f"{f}7": "p" for f in FILES},
    **{f"{f}8": p for f, p in zip(FILES, "rnbqkbnr")},
}

LIGHT, DARK = "plywood", "grey"


class BoardFrame(Part):
    """The board's body: a 15 mm frame with a 3 mm pocket for the inlay.

    Anchors: ``a1`` ... ``h8`` at the centre of each square on the playing
    surface (+Z up, +Y towards rank 8), ``inlay_a1`` ... at the pocket floor
    under each square, and ``bottom`` at the centre of the underside.
    """

    def __init__(self, tile: float, border: float, thickness: float, inlay: float):
        super().__init__()
        field = 8 * tile
        sketch = Sketch(self.xy())
        self.add_operation(
            Extrusion(Square.from_center_and_side(Point(sketch, 0, 0), field + 2 * border), thickness)
        )
        top = Sketch(self.xy().get_parallel_plane(thickness))
        self.add_operation(
            Extrusion(Square.from_center_and_side(Point(top, 0, 0), field), -inlay, cut=True)
        )
        self.paint(DARK)
        for i, f in enumerate(FILES):
            for j, r in enumerate(RANKS):
                x = (i - 3.5) * tile
                y = (j - 3.5) * tile
                self.add_anchor(make_anchor(f"{f}{r}", (x, y, thickness)))
                self.add_anchor(make_anchor(f"inlay_{f}{r}", (x, y, thickness - inlay)))
        self.add_anchor(make_anchor("bottom", z_down=True))


class InlayTile(Part):
    """One veneer square, 0.2 mm smaller than its pocket cell."""

    def __init__(self, size: float, thickness: float, color: str):
        super().__init__()
        sketch = Sketch(self.xy())
        self.add_operation(Extrusion(Square.from_center_and_side(Point(sketch, 0, 0), size), thickness))
        self.paint(color)
        self.add_anchor(make_anchor("bottom"))


class ChessBoard(Assembly):
    """The board and the pieces of ``position`` (default: the starting
    position). a1 is a dark square and white starts on ranks 1 and 2.

    Anchor ``bottom``: the centre of the board's underside (its +Z points
    down, so it mates face to face with a table top).
    """

    TILE_SIZE: ClassVar[float] = 40.0
    FRAME_BORDER: ClassVar[float] = 22.0
    BOARD_THICK: ClassVar[float] = 15.0
    INLAY_T: ClassVar[float] = 3.0  # inlaid squares, flush with the frame's top
    TILE_GAP: ClassVar[float] = 0.2

    def __init__(self, position: dict | None = None):
        super().__init__()
        self.body = BoardFrame(self.TILE_SIZE, self.FRAME_BORDER, self.BOARD_THICK, self.INLAY_T)
        self.add_component(self.body)
        self.add_anchor(make_anchor("bottom", z_down=True))

        for i, f in enumerate(FILES):
            for j, r in enumerate(RANKS):
                color = DARK if (i + j) % 2 == 0 else LIGHT  # a1 (0, 0) is dark
                tile = InlayTile(self.TILE_SIZE - self.TILE_GAP, self.INLAY_T, color)
                self._join(self.body.anchor(f"inlay_{f}{r}"), tile.anchor("bottom"))

        for square, letter in (STARTING_POSITION if position is None else position).items():
            self.place(letter, square)

    def place(self, letter: str, square: str):
        """Stand a piece (``"K"`` white king, ``"n"`` black knight...) on a square."""
        piece = PIECES[letter.upper()]()
        white = letter.isupper()
        piece.paint(LIGHT if white else DARK)
        facing = piece.FACING_DEG + (0.0 if white else 180.0)
        seat = self.body.anchor(square)
        if facing:
            seat = seat.rotated_deg(facing, name=f"{square}_{letter}")
        self._join(seat, piece.anchor("base"))
        return piece

    def _join(self, parent_anchor, child_anchor):
        self.add_joint(RigidJoint(parent_anchor=parent_anchor, child_anchor=child_anchor, flip=False))


if __name__ == "__main__":
    show(ChessBoard())

# %%
