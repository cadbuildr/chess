import {
  initializeCadPyodideRuntime,
  runCadPythonCode,
  type PyodideLike,
} from '@cadbuildr/cad-pyodide-runtime'
import type { KernelDag } from '@cadbuildr/cad-kernel-r3f'
import { loadPyodide } from 'pyodide'
import { FOUNDATION_WHEEL_URL, siteUrl } from './site'

// In-browser CADBuildr Foundation runtime: boot Pyodide once, install Foundation
// and the chess library wheel, then run the chess scene Python to capture its DAG.

const PYODIDE_VERSION = '0.29.4'
const PYODIDE_INDEX_URL = `https://cdn.jsdelivr.net/pyodide/v${PYODIDE_VERSION}/full/`
const FOUNDATION_IMPORT_PATH = 'cadbuildr.foundation'
const CHESS_WHEEL = 'local-chess/chess-0.0.0-py3-none-any.whl'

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
        // The runtime installs `<name><version>`; a wheel URL with "*" installs that wheel.
        packages: { foundation: '*', foundationPackageName: FOUNDATION_WHEEL_URL },
        foundationImportPath: FOUNDATION_IMPORT_PATH,
      })
      const wheelUrl = siteUrl(CHESS_WHEEL)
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
