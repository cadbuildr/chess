"""Write bom/bom.csv from the model.

Quantities are counted from the assembly by cadbuildr-bom, never typed; this
file only says what each part is (part number, description, how it is made,
material). Run it after changing the design, and commit the CSV with the
change (tests/test_bom.py fails while the CSV is out of date):

    pip install "cadbuildr-bom @ git+https://github.com/cadbuildr/bom@v0.3.0"
    python bom/make_bom.py
"""
from __future__ import annotations

import csv
import io
import sys
from pathlib import Path

from cadbuildr.bom import build_bom

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from chess.table_scene import ChessOnTable  # noqa: E402

BOM_CSV = ROOT / "bom" / "bom.csv"
COLUMNS = ["find_number", "part_number", "description", "quantity", "unit", "make", "material", "notes"]

# Paint colour (hex, as the model reports it) -> the material it stands for.
LIGHT, DARK = "#ba8a61", "#808080"
PIECE_MATERIAL = {LIGHT: "PLA, natural", DARK: "PLA, grey"}

# Part name in the model -> (part number stem, description, make).
PARTS = {
    "board_frame": ("CHS-100", "FRAME, BOARD, 364 X 364 X 15, 3 MM POCKET", "machine"),
    "inlay_tile": ("CHS-110", "TILE, INLAY, 39.8 X 39.8 X 3", "cut"),
    "table_top": ("CHS-200", "TOP, TABLE, 520 X 520 X 24, R12 CORNERS", "machine"),
    "leg": ("CHS-210", "LEG, TABLE, 36 X 36 X 300", "cut"),
    "king": ("CHS-301", "PIECE, KING", "print"),
    "queen": ("CHS-302", "PIECE, QUEEN", "print"),
    "rook": ("CHS-303", "PIECE, ROOK", "print"),
    "bishop": ("CHS-304", "PIECE, BISHOP", "print"),
    "knight": ("CHS-305", "PIECE, KNIGHT", "print"),
    "pawn": ("CHS-306", "PIECE, PAWN", "print"),
}
WOOD = {
    "board_frame": {DARK: "Birch plywood 15 mm, grey stain"},
    "inlay_tile": {LIGHT: "Birch plywood 3 mm, clear finish", DARK: "Birch plywood 3 mm, grey stain"},
    "table_top": {"#693d2b": "Oak 24 mm, oiled"},
    "leg": {"#401f00": "Oak 36 x 36 mm, dark oil"},
}


def rows() -> list[dict]:
    out = []
    for row in build_bom(ChessOnTable()).rows:
        stem, description, make = PARTS[row.name]
        if make == "print":
            side = "L" if row.material == LIGHT else "D"
            material = PIECE_MATERIAL[row.material]
            description += ", WHITE" if side == "L" else ", BLACK"
        else:
            side = {LIGHT: "L", DARK: "D"}.get(row.material, "")
            material = WOOD[row.name][row.material]
        out.append(
            {
                "part_number": f"{stem}-{side}" if side else stem,
                "description": description,
                "quantity": row.quantity,
                "unit": "ea",
                "make": make,
                "material": material,
                "notes": "",
            }
        )
    out.sort(key=lambda r: r["part_number"])
    for i, r in enumerate(out, start=1):
        r["find_number"] = i
    return out


def render() -> str:
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=COLUMNS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows())
    return buf.getvalue()


if __name__ == "__main__":
    BOM_CSV.write_text(render())
    print(f"wrote {BOM_CSV.relative_to(ROOT)}")
