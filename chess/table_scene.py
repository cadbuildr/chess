"""A full chess set staged on a wooden table — a single CADBuildr assembly.

Combines the parametric chess pieces/board (board_assy.ChessBoard) with a simple
turned-free table built from extrusions. Everything is Foundation geometry; the
scene is meant to be rendered live (e.g. in a browser via Pyodide + kernel-api).
"""
from typing import ClassVar

from cadbuildr.foundation import (
    Assembly,
    Part,
    Sketch,
    Point,
    Square,
    Extrusion,
    TFHelper,
    show,
)

from chess.board_assy import ChessBoard


def _box(side: float, z0: float, z1: float, color: str) -> Part:
    part = Part()
    sketch = Sketch(part.xy())
    square = Square.from_center_and_side(Point(sketch, 0, 0), side)
    part.add_operation(Extrusion(square, z1, z0))
    part.paint(color)
    return part


class ChessOnTable(Assembly):
    TABLE_W: ClassVar[float] = 520.0     # table-top edge (board is 320, plus margin)
    TABLE_TOP_T: ClassVar[float] = 24.0  # table-top thickness
    TABLE_H: ClassVar[float] = 300.0     # floor -> underside of table top
    LEG: ClassVar[float] = 36.0          # square leg side
    TOP_COLOR: ClassVar[str] = "reddish_brown"
    LEG_COLOR: ClassVar[str] = "dark_brown"

    def __init__(self):
        super().__init__()
        top_z0 = self.TABLE_H
        top_z1 = self.TABLE_H + self.TABLE_TOP_T

        # Table top.
        self.add_component(_box(self.TABLE_W, top_z0, top_z1, self.TOP_COLOR))

        # Four legs from the floor to the underside of the top.
        inset = self.TABLE_W / 2 - self.LEG
        for sx in (-1, 1):
            for sy in (-1, 1):
                leg = _box(self.LEG, 0.0, top_z0, self.LEG_COLOR)
                tf = TFHelper()
                tf.translate_x(sx * inset)
                tf.translate_y(sy * inset)
                self.add_component(leg, tf.get_tf())

        # Chess board + pieces, sitting on the table top.
        tf = TFHelper()
        tf.translate_z(top_z1)
        self.add_component(ChessBoard(), tf.get_tf())


if __name__ == "__main__":
    show(ChessOnTable())
