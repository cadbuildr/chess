"""Part view for its manufacturing drawing: the board frame."""
from cadbuildr.foundation import show

from chess.board_assy import BoardFrame, ChessBoard as B

show(BoardFrame(B.TILE_SIZE, B.FRAME_BORDER, B.BOARD_THICK, B.INLAY_T))
