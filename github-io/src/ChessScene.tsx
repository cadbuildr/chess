import { CadbuildrProvider, MeshGroup, useCadbuildrRender, type SerializedMeshPayload } from '@cadbuildr/sdk-react'
import type { KernelDag } from '@cadbuildr/cad-kernel-r3f'
import { Component, useEffect, useRef, useState, type ReactNode } from 'react'
import CHESS_PYTHON from '../examples/chess-on-table.py?raw'
import { runChessToDag } from './cadRuntime'
import { KEYLESS_TOKEN, ON_CADBUILDR_SITE, keylessFetch, loadBuiltMesh } from './site'

// CADBuildr Foundation is Z-up in millimetres; R3F is Y-up. MeshGroup applies
// this via its rotation prop.
const CAD_Z_UP_TO_Y_UP: [number, number, number] = [-Math.PI / 2, 0, 0]

// A full chess set on a table, authored entirely in the cadbuildr/chess library:
// `examples/chess-on-table.py`. The site workflow builds that file ahead; the
// page draws the built mesh, and runs the file in the browser only when this
// copy of the site has no built mesh.
const BUILT_ID = 'chess-on-table'

const baseUrl = (import.meta.env.VITE_KERNEL_API_BASE_URL as string | undefined) || undefined
const keyId = (import.meta.env.VITE_CADBUILDR_KEY_ID as string | undefined) || undefined
const envToken = (import.meta.env.VITE_CADBUILDR_SESSION_TOKEN as string | undefined) || undefined
// On its own CADbuildr site the page needs no key. Elsewhere it uses the
// publishable key built into the page, or a session token for local checks.
const auth = envToken
  ? { sessionToken: envToken }
  : keyId && !ON_CADBUILDR_SITE
    ? { keyId }
    : { sessionToken: KEYLESS_TOKEN, fetchImpl: keylessFetch }

class CadErrorBoundary extends Component<{ children: ReactNode }, { hasError: boolean }> {
  state = { hasError: false }
  static getDerivedStateFromError() {
    return { hasError: true }
  }
  componentDidCatch(error: unknown) {
    console.warn('CAD rendering failed.', error)
  }
  render() {
    return this.state.hasError ? null : this.props.children
  }
}

interface ChessMeshProps {
  position?: [number, number, number]
  rotation?: [number, number, number]
  scale?: number
  onStatus?: (status: 'building' | 'ready' | 'error', detail?: string) => void
}

function ChessMesh({ position = [0, 0, 0], rotation = [0, 0, 0], scale = 1, onStatus }: ChessMeshProps) {
  const [dag, setDag] = useState<KernelDag | null>(null)
  const [built, setBuilt] = useState<SerializedMeshPayload | null>(null)
  const onStatusRef = useRef(onStatus)
  onStatusRef.current = onStatus

  // Build the DAG once — position/scale are just render props, not rebuild triggers.
  useEffect(() => {
    let cancelled = false
    onStatusRef.current?.('building')
    loadBuiltMesh(BUILT_ID)
      .then(async (mesh) => {
        if (cancelled) return
        if (mesh) {
          setBuilt(mesh)
          return
        }
        const next = await runChessToDag(CHESS_PYTHON)
        if (!cancelled) setDag(next)
      })
      .catch((error) => {
        if (!cancelled) onStatusRef.current?.('error', error instanceof Error ? error.message : String(error))
      })
    return () => {
      cancelled = true
    }
  }, [])

  const { meshPayload: live } = useCadbuildrRender({ dag })
  const meshPayload = built ?? live
  useEffect(() => {
    if (meshPayload) onStatusRef.current?.('ready')
  }, [meshPayload])

  if (!meshPayload) return null
  return (
    <group position={position} rotation={rotation} scale={scale}>
      <MeshGroup meshPayload={meshPayload} position={[0, 0, 0]} rotation={CAD_Z_UP_TO_Y_UP} />
    </group>
  )
}

export function ChessScene(props: ChessMeshProps) {
  return (
    <CadErrorBoundary>
      <CadbuildrProvider baseUrl={baseUrl} {...auth} projectKey="chess">
        <ChessMesh {...props} />
      </CadbuildrProvider>
    </CadErrorBoundary>
  )
}
