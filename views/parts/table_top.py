"""Part view for its manufacturing drawing: the table top."""
from cadbuildr.foundation import show

from chess.table_scene import Table as T, TableTop

show(TableTop(T.WIDTH, T.TOP_THICKNESS, T.WIDTH / 2 - T.LEG, T.CORNER_RADIUS, T.TOP_COLOR))
