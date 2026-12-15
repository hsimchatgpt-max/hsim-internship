import React, { useMemo, useRef, useLayoutEffect } from 'react'
import * as THREE from 'three'
import { useFrame } from '@react-three/fiber'
import { store, clamp, easeInOutCubic, assemblyFromT } from '../store'
import { samplePose } from './poses'
import {
  latheZ,
  gearGeometry,
  handGeometries,
  lugGeometry,
  rotorGeometry,
  bridgeGeometry,
  hairspringGeometry,
  roundedBox,
} from './geometry'
import {
  createDialTexture,
  createStripesTexture,
  createCasebackTexture,
  createBrushedTexture,
} from './textures'

const TAU = Math.PI * 2

/* ------------------------------------------------------------------ */
/* Materials                                                           */
/* ------------------------------------------------------------------ */
function useMaterials(mobile) {
  return useMemo(() => {
    const brushedRough = createBrushedTexture()
    const stripes = createStripesTexture(1024)
    const bridgeStripes = createStripesTexture(1024)
    bridgeStripes.repeat.set(0.6, 0.6)
    bridgeStripes.offset.set(0.5, 0.5)
    const rotorTex = createStripesTexture(1024, ['ORVEN', 'CALIBRE O-1  ·  32 JEWELS  ·  ADJUSTED 5 POSITIONS'])
    rotorTex.repeat.set(0.625, 0.625)
    rotorTex.offset.set(0.5, 0.5)

    const Physical = THREE.MeshPhysicalMaterial
    const m = {
      polished: new Physical({ color: '#e4e4e4', metalness: 1, roughness: 0.1, clearcoat: 0.3 }),
      brushed: new Physical({
        color: '#c8c8c8',
        metalness: 1,
        roughness: 0.42,
        roughnessMap: brushedRough,
        anisotropy: mobile ? 0 : 0.7,
      }),
      dark: new THREE.MeshStandardMaterial({ color: '#2b2b2b', metalness: 1, roughness: 0.28 }),
      gear: new THREE.MeshStandardMaterial({ color: '#b5b5b5', metalness: 1, roughness: 0.2 }),
      gearDark: new THREE.MeshStandardMaterial({ color: '#6c6c6c', metalness: 1, roughness: 0.26 }),
      plate: new THREE.MeshStandardMaterial({ color: '#cfcfcf', metalness: 1, roughness: 0.3, map: stripes }),
      bridge: new THREE.MeshStandardMaterial({ color: '#d8d8d8', metalness: 1, roughness: 0.26, map: bridgeStripes }),
      rotor: new THREE.MeshStandardMaterial({ color: '#dcdcdc', metalness: 1, roughness: 0.22, map: rotorTex }),
      jewel: new Physical({ color: '#0d0d0d', metalness: 0.2, roughness: 0.05, clearcoat: 1 }),
      lume: new THREE.MeshStandardMaterial({ color: '#F5F3EF', roughness: 0.55, metalness: 0, emissive: '#F5F3EF', emissiveIntensity: 0.08 }),
      engraved: new THREE.MeshStandardMaterial({ color: '#1a1a1a', roughness: 0.6, metalness: 0.4 }),
      dial: new Physical({ map: createDialTexture(mobile ? 1024 : 2048), color: '#5e5e5e', metalness: 0.4, roughness: 0.4, clearcoat: 0.5, clearcoatRoughness: 0.1 }),
      dialEdge: new THREE.MeshStandardMaterial({ color: '#111', metalness: 0.6, roughness: 0.4 }),
      caseback: new THREE.MeshStandardMaterial({ map: createCasebackTexture(1024), metalness: 1, roughness: 0.3, transparent: true }),
      crystal: new Physical({
        color: '#ffffff',
        metalness: 0,
        roughness: 0,
        transparent: true,
        opacity: 0.16,
        clearcoat: 1,
        clearcoatRoughness: 0,
        envMapIntensity: 2.2,
        depthWrite: false,
        side: THREE.DoubleSide,
      }),
    }
    m.caseback.polygonOffset = true
    m.caseback.polygonOffsetFactor = -2
    return m
  }, [mobile])
}

/* ------------------------------------------------------------------ */
/* Assembly primitive                                                  */
/* ------------------------------------------------------------------ */
/**
 * A component of the watch. `position`/`rotation` are its assembled
 * placement; `delta`/`drot` the exploded offset. `win` is the window of
 * global assembly progress over which this part travels home.
 */
