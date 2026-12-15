import React, { useRef } from 'react'
import { Canvas, useFrame, useThree } from '@react-three/fiber'
import { Environment, Lightformer } from '@react-three/drei'
import Watch from './Watch'
import { store } from '../store'

function Lights({ mobile }) {
  const key = useRef()
  const rim = useRef()
  const fill = useRef()
  const scene = useThree((s) => s.scene)
  useFrame(({ clock }) => {
    const env = store.env ?? 1
    scene.environmentIntensity = 0.35 + env * 0.75
    const t = clock.elapsedTime
    if (key.current) {
      key.current.intensity = 1.2 + env * 1.8
      // slow light sweep for metallic glints
      key.current.position.x = 3 + Math.sin(t * 0.25) * 1.5
    }
    if (rim.current) rim.current.intensity = 10 + env * 30
    if (fill.current) fill.current.intensity = 0.15 + env * 0.25
  })
  return (
    <>
      <ambientLight ref={fill} intensity={0.25} />
      <directionalLight
        ref={key}
        position={[3, 5, 6]}
        intensity={2.5}
        castShadow={!mobile}
        shadow-mapSize={[1024, 1024]}
        shadow-bias={-0.0004}
        shadow-normalBias={0.02}
        shadow-camera-left={-4}
        shadow-camera-right={4}
        shadow-camera-top={4}
        shadow-camera-bottom={-4}
        shadow-camera-near={1}
        shadow-camera-far={20}
      />
      <spotLight ref={rim} position={[-5, 3, -6]} angle={0.5} penumbra={1} intensity={20} decay={1} />
    </>
  )
}

function Studio() {
  // Monochrome studio built from light panels: no external HDR required.
  return (
    <Environment resolution={256} frames={1}>
      <color attach="background" args={['#1c1c1c']} />
      <Lightformer form="rect" intensity={3} color="#ffffff" position={[0, 6, -2]} rotation-x={Math.PI / 2} scale={[12, 6, 1]} />
      <Lightformer form="rect" intensity={2.2} color="#f5f3ef" position={[-6, 1, 2]} rotation-y={Math.PI / 2} scale={[8, 1.2, 1]} />
      <Lightformer form="rect" intensity={1.6} color="#ffffff" position={[6, -1, 1]} rotation-y={-Math.PI / 2} scale={[8, 0.8, 1]} />
      <Lightformer form="rect" intensity={1.2} color="#ffffff" position={[0, -1, 7]} scale={[6, 0.4, 1]} />
      <Lightformer form="ring" intensity={1.5} color="#ffffff" position={[3, 3, 6]} scale={2.5} />
      <Lightformer form="rect" intensity={0.6} color="#b8b8b8" position={[0, -6, 0]} rotation-x={-Math.PI / 2} scale={[10, 10, 1]} />
      <Lightformer form="rect" intensity={0.8} color="#ffffff" position={[0, 2, -8]} scale={[14, 3, 1]} />
      <Lightformer form="circle" intensity={1.4} color="#ffffff" position={[-4, 4, 5]} scale={3} />
    </Environment>
  )
}

export default function Scene({ mobile }) {
  return (
    <Canvas
      className="webgl"
      shadows={!mobile}
      dpr={mobile ? [1, 1.5] : [1, 1.75]}
      camera={{ position: [0, 0, 9], fov: 32, near: 0.1, far: 60 }}
      gl={{ antialias: true, alpha: true, powerPreference: 'high-performance' }}
      onCreated={({ gl }) => {
        gl.setClearColor(0x000000, 0)
      }}
    >
      <Studio />
      <Lights mobile={mobile} />
      <Watch mobile={mobile} />
    </Canvas>
  )
}
