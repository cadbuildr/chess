from typing import ClassVar
# %%
from cadbuildr.foundation import (
    Sketch,
    Lathe,
    PlaneFactory,
    Extrusion,
    CircularPattern,
    Point,
    show,
)
from chess.utils import ChessPiece


class King(ChessPiece):
    # King-specific dimensions
    CROWN_ARC_HEIGHT: ClassVar[float] = 44.02
    CROWN_ARC_ANGLE: ClassVar[float] = 85
    HEAD_WIDTH: ClassVar[float] = 5
    HEAD_HEIGHT: ClassVar[float] = 10
    TOP_WIDTH: ClassVar[float] = 8
    # Staunton finial: a closed crown, a collar, then a cross (the old 6-slot crenellated cup read as a rook)
    COLLAR_R: ClassVar[float] = 4.0
    COLLAR_H: ClassVar[float] = 3.0
    CROSS_HEIGHT: ClassVar[float] = 16.0
    CROSS_SPAN: ClassVar[float] = 12.0
    CROSS_BAR: ClassVar[float] = 3.6
    CROSS_ARM_Z: ClassVar[float] = 9.0  # arm centre above the cross foot
    CROSS_THICK: ClassVar[float] = 4.0

    def __init__(self):
        super().__init__()
        # Build the King base
        shape, axis = self.get_sketch()
        self.add_operation(Lathe(shape, axis))

        # Cross finial on the collar
        self.add_operation(Extrusion(self.cross_sketch(), self.CROSS_THICK / 2, -self.CROSS_THICK / 2))
        self.paint("plywood")

    def get_sketch(self, debug=False):
        sketch = Sketch(self.xz())

        # Create base
        self.create_base_sketch(sketch)

        # Head
        sketch.pencil.arc(0, self.CROWN_ARC_HEIGHT, self.CROWN_ARC_ANGLE)
        sketch.pencil.arc(1.625, 3.16, -2)
        sketch.pencil.arc(-0.625, 10.84, 10.16)
        sketch.pencil.line(4, 8)
        sketch.pencil.line(0, 2)

        # Top crown: closed and gently domed (no cup), then a collar for the cross
        x, y = sketch.pencil.x, sketch.pencil.y
        sketch.pencil.line_to(self.COLLAR_R + 1.5, y + 2.0)
        sketch.pencil.line_to(self.COLLAR_R, y + 2.0)
        sketch.pencil.line_to(self.COLLAR_R, y + 2.0 + self.COLLAR_H)
        sketch.pencil.line_to(0, y + 2.0 + self.COLLAR_H)
        self._cross_z = y + 2.0 + self.COLLAR_H

        shape = sketch.pencil.get_closed_shape()
        axis = self.get_rotation_axis(sketch)

        if debug:
            return sketch

        return shape, axis

    def cross_sketch(self):
        """Cross profile in the XZ plane (extruded symmetrically through Y), standing on the collar."""
        sketch = Sketch(self.xz())
        z0, h, b, w, za = self._cross_z - 0.5, self.CROSS_HEIGHT, self.CROSS_BAR / 2, self.CROSS_SPAN / 2, self.CROSS_ARM_Z
        pts = [(-b, z0), (b, z0), (b, z0 + za - b), (w, z0 + za - b), (w, z0 + za + b), (b, z0 + za + b),
               (b, z0 + h), (-b, z0 + h), (-b, z0 + za + b), (-w, z0 + za + b), (-w, z0 + za - b), (-b, z0 + za - b)]
        sketch.pencil.move_to(*pts[0])
        for px, pz in pts[1:]:
            sketch.pencil.line_to(px, pz)
        return sketch.pencil.get_closed_shape()


# %%
if __name__ == "__main__":
    show(King())

# %%