function Part({
  win,
  position = [0, 0, 0],
  rotation = [0, 0, 0],
  delta = [0, 0, 0],
  drot = [0, 0, 0],
  spin = 0,
  spinAxis = 2,
  float = 1,
  children,
}) {
  const ref = useRef()
  const seed = useMemo(() => Math.random() * TAU, [])
  useFrame(({ clock }) => {
    const g = ref.current
    if (!g) return
    const p = clamp((store.A - win[0]) / (win[1] - win[0]))
    const e = easeInOutCubic(p)
    const k = 1 - e
    const ex = store.explode * k
    const t = clock.elapsedTime
    const f = k * float * 0.05
    // Slight overshoot-free "settle": the last 12% travels mostly along the explode axis.
    g.position.set(
      position[0] + delta[0] * ex + Math.sin(t * 0.5 + seed) * f,
      position[1] + delta[1] * ex + Math.cos(t * 0.43 + seed) * f,
      position[2] + delta[2] * ex + Math.sin(t * 0.37 + seed * 1.3) * f
    )
    const s = spin * TAU * k
    g.rotation.set(
      rotation[0] + drot[0] * k + (spinAxis === 0 ? s : 0) + Math.sin(t * 0.3 + seed) * f * 0.6,
      rotation[1] + drot[1] * k + (spinAxis === 1 ? s : 0) + Math.cos(t * 0.27 + seed) * f * 0.6,
      rotation[2] + drot[2] * k + (spinAxis === 2 ? s : 0)
    )
  })
  return <group ref={ref}>{children}</group>
}

/** Continuous rotation around local Z (gear trains, rotor, balance). */
function Spinner({ speed = 0, oscillate = 0, freq = 3, rotor = false, children, ...rest }) {
  const ref = useRef()
  useFrame(({ clock }, dt) => {
    if (!ref.current) return
    const t = clock.elapsedTime
    if (oscillate) ref.current.rotation.z = Math.sin(t * TAU * freq * 0.5) * oscillate
    else if (rotor) ref.current.rotation.z += dt * speed + store.velocity * 0.0015
    else ref.current.rotation.z += dt * speed
  })
  return (
    <group ref={ref} {...rest}>
      {children}
    </group>
  )
}

/* ------------------------------------------------------------------ */
/* Sub-assemblies                                                      */
/* ------------------------------------------------------------------ */
function Case({ m }) {
  const geo = useMemo(
    () => ({
      middle: latheZ([
        [0.86, -0.2],
        [0.93, -0.2],
        [0.99, -0.15],
        [1.025, -0.05],
        [1.025, 0.06],
        [0.995, 0.15],
        [0.95, 0.18],
        [0.86, 0.18],
        [0.86, -0.2],
      ]),
      lug: lugGeometry(),
      flank: latheZ([
        [1.026, -0.012],
        [1.03, 0],
        [1.026, 0.012],
      ]),
    }),
    []
  )
  const lugs = (
    <>
      <mesh geometry={geo.lug} material={m.brushed} position={[-0.585, 0, 0]} />
      <mesh geometry={geo.lug} material={m.brushed} position={[0.585, 0, 0]} />
    </>
  )
  return (
    <group>
      <mesh geometry={geo.middle} material={m.brushed} />
      <mesh geometry={geo.flank} material={m.polished} />
      {lugs}
      <group rotation={[0, 0, Math.PI]}>{lugs}</group>
    </group>
  )
}

function Bezel({ m }) {
  const geo = useMemo(
    () =>
      latheZ([
        [0.84, 0.17],
        [0.985, 0.165],
        [1.005, 0.19],
        [0.99, 0.235],
        [0.94, 0.268],
        [0.855, 0.268],
        [0.84, 0.25],
        [0.84, 0.17],
      ]),
    []
  )
  const ticks = useRef()
  useLayoutEffect(() => {
    const d = new THREE.Object3D()
    for (let i = 0; i < 60; i++) {
      const a = (i / 60) * TAU
      const r = 0.9
      d.position.set(Math.cos(a) * r, Math.sin(a) * r, 0.269)
      d.rotation.set(0, 0, a)
      d.scale.set(i % 5 === 0 ? 1.8 : 1, 1, 1)
      d.updateMatrix()
      ticks.current.setMatrixAt(i, d.matrix)
    }
    ticks.current.instanceMatrix.needsUpdate = true
  }, [])
  return (
    <group>
      <mesh geometry={geo} material={m.polished} />
      <instancedMesh ref={ticks} args={[null, null, 60]} material={m.engraved}>
        <boxGeometry args={[0.035, 0.006, 0.002]} />
      </instancedMesh>
    </group>
  )
}

