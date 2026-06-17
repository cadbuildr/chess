import { extend, useThree } from '@react-three/fiber'
import { SparkRenderer, SplatMesh } from '@sparkjsdev/spark'
import { useEffect, useMemo, useRef } from 'react'

// Minimal Gaussian-splat renderer for a World Labs world (ported from
// image-blaster). World Labs splats are authored flipped, so flip on X and apply
// the world's metric scale + ground-plane offset.
const SparkRendererEl = extend(SparkRenderer)
const SplatMeshEl = extend(SplatMesh)
const ignoreRaycast = () => {}

interface Props {
  url: string
  scale?: number
  groundOffset?: number
  flipY?: boolean
}

export function SplatRenderer({ url, scale = 1, groundOffset = 0, flipY = true }: Props) {
  const renderer = useThree((state) => state.gl)
  const sparkRef = useRef<SparkRenderer>(null)
  const splatRef = useRef<SplatMesh>(null)

  useEffect(() => {
    if (splatRef.current) splatRef.current.raycast = ignoreRaycast
    if (sparkRef.current) sparkRef.current.raycast = ignoreRaycast
  }, [])

  const sparkArgs = useMemo(() => ({ renderer, enableLod: true }), [renderer])
  const splatArgs = useMemo(() => ({ url }), [url])

  return (
    <SparkRendererEl ref={sparkRef} args={[sparkArgs]}>
      <group position={[0, groundOffset, 0]} rotation={[flipY ? Math.PI : 0, 0, 0]} scale={scale}>
        <SplatMeshEl ref={splatRef} args={[splatArgs]} />
      </group>
    </SparkRendererEl>
  )
}
