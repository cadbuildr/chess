# chess

An open-source chess lib designed with CADBuildr

![The chess set on its board](preview.png)

## Site

Live at <https://cadbuildr--chess.cadbuildr.io> (and
<https://cadbuildr.github.io/chess/>): the full set on its table, in a World
Labs world. The source is in `github-io/`.

```bash
cd github-io
npm install
npm run dev
```

The scene is `github-io/examples/chess-on-table.py`. The CADbuildr CLI builds
it ahead (from the repository root, in an environment that has
`cadbuildr-foundation` installed):

```bash
cadbuildr artifact build github-io/examples/chess-on-table.py -o github-io/public/cadbuildr
```

The page draws that mesh (`cadbuildr/chess-on-table/mesh.json`). Without the
`cadbuildr/` folder it runs the same file in the browser (Pyodide, Foundation
0.4.2) and asks the CADbuildr kernel API for the mesh; outside the project's
own site that needs a publishable key in `VITE_CADBUILDR_KEY_ID`.

`.github/workflows/deploy.yml` builds the site on every push to `master`,
deploys it to GitHub Pages and pushes it to the `gh-pages` branch, which the
CADbuildr site host publishes (`[tool.cadbuildr.project.site]` in
`pyproject.toml`).