function Dial({ m }) {
  const indices = useMemo(() => {
    const arr = []
    for (let i = 0; i < 12; i++) {
      if (i === 3) continue
      const a = Math.PI / 2 - (i / 12) * TAU
      const r = 0.655
      const offsets = i === 0 ? [-0.03, 0.03] : [0]
      offsets.forEach((o) => {
        const tx = Math.cos(a - Math.PI / 2) * o
        const ty = Math.sin(a - Math.PI / 2) * o
        arr.push({ pos: [Math.cos(a) * r + tx, Math.sin(a) * r + ty, 0], rot: a - Math.PI / 2, long: i % 3 === 0 })
      })
    }
    return arr
  }, [])
  return (
    <group>
      <mesh material={m.dial} position={[0, 0, 0.0061]}>
        <circleGeometry args={[0.85, 128]} />
      </mesh>
      <mesh material={m.dialEdge} rotation={[Math.PI / 2, 0, 0]}>
        <cylinderGeometry args={[0.85, 0.85, 0.012, 96, 1, true]} />
      </mesh>
      {indices.map((d, i) => (
        <group key={i} position={d.pos} rotation={[0, 0, d.rot]}>
          <mesh material={m.polished} position={[0, 0, 0.018]}>
            <boxGeometry args={[0.042, d.long ? 0.16 : 0.13, 0.022]} />
          </mesh>
          <mesh material={m.lume} position={[0, -0.005, 0.03]}>
            <boxGeometry args={[0.016, d.long ? 0.11 : 0.085, 0.003]} />
          </mesh>
        </group>
      ))}
    </group>
  )
}

function Hand({ kind, geo, m, z }) {
  const ref = useRef()
  useFrame(() => {
    if (!ref.current) return
    if (kind === 'second') {
      const now = new Date()
      const s = now.getSeconds() + now.getMilliseconds() / 1000
      ref.current.rotation.z = -(s / 60) * TAU
    }
  })
  const base = kind === 'hour' ? -((10 + 10 / 60) / 12) * TAU : kind === 'minute' ? -(10 / 60) * TAU : 0
  return (
    <group ref={ref} rotation={[0, 0, base]} position={[0, 0, z]}>
      <mesh geometry={geo[kind]} material={m.polished} />
      {kind !== 'second' && <mesh geometry={geo[kind + 'Lume']} material={m.lume} position={[0, 0, 0.005]} />}
      {kind === 'second' && (
        <mesh material={m.polished} position={[0, -0.13, 0]} rotation={[Math.PI / 2, 0, 0]}>
          <cylinderGeometry args={[0.026, 0.026, 0.006, 32]} />
        </mesh>
      )}
      <mesh material={m.polished} rotation={[Math.PI / 2, 0, 0]}>
        <cylinderGeometry args={[kind === 'hour' ? 0.05 : kind === 'minute' ? 0.038 : 0.022, kind === 'hour' ? 0.05 : kind === 'minute' ? 0.038 : 0.022, 0.012, 32]} />
      </mesh>
    </group>
  )
}

function Crystal({ m, z = 0, radius = 0.85 }) {
  return (
    <mesh material={m.crystal} position={[0, 0, z]} rotation={[Math.PI / 2, 0, 0]} renderOrder={10}>
      <cylinderGeometry args={[radius, radius, 0.035, 96]} />
    </mesh>
  )
}

