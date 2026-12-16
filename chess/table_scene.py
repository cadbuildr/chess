# %%
"""The chess set on a small wooden table: one assembly, joined by anchors."""

from typing import ClassVar

from cadbuildr.foundation import (
    Assembly,
    Extrusion,
    Part,
    Point,
    RectangleRounded,
    RigidJoint,
    Sketch,
    Square,
    make_anchor,
    show,
)

from chess.board_assy import ChessBoard

__all__ = ["ChessOnTable", "Table"]


class TableTop(Part):
    """Anchors: ``center`` on the top face, ``leg_<i>`` on the underside
    above each leg (+Z pointing down, into the leg)."""

    def __init__(self, width, thickness, leg_inset, corner_radius, color):
        super().__init__()
        sketch = Sketch(self.xy())
        # Rounded corners: the top is what people bump into and hold.
        outline = RectangleRounded(center=sketch.origin, w=width, h=width, radius=corner_radius)
        self.add_operation(Extrusion(outline, thickness))
        self.paint(color)
        self.add_anchor(make_anchor("center", (0, 0, thickness)))
        for k, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
            self.add_anchor(make_anchor(f"leg_{k}", (sx * leg_inset, sy * leg_inset, 0), z_down=True))


class Leg(Part):
    """A square leg. Anchor ``top`` (its +Z points up, out of the leg)."""

    def __init__(self, side, height, color):
        super().__init__()
        sketch = Sketch(self.xy())
        self.add_operation(Extrusion(Square.from_center_and_side(Point(sketch, 0, 0), side), height))
        self.paint(color)
        self.add_anchor(make_anchor("top", (0, 0, height)))


class Table(Assembly):
    """Top and four legs. The legs hang from the top's ``leg_<i>`` anchors.
    Anchor ``top``: the centre of the table top (+Z up)."""

    WIDTH: ClassVar[float] = 520.0  # the board is 364 with its frame
    TOP_THICKNESS: ClassVar[float] = 24.0
    HEIGHT: ClassVar[float] = 324.0  # floor to the top face
    LEG: ClassVar[float] = 36.0
    CORNER_RADIUS: ClassVar[float] = 12.0
    TOP_COLOR: ClassVar[str] = "reddish_brown"
    LEG_COLOR: ClassVar[str] = "dark_brown"

    def __init__(self):
        super().__init__()
        leg_inset = self.WIDTH / 2 - self.LEG
        self.top = TableTop(self.WIDTH, self.TOP_THICKNESS, leg_inset, self.CORNER_RADIUS, self.TOP_COLOR)
        self.ground(self.top.anchor("center"), at=(0, 0, self.HEIGHT))
        for k in range(4):
            leg = Leg(self.LEG, self.HEIGHT - self.TOP_THICKNESS, self.LEG_COLOR)
            # Face to face: the leg's top meets the underside of the table top.
            self.add_joint(RigidJoint(parent_anchor=self.top.anchor(f"leg_{k}"), child_anchor=leg.anchor("top"), flip=True))
        self.add_anchor(make_anchor("top", (0, 0, self.HEIGHT)))


class ChessOnTable(Assembly):
    """A full chess set, in its starting position, on a wooden table."""

    def __init__(self):
        super().__init__()
        self.table = Table()
        self.add_component(self.table)
        self.board = ChessBoard()
        # The board's underside sits face to face on the table top.
        self.add_joint(
            RigidJoint(parent_anchor=self.table.anchor("top"), child_anchor=self.board.anchor("bottom"), flip=True)
        )


if __name__ == "__main__":
    show(ChessOnTable())

# %%
