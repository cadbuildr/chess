from typing import ClassVar
# %%
from cadbuildr.foundation import (
    Assembly,
    Material,
    Part,
    Point,
    Square,
    TFHelper,
    show,
    Sketch,
    Extrusion,
)

from chess.bishop_part import Bishop
from chess.king_part import King
from chess.knight_part import Knight
from chess.pawn_part import Pawn
from chess.queen_part import Queen
from chess.rook_part import Rook


class ChessBoard(Assembly):
    TILE_SIZE: ClassVar[int] = 40  # Size of each square on the board
    BOARD_SIZE: ClassVar[int] = 8  # Number of squares per dimension (8x8 for chess)

    def __init__(self):
        super().__init__()
        self.create_board()
        self.add_pieces()

    FRAME_BORDER: ClassVar[float] = 22.0  # solid border around the playing field
    BOARD_THICK: ClassVar[float] = 15.0
    INLAY_T: ClassVar[float] = 3.0  # squares are 3 mm veneer tiles inlaid into a pocket, flush with the top

    def create_board(self):
        """A framed board: one 15 mm frame with a 3 mm pocket, 64 inlaid squares flush with its top."""
        field = self.BOARD_SIZE * self.TILE_SIZE
        frame = Part()
        frame.name.value = "board_frame"
        sk = Sketch(frame.xy())
        frame.add_operation(Extrusion(Square.from_center_and_side(Point(sk, 0, 0), field + 2 * self.FRAME_BORDER), self.BOARD_THICK))
        top = Sketch(frame.xy().get_parallel_plane(self.BOARD_THICK))
        frame.add_operation(Extrusion(Square.from_center_and_side(Point(top, 0, 0), field), -self.INLAY_T, cut=True))
        frame.paint("grey")
        self.add_component(frame)
        z_inlay = self.BOARD_THICK - self.INLAY_T
        for row in range(self.BOARD_SIZE):
            for col in range(self.BOARD_SIZE):
                square = Part()
                sketch = Sketch(square.xy())
                square.add_operation(Extrusion(Square.from_center_and_side(Point(sketch, 0, 0), self.TILE_SIZE - 0.2), self.INLAY_T))
                square.paint("plywood" if (row + col) % 2 == 0 else "grey")
                tf = TFHelper()
                tf.translate_x(col * self.TILE_SIZE - field / 2 + self.TILE_SIZE / 2)
                tf.translate_y(row * self.TILE_SIZE - field / 2 + self.TILE_SIZE / 2)
                tf.translate_z(z_inlay)
                self.add_component(square, tf.get_tf())

    def add_pieces(self):
        initial_positions = {
            "R": Rook,
            "N": Knight,
            "B": Bishop,
            "Q": Queen,
            "K": King,
            "P": Pawn,
        }

        # Standard chess starting positions
        setup = [
            ["R", "N", "B", "Q", "K", "B", "N", "R"],
            ["P", "P", "P", "P", "P", "P", "P", "P"],
            [None] * 8,
            [None] * 8,
            [None] * 8,
            [None] * 8,
            ["P", "P", "P", "P", "P", "P", "P", "P"],
            ["R", "N", "B", "Q", "K", "B", "N", "R"],
        ]

        # Black pieces (rows 0 and 1)
        self.place_pieces(setup[:2], initial_positions, color="black", y_offset=0)

        # White pieces (rows 6 and 7)
        self.place_pieces(setup[6:], initial_positions, color="white", y_offset=6)

    def place_pieces(self, setup, initial_positions, color, y_offset):
        for i, row in enumerate(setup):
            for j, piece in enumerate(row):
                if piece is not None:
                    x_pos = (
                        j * self.TILE_SIZE
                        - (self.BOARD_SIZE / 2) * self.TILE_SIZE
                        + self.TILE_SIZE / 2
                    )
                    y_pos = (
                        (i + y_offset) * self.TILE_SIZE
                        - (self.BOARD_SIZE / 2) * self.TILE_SIZE
                        + self.TILE_SIZE / 2
                    )

                    piece_instance = initial_positions[piece]()  # Create the piece
                    if color == "white":
                        piece_instance.paint("plywood")
                    else:
                        piece_instance.paint("grey")

                    # Translate the piece to the correct position
                    tf = TFHelper()
                    if color == "white":  # face the opponent (knights)
                        tf.rotate_deg((0, 0, 1), 180)
                    tf.translate_x(x_pos)
                    tf.translate_y(y_pos)
                    tf.translate_z(self.BOARD_THICK)  # pieces stand on the board's top face
                    self.add_component(piece_instance, tf.get_tf())


if __name__ == "__main__":
    show(ChessBoard())

# %%