function Crown({ m }) {
  const knurl = useRef()
  useLayoutEffect(() => {
    const d = new THREE.Object3D()
    for (let i = 0; i < 36; i++) {
      const a = (i / 36) * TAU
      d.position.set(0, Math.cos(a) * 0.125, Math.sin(a) * 0.125)
      d.rotation.set(a, 0, 0)
      d.updateMatrix()
      knurl.current.setMatrixAt(i, d.matrix)
    }
    knurl.current.instanceMatrix.needsUpdate = true
  }, [])
  return (
    <group>
      <mesh material={m.polished} position={[-0.04, 0, 0]} rotation={[0, 0, Math.PI / 2]}>
        <cylinderGeometry args={[0.05, 0.05, 0.1, 24]} />
      </mesh>
      <group position={[0.08, 0, 0]}>
        <mesh material={m.brushed} rotation={[0, 0, Math.PI / 2]}>
          <cylinderGeometry args={[0.122, 0.122, 0.15, 48]} />
        </mesh>
        <instancedMesh ref={knurl} args={[null, null, 36]} material={m.polished}>
          <boxGeometry args={[0.13, 0.012, 0.014]} />
        </instancedMesh>
        <mesh material={m.polished} position={[0.078, 0, 0]} rotation={[0, 0, Math.PI / 2]}>
          <cylinderGeometry args={[0.1, 0.11, 0.012, 48]} />
        </mesh>
        <mesh material={m.engraved} position={[0.0845, 0, 0]} rotation={[0, Math.PI / 2, 0]}>
          <ringGeometry args={[0.04, 0.052, 32]} />
        </mesh>
      </group>
    </group>
  )
}

function Screw({ m, r = 0.028 }) {
  return (
    <group>
      <mesh material={m.polished} rotation={[Math.PI / 2, 0, 0]}>
        <cylinderGeometry args={[r, r * 0.92, 0.018, 24]} />
      </mesh>
      <mesh material={m.engraved} position={[0, 0, -0.0095]}>
        <boxGeometry args={[r * 2.05, r * 0.22, 0.004]} />
      </mesh>
    </group>
  )
}

function Jewel({ m, r = 0.018, z = 0 }) {
  return (
    <mesh material={m.jewel} position={[0, 0, z]} rotation={[Math.PI / 2, 0, 0]}>
      <cylinderGeometry args={[r, r, 0.012, 16]} />
    </mesh>
  )
}

