from typing import ClassVar
# %%
from cadbuildr.foundation import Axis, Line, Part, Point, Sketch, make_anchor


class ChessPiece(Part):
    """Base class for all chess pieces"""

    # Common dimensions
    BASE_DIAMETER: ClassVar[float] = 30  # Width of base
    BASE_HEIGHT: ClassVar[float] = 3  # Height of first vertical section
    STEM_HEIGHT: ClassVar[float] = 2  # Height of stem connection
    TOTAL_HEIGHT: ClassVar[float] = 75  # Standard height for pieces

    #: Turn (degrees about +Z) that makes the piece face +Y, the opponent of
    #: the side that starts on rank 1. Only the knight has a face.
    FACING_DEG: ClassVar[float] = 0.0

    def __init__(self):
        super().__init__()
        # The centre of the underside: what stands on a square.
        self.add_anchor(make_anchor("base"))

    def create_base_sketch(self, sketch):
        """Creates the common base shape used by all pieces"""
        # Base
        sketch.pencil.line_to(self.BASE_DIAMETER / 2, 0)
        sketch.pencil.line(0, self.BASE_HEIGHT)
        sketch.pencil.line(-2, self.STEM_HEIGHT)
        sketch.pencil.arc(-3, 8.97, -6)
        sketch.pencil.line(0, 1)
        sketch.pencil.arc(-2, 2, -2)

        return sketch

    def get_rotation_axis(self, sketch):
        """Creates the standard rotation axis for lathe operations"""
        return Axis(Line(Point(sketch, 0, 0), Point(sketch, 0, 10)))
