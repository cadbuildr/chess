import {
  initializeCadPyodideRuntime,
  runCadPythonCode,
  type PyodideLike,
} from '@cadbuildr/cad-pyodide-runtime'
import type { KernelDag } from '@cadbuildr/cad-kernel-r3f'
import { loadPyodide } from 'pyodide'

// In-browser CADBuildr Foundation runtime: boot Pyodide once, install Foundation
// and the chess library wheel, then run the chess scene Python to capture its DAG.

const PYODIDE_VERSION = '0.29.4'
const PYODIDE_INDEX_URL = `https://cdn.jsdelivr.net/pyodide/v${PYODIDE_VERSION}/full/`
// The runtime defaults the package name to "foundation-core"; the published
// distribution is "cadbuildr-foundation" (imported as cadbuildr.foundation).
const FOUNDATION_PACKAGE_NAME = 'cadbuildr-foundation'
const FOUNDATION_IMPORT_PATH = 'cadbuildr.foundation'
const FOUNDATION_VERSION = '0.2.12'
const BASE_URL = import.meta.env.BASE_URL || '/'
const CHESS_WHEEL = `${BASE_URL}local-chess/chess-0.0.0-py3-none-any.whl`

// The runtime patches builtins.show to capture the DAG, but scripts call
// `from cadbuildr.foundation import show`. Rebind the module's show to the hook.
const SHOW_REBIND = [
  'import builtins as _ib_builtins',
  'from importlib import import_module as _ib_import_module',
  `_ib_import_module(${JSON.stringify(FOUNDATION_IMPORT_PATH)}).show = _ib_builtins.show`,
  'try:',
  `    _ib_import_module(${JSON.stringify(`${FOUNDATION_IMPORT_PATH}.dag_utils`)}).show = _ib_builtins.show`,
  'except Exception:',
  '    pass',
  '',
].join('\n')

let runtimePromise: Promise<PyodideLike> | null = null

function boot(): Promise<PyodideLike> {
  if (!runtimePromise) {
    runtimePromise = (async () => {
      const pyodide = await initializeCadPyodideRuntime({
        loadPyodide: (config) =>
          loadPyodide({ indexURL: config.indexURL }) as unknown as Promise<PyodideLike>,
        indexURL: PYODIDE_INDEX_URL,
        packages: { foundation: FOUNDATION_VERSION, foundationPackageName: FOUNDATION_PACKAGE_NAME },
        foundationImportPath: FOUNDATION_IMPORT_PATH,
      })
      const wheelUrl = new URL(CHESS_WHEEL, location.origin).href
      await pyodide.runPythonAsync(
        `import micropip\nawait micropip.install(${JSON.stringify(wheelUrl)}, deps=False)`,
      )
      return pyodide
    })().catch((error) => {
      runtimePromise = null
      throw error
    })
  }
  return runtimePromise
}

/** Run a chess scene Python string and return the captured kernel DAG. */
export async function runChessToDag(python: string): Promise<KernelDag | null> {
  const pyodide = await boot()
  const { dag } = await runCadPythonCode(pyodide, SHOW_REBIND + python, {
    foundationImportPath: FOUNDATION_IMPORT_PATH,
  })
  return (dag as KernelDag | null) ?? null
}
