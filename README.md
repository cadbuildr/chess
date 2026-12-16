# chess

A Staunton chess set, its inlaid board and a small table, modelled in
[CADbuildr Foundation](https://github.com/cadbuildr/foundation). The board is
one part with an anchor on every square; each tile and each piece is joined to
its anchor, so the starting position is data, not coordinates.

![The chess set in its starting position, rendered in the CADbuildr Prototype app](preview.png)

- Site: <https://cadbuildr--chess.cadbuildr.io> (the set on its table, in a World Labs world)
- Hub: <https://hub.cadbuildr.com/projects/cadbuildr/chess>

## Install

```bash
pip install "cadbuildr-chess @ git+https://github.com/cadbuildr/chess"
```

## Use

```python
from cadbuildr.foundation import show
from chess.board_assy import ChessBoard
from chess.table_scene import ChessOnTable

show(ChessBoard())    # board, 64 inlaid tiles and 32 pieces
show(ChessOnTable())  # the same board on a table
```

Single pieces are parts: `King`, `Queen`, `Rook`, `Bishop`, `Knight` and
`Pawn` in `chess/<piece>_part.py`. Each has a `base` anchor at the centre of
its foot.

## How it is put together

- `BoardFrame` carries anchors `a1` … `h8` on its top face and `inlay_a1` …
  `inlay_h8` at the floor of the inlay pocket. a1 is a dark square.
- `ChessBoard` joins each tile to its `inlay_<square>` anchor and each piece's
  `base` to its square with a `RigidJoint`. Black pieces are turned 180° on
  their square so the knights face each other.
- `Table` hangs its legs from the top's `leg_<n>` anchors; `ChessOnTable` sets
  the board's `bottom` anchor on the table's `top` anchor.

![The set on its table](docs/table.png)

## Site

The site source is in `github-io/` and its scene is
`github-io/examples/chess-on-table.py`. `.github/workflows/deploy.yml` builds
the mesh with the CADbuildr CLI on every push to `master` and pushes the site
to the `gh-pages` branch, which the CADbuildr site host publishes.

```bash
cd github-io
npm install
npm run dev
```

Add `?debug` to the URL for the placement tuner and camera readout.

## Develop

```bash
uv venv && uv pip install -e ".[test]"
pytest
```

## License

See [LICENSE](LICENSE).
