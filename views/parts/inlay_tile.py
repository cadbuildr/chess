"""Part view for its manufacturing drawing: an inlay tile."""
from cadbuildr.foundation import show

from chess.board_assy import InlayTile, ChessBoard as B

show(InlayTile(B.TILE_SIZE - B.TILE_GAP, B.INLAY_T, "grey"))
