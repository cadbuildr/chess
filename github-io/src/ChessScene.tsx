import { CadbuildrProvider, MeshGroup, useCadbuildrRender } from '@cadbuildr/sdk-react'
import type { KernelDag } from '@cadbuildr/cad-kernel-r3f'
import { Component, useEffect, useRef, useState, type ReactNode } from 'react'
import { runChessToDag } from './cadRuntime'

// CADBuildr Foundation is Z-up in millimetres; R3F is Y-up. MeshGroup applies
// this via its rotation prop.
const CAD_Z_UP_TO_Y_UP: [number, number, number] = [-Math.PI / 2, 0, 0]

// A full chess set on a table, authored entirely in the cadbuildr/chess library.
const CHESS_PYTHON = `from cadbuildr.foundation import show
from chess.table_scene import ChessOnTable

show(ChessOnTable())
`

const baseUrl = (import.meta.env.VITE_KERNEL_API_BASE_URL as string | undefined) || undefined
const keyId = (import.meta.env.VITE_CADBUILDR_KEY_ID as string | undefined) || undefined
const envToken = (import.meta.env.VITE_CADBUILDR_SESSION_TOKEN as string | undefined) || undefined
// CadbuildrProvider requires keyId OR sessionToken even against a no-auth dev
// kernel-api (which ignores the token). Fall back to a placeholder.
const auth = keyId ? { keyId } : { sessionToken: envToken || 'local-dev' }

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
  const onStatusRef = useRef(onStatus)
  onStatusRef.current = onStatus

  // Build the DAG once — position/scale are just render props, not rebuild triggers.
  useEffect(() => {
    let cancelled = false
    onStatusRef.current?.('building')
    runChessToDag(CHESS_PYTHON)
      .then((next) => {
        if (!cancelled) setDag(next)
      })
      .catch((error) => {
        if (!cancelled) onStatusRef.current?.('error', error instanceof Error ? error.message : String(error))
      })
    return () => {
      cancelled = true
    }
  }, [])

  const { meshPayload } = useCadbuildrRender({ dag })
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