/* ------------------------------------------------------------------ */
/* Watch                                                               */
/* ------------------------------------------------------------------ */
export default function Watch({ mobile }) {
  const m = useMaterials(mobile)
  const root = useRef()
  const tilt = useRef({ x: 0, y: 0 })

  const geo = useMemo(() => {
    const hands = handGeometries()
    return {
      hands,
      barrel: gearGeometry({ radius: 0.3, teeth: 72, toothDepth: 0.022, spokes: 0, thickness: 0.06, axle: 0.03 }),
      center: gearGeometry({ radius: 0.24, teeth: 64, toothDepth: 0.018, spokes: 4, hub: 0.05 }),
      third: gearGeometry({ radius: 0.19, teeth: 56, toothDepth: 0.016, spokes: 5, hub: 0.04, rim: 0.03 }),
      fourth: gearGeometry({ radius: 0.17, teeth: 52, toothDepth: 0.014, spokes: 5, hub: 0.035, rim: 0.026 }),
      escape: gearGeometry({ radius: 0.11, teeth: 20, toothDepth: 0.03, spokes: 4, hub: 0.03, rim: 0.018, saw: true, spokeWidth: 0.02 }),
      pinion: gearGeometry({ radius: 0.055, teeth: 10, toothDepth: 0.015, spokes: 0, thickness: 0.05, axle: 0.012 }),
      balanceRim: gearGeometry({ radius: 0.24, teeth: 120, toothDepth: 0.002, spokes: 3, hub: 0.03, rim: 0.035, spokeWidth: 0.025, thickness: 0.03 }),
      hairspring: hairspringGeometry(0.035, 0.17, 10),
      rotor: rotorGeometry(),
      cock: bridgeGeometry([
        [-0.82, -0.36],
        [-0.8, -0.62],
        [-0.42, -0.42],
        [-0.3, -0.28],
        [-0.42, -0.2],
        [-0.6, -0.3],
      ]),
      barrelBridge: bridgeGeometry([
        [-0.78, 0.28],
        [-0.62, 0.64],
        [-0.3, 0.6],
        [-0.12, 0.36],
        [-0.26, 0.16],
        [-0.56, 0.12],
      ]),
      trainBridge: bridgeGeometry([
        [0.1, 0.62],
        [0.6, 0.5],
        [0.72, 0.1],
        [0.6, -0.3],
        [0.5, -0.32],
        [0.52, 0.2],
        [0.3, 0.42],
      ]),
      casebackRing: latheZ([
        [0.56, -0.19],
        [0.962, -0.19],
        [0.975, -0.215],
        [0.945, -0.258],
        [0.56, -0.262],
        [0.56, -0.19],
      ]),
      linkCenter: roundedBox(0.34, 0.25, 0.085, 0.03),
      linkOuter: roundedBox(0.27, 0.275, 0.075, 0.028),
    }
  }, [])

  // Bracelet layout: links follow an arc curving back toward the wrist.
  const links = useMemo(() => {
    const n = mobile ? 6 : 8
    const R = 1.9
    const pitch = 0.285
    const y0 = 1.17
    const z0 = -0.045
    const arr = []
    for (let k = 0; k < n; k++) {
      const th = (k * pitch) / R
      arr.push({
        k,
        pos: [0, y0 + R * Math.sin(th), z0 - R * (1 - Math.cos(th))],
        rot: [-th, 0, 0],
        delta: [0, 0.5 + k * 0.2, 0.3 + (k % 2 ? 0.2 : -0.12)],
        drot: [(k % 2 ? 0.7 : -0.5) + k * 0.12, (k % 2 ? 0.4 : -0.3), (k % 2 ? 0.25 : -0.2)],
        win: [0.77 + k * 0.022, 0.77 + k * 0.022 + 0.09],
      })
    }
    return arr
  }, [mobile])

  useLayoutEffect(() => {
    root.current.traverse((o) => {
      if (o.isMesh || o.isInstancedMesh) {
        const isGlass = o.material === m.crystal
        o.castShadow = !mobile && !isGlass
        o.receiveShadow = !mobile && !isGlass
      }
    })
  }, [m, mobile])

  // Root rig: smooth story time -> pose + assembly progress.
  useFrame(({ clock, viewport }, dt) => {
    const d = Math.min(dt, 0.1)
    const target = store.T
    store.Ts += (target - store.Ts) * (1 - Math.exp(-d * (store.reducedMotion ? 30 : 6)))
    const T = store.Ts
    store.A = assemblyFromT(T)
    const portrait = viewport.aspect < 1
    store.explode = (portrait ? 0.78 : 1) * (1 + (1 - store.intro) * 1.6)

    const p = samplePose(T)
    const t = clock.elapsedTime
    const fit = portrait ? Math.max(0.5, viewport.aspect * 1.05) : Math.min(1.08, Math.max(0.82, viewport.aspect / 1.6))
    const g = root.current

    tilt.current.x += (store.mouse.y * 0.1 - tilt.current.x) * (1 - Math.exp(-d * 3))
    tilt.current.y += (store.mouse.x * 0.16 - tilt.current.y) * (1 - Math.exp(-d * 3))

    const idle = p.idle
    g.position.set(
      portrait ? 0 : p.x * Math.min(1.1, viewport.aspect / 1.6),
      p.y + (portrait ? p.my : 0) + Math.sin(t * 0.6) * 0.04 * idle,
      0
    )
    g.rotation.set(
      p.rx + tilt.current.x + Math.sin(t * 0.25) * 0.04 * idle,
      p.ry + tilt.current.y + Math.sin(t * 0.18) * 0.12 * idle + Math.sin(t * 0.35) * 0.5 * p.spin,
      p.rz
    )
    const introScale = 0.7 + 0.3 * store.intro
    g.scale.setScalar(p.s * fit * introScale)
    store.env = p.env
  })

  const hz = { hour: 0.1, minute: 0.114, second: 0.128 }

  return (
    <group ref={root}>
      {/* ---------------- CASE (anchor of the exploded view) ---------------- */}
      <Part win={[0.24, 0.44]} delta={[0, 0, 0.25]} drot={[0, 0, 0.0]} float={0.6}>
        <Case m={m} />
      </Part>

      {/* ---------------- MOVEMENT ---------------- */}
      <Part win={[0.0, 0.16]} position={[0, 0, -0.035]} delta={[0, 0, -1.35]} drot={[0.25, -0.2, 0.3]}>
        <mesh
          material={[m.brushed, m.plate, m.plate]}
          rotation={[Math.PI / 2, 0, 0]}
        >
          <cylinderGeometry args={[0.83, 0.83, 0.05, 96]} />
        </mesh>
      </Part>

      <Part win={[0.04, 0.2]} position={[-0.34, 0.33, -0.095]} delta={[-0.7, 0.55, -2.2]} drot={[0.4, 0.3, 0]} spin={0.5}>
        <Spinner speed={0.08}>
          <mesh geometry={geo.barrel} material={m.gear} />
          <mesh material={m.gearDark} position={[0, 0, -0.031]} rotation={[Math.PI / 2, 0, 0]}>
            <cylinderGeometry args={[0.24, 0.24, 0.004, 64]} />
          </mesh>
        </Spinner>
      </Part>

      <Part win={[0.07, 0.23]} position={[0, 0, -0.1]} delta={[0.1, 0.1, -2.6]} drot={[-0.3, 0.4, 0]} spin={-0.6}>
        <Spinner speed={-0.12}>
          <mesh geometry={geo.center} material={m.gear} />
          <mesh geometry={geo.pinion} material={m.polished} />
          <Jewel m={m} z={-0.03} />
        </Spinner>
      </Part>

      <Part win={[0.1, 0.26]} position={[0.36, 0.3, -0.085]} delta={[0.85, 0.6, -2.1]} drot={[0.3, -0.4, 0]} spin={0.7}>
        <Spinner speed={0.35}>
          <mesh geometry={geo.third} material={m.gear} />
          <mesh geometry={geo.pinion} material={m.polished} scale={0.8} />
        </Spinner>
      </Part>

      <Part win={[0.13, 0.29]} position={[0.4, -0.16, -0.1]} delta={[0.95, -0.35, -2.5]} drot={[-0.4, 0.2, 0]} spin={-0.7}>
        <Spinner speed={-0.9}>
          <mesh geometry={geo.fourth} material={m.gear} />
          <mesh geometry={geo.pinion} material={m.polished} scale={0.7} />
        </Spinner>
      </Part>

      <Part win={[0.16, 0.32]} position={[0.12, -0.44, -0.085]} delta={[0.35, -1.0, -2.2]} drot={[0.5, 0.3, 0]} spin={1}>
        <Spinner speed={2.4}>
          <mesh geometry={geo.escape} material={m.polished} />
          <mesh geometry={geo.pinion} material={m.polished} scale={0.55} />
        </Spinner>
      </Part>

      <Part win={[0.19, 0.35]} position={[-0.36, -0.32, -0.1]} delta={[-0.85, -0.8, -2.8]} drot={[-0.5, -0.4, 0]} spin={0.8}>
        <Spinner oscillate={1.4} freq={3}>
          <mesh geometry={geo.balanceRim} material={m.polished} />
          {[0, 1, 2, 3, 4, 5, 6, 7].map((i) => (
            <mesh key={i} material={m.polished} position={[Math.cos((i / 8) * TAU) * 0.235, Math.sin((i / 8) * TAU) * 0.235, 0]} rotation={[Math.PI / 2, 0, 0]}>
              <cylinderGeometry args={[0.014, 0.014, 0.04, 12]} />
            </mesh>
          ))}
        </Spinner>
        <mesh geometry={geo.hairspring} material={m.gearDark} position={[0, 0, -0.025]} />
      </Part>

      <Part win={[0.24, 0.38]} position={[0, 0, -0.135]} delta={[-0.9, -0.9, -3.3]} drot={[0.3, 0.5, 0.2]}>
        <mesh geometry={geo.cock} material={m.bridge} />
        <group position={[-0.36, -0.32, -0.02]}>
          <Jewel m={m} r={0.028} />
        </group>
        <group position={[-0.7, -0.5, -0.02]}>
          <Screw m={m} r={0.024} />
        </group>
      </Part>

      <Part win={[0.22, 0.36]} position={[0, 0, -0.14]} delta={[-0.8, 0.9, -3.0]} drot={[-0.3, 0.3, -0.2]}>
        <mesh geometry={geo.barrelBridge} material={m.bridge} />
        {[
          [-0.6, 0.5],
          [-0.3, 0.32],
        ].map(([x, y], i) => (
          <group key={i} position={[x, y, -0.022]}>
            <Screw m={m} r={0.026} />
          </group>
        ))}
      </Part>

      <Part win={[0.27, 0.41]} position={[0, 0, -0.145]} delta={[1.1, 0.5, -3.4]} drot={[0.3, -0.5, 0.2]}>
        <mesh geometry={geo.trainBridge} material={m.bridge} />
        {[
          [0.36, 0.3],
          [0.6, -0.16],
        ].map(([x, y], i) => (
          <group key={i} position={[x, y, -0.02]}>
            <Jewel m={m} r={0.022} />
          </group>
        ))}
        <group position={[0.62, 0.32, -0.022]}>
          <Screw m={m} r={0.024} />
        </group>
      </Part>

      <Part win={[0.3, 0.46]} position={[0, 0, -0.172]} delta={[0, -0.2, -4.0]} drot={[0.2, -0.3, 0]} spin={-0.4}>
        <Spinner speed={0.25} rotor>
          <mesh geometry={geo.rotor} material={m.rotor} rotation={[0, Math.PI, 0]} />
          <mesh material={m.polished} rotation={[Math.PI / 2, 0, 0]}>
            <cylinderGeometry args={[0.09, 0.09, 0.04, 32]} />
          </mesh>
          <Jewel m={m} r={0.03} z={-0.022} />
        </Spinner>
      </Part>

      {/* ---------------- DIAL & HANDS ---------------- */}
      <Part win={[0.36, 0.5]} position={[0, 0, 0.065]} delta={[0, 0, 1.3]} drot={[0, 0, 0.6]}>
        <Dial m={m} />
      </Part>
      <Part win={[0.45, 0.57]} delta={[0, 0, 1.85]} drot={[0, 0, 0]} spin={-1}>
        <Hand kind="hour" geo={geo.hands} m={m} z={hz.hour} />
      </Part>
      <Part win={[0.48, 0.6]} delta={[0, 0, 2.15]} spin={-1.5}>
        <Hand kind="minute" geo={geo.hands} m={m} z={hz.minute} />
      </Part>
      <Part win={[0.51, 0.63]} delta={[0, 0, 2.45]}>
        <Hand kind="second" geo={geo.hands} m={m} z={hz.second} />
        <mesh material={m.polished} position={[0, 0, 0.138]} rotation={[Math.PI / 2, 0, 0]}>
          <cylinderGeometry args={[0.014, 0.014, 0.012, 24]} />
        </mesh>
      </Part>

      {/* ---------------- BEZEL & CRYSTAL ---------------- */}
      <Part win={[0.6, 0.72]} delta={[0, 0, 2.9]} drot={[0.2, -0.25, 0]} spin={0.25}>
        <Bezel m={m} />
      </Part>
      <Part win={[0.56, 0.7]} delta={[0, 0, 3.55]} drot={[0.35, 0.3, 0]}>
        <Crystal m={m} z={0.215} />
      </Part>

      {/* ---------------- CASEBACK & SCREWS ---------------- */}
      <Part win={[0.64, 0.76]} delta={[0, 0, -4.7]} drot={[-0.3, 0.35, 0]} spin={0.3}>
        <mesh geometry={geo.casebackRing} material={m.brushed} />
        <mesh material={m.caseback} position={[0, 0, -0.2625]} rotation={[0, Math.PI, 0]}>
          <ringGeometry args={[0.58, 0.935, 128]} />
        </mesh>
        <Crystal m={m} z={-0.235} radius={0.57} />
      </Part>
      {[0, 1, 2, 3, 4, 5].map((i) => {
        const a = (i / 6) * TAU + TAU / 12
        const r = 0.885
        return (
          <Part
            key={i}
            win={[0.7 + i * 0.012, 0.8 + i * 0.012]}
            position={[Math.cos(a) * r, Math.sin(a) * r, -0.268]}
            delta={[Math.cos(a) * 0.5, Math.sin(a) * 0.5, -5.3]}
            spin={4}
            float={0.4}
          >
            <group rotation={[Math.PI, 0, 0]}>
              <Screw m={m} r={0.03} />
            </group>
          </Part>
        )
      })}

      {/* ---------------- CROWN ---------------- */}
      <Part win={[0.72, 0.84]} position={[1.07, 0, 0]} delta={[1.6, 0.1, 0.1]} spin={3} spinAxis={0}>
        <Crown m={m} />
      </Part>

      {/* ---------------- BRACELET ---------------- */}
      {[0, 1].map((side) => (
        <group key={side} rotation={[0, 0, side ? Math.PI : 0]}>
          {links.map((l) => (
            <Part key={l.k} win={l.win} position={l.pos} rotation={l.rot} delta={l.delta} drot={l.drot} float={0.8}>
              <mesh geometry={geo.linkCenter} material={m.polished} />
              <mesh geometry={geo.linkOuter} material={m.brushed} position={[-0.315, 0, -0.004]} />
              <mesh geometry={geo.linkOuter} material={m.brushed} position={[0.315, 0, -0.004]} />
            </Part>
          ))}
        </group>
      ))}
    </group>
  )
}
