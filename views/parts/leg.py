"""Part view for its manufacturing drawing: a table leg."""
from cadbuildr.foundation import show

from chess.table_scene import Leg, Table as T

show(Leg(T.LEG, T.HEIGHT - T.TOP_THICKNESS, T.LEG_COLOR))
