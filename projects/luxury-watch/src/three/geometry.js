import * as THREE from 'three'
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js'

const TAU = Math.PI * 2

/** Lathe a (radius, z) profile around the Z axis (watch normal). */
export function latheZ(points, segments = 128) {
  const g = new THREE.LatheGeometry(points.map(([r, z]) => new THREE.Vector2(r, z)), segments)
  g.rotateX(Math.PI / 2) // lathe axis Y -> Z
  g.computeVertexNormals()
  return g
}

/** Toothed wheel with spoke cut-outs, extruded along Z and centred on z=0. */
export function gearGeometry({
  radius = 0.3,
  teeth = 40,
  toothDepth = 0.03,
  spokes = 5,
  rim = 0.035,
  hub = 0.06,
  spokeWidth = 0.035,
  thickness = 0.025,
  saw = false,
  axle = 0.018,
}) {
  const shape = new THREE.Shape()
  const root = radius - toothDepth
  const step = TAU / teeth
  for (let i = 0; i < teeth; i++) {
    const a = i * step
    const pts = saw
      ? [
          [root, a],
          [radius, a + step * 0.15],
          [radius * 0.985, a + step * 0.3],
          [root, a + step * 0.7],
        ]
      : [
          [root, a],
          [radius, a + step * 0.22],
          [radius, a + step * 0.48],
          [root, a + step * 0.7],
        ]
    pts.forEach(([r, ang], j) => {
      const x = Math.cos(ang) * r
      const y = Math.sin(ang) * r
      if (i === 0 && j === 0) shape.moveTo(x, y)
      else shape.lineTo(x, y)
    })
  }
  shape.closePath()

  const rIn = root - rim
  if (spokes > 0 && rIn > hub + 0.01) {
    for (let s = 0; s < spokes; s++) {
      const a1 = (s / spokes) * TAU
      const a2 = ((s + 1) / spokes) * TAU
      const go = spokeWidth / 2 / rIn
      const gi = spokeWidth / 2 / hub
      const hole = new THREE.Path()
      hole.absarc(0, 0, rIn, a1 + go, a2 - go, false)
      hole.lineTo(Math.cos(a2 - gi) * hub, Math.sin(a2 - gi) * hub)
      hole.absarc(0, 0, hub, a2 - gi, a1 + gi, true)
      hole.closePath()
      shape.holes.push(hole)
    }
  }
  if (axle > 0) {
    const h = new THREE.Path()
    h.absarc(0, 0, axle, 0, TAU, true)
    shape.holes.push(h)
  }
  const g = new THREE.ExtrudeGeometry(shape, {
    depth: thickness,
    bevelEnabled: true,
    bevelThickness: 0.003,
    bevelSize: 0.002,
    bevelSegments: 1,
    curveSegments: 24,
  })
  g.translate(0, 0, -thickness / 2)
  g.computeVertexNormals()
  return g
}

/** Flat extruded shape from a 2D polygon. */
export function extrudePolygon(points, depth, bevel = 0.002) {
  const s = new THREE.Shape()
  points.forEach(([x, y], i) => (i === 0 ? s.moveTo(x, y) : s.lineTo(x, y)))
  s.closePath()
  const g = new THREE.ExtrudeGeometry(s, {
    depth,
    bevelEnabled: bevel > 0,
    bevelThickness: bevel,
    bevelSize: bevel,
    bevelSegments: 2,
    curveSegments: 16,
  })
  g.translate(0, 0, -depth / 2)
  g.computeVertexNormals()
  return g
}

export function handGeometries() {
  const hour = extrudePolygon(
    [
      [-0.028, -0.02],
      [-0.034, 0.27],
      [0, 0.4],
      [0.034, 0.27],
      [0.028, -0.02],
    ],
    0.01,
    0.003
  )
  const minute = extrudePolygon(
    [
      [-0.022, -0.02],
      [-0.026, 0.55],
      [0, 0.66],
      [0.026, 0.55],
      [0.022, -0.02],
    ],
    0.01,
    0.003
  )
  const second = extrudePolygon(
    [
      [-0.006, -0.17],
      [-0.004, 0.74],
      [0.004, 0.74],
      [0.006, -0.17],
    ],
    0.006,
    0.0015
  )
  // Lume inserts for hour & minute hands.
  const hourLume = extrudePolygon(
    [
      [-0.014, 0.08],
      [-0.018, 0.26],
      [0, 0.34],
      [0.018, 0.26],
      [0.014, 0.08],
    ],
    0.004,
    0
  )
  const minuteLume = extrudePolygon(
    [
      [-0.011, 0.12],
      [-0.013, 0.54],
      [0, 0.61],
      [0.013, 0.54],
      [0.011, 0.12],
    ],
    0.004,
    0
  )
  return { hour, minute, second, hourLume, minuteLume }
}

/** Lug: side profile in (Y,Z), extruded along X. */
export function lugGeometry() {
  const s = new THREE.Shape()
  const pts = [
    [0.74, -0.13],
    [1.16, -0.1],
    [1.235, -0.07],
    [1.25, -0.02],
    [1.215, 0.03],
    [1.02, 0.09],
    [0.74, 0.14],
  ]
  pts.forEach(([u, v], i) => (i === 0 ? s.moveTo(u, v) : s.lineTo(u, v)))
  s.closePath()
  const width = 0.13
  const g = new THREE.ExtrudeGeometry(s, {
    depth: width,
    bevelEnabled: true,
    bevelThickness: 0.03,
    bevelSize: 0.022,
    bevelSegments: 4,
    curveSegments: 12,
  })
  g.translate(0, 0, -width / 2)
  // (u, v, w) -> world (Y, Z, X)
  const m = new THREE.Matrix4().set(0, 0, 1, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1)
  g.applyMatrix4(m)
  g.computeVertexNormals()
  return g
}

/** Semi-circular oscillating weight (rotor). */
export function rotorGeometry() {
  const s = new THREE.Shape()
  const R = 0.8
  s.absarc(0, 0, R, Math.PI * 1.02, Math.PI * 1.98, false)
  s.absarc(0, 0, 0.11, -0.05, Math.PI + 0.05, false)
  s.closePath()
  const hole = new THREE.Path()
  hole.absarc(0, -0.42, 0.13, 0, TAU, true)
  const hole2 = new THREE.Path()
  hole2.absarc(-0.42, -0.3, 0.08, 0, TAU, true)
  const hole3 = new THREE.Path()
  hole3.absarc(0.42, -0.3, 0.08, 0, TAU, true)
  s.holes.push(hole, hole2, hole3)
  const g = new THREE.ExtrudeGeometry(s, {
    depth: 0.025,
    bevelEnabled: true,
    bevelThickness: 0.006,
    bevelSize: 0.006,
    bevelSegments: 3,
    curveSegments: 64,
  })
  g.translate(0, 0, -0.0125)
  g.computeVertexNormals()
  return g
}

/** A bridge plate shape (organic, cut-out) for the movement. */
export function bridgeGeometry(points, depth = 0.03) {
  const s = new THREE.Shape()
  s.moveTo(points[0][0], points[0][1])
  for (let i = 1; i < points.length; i++) {
    const [x, y] = points[i]
    const [px, py] = points[i - 1]
    s.quadraticCurveTo(px, py, (px + x) / 2, (py + y) / 2)
    s.lineTo(x, y)
  }
  s.closePath()
  const g = new THREE.ExtrudeGeometry(s, {
    depth,
    bevelEnabled: true,
    bevelThickness: 0.008,
    bevelSize: 0.008,
    bevelSegments: 3,
    curveSegments: 16,
  })
  g.translate(0, 0, -depth / 2)
  g.computeVertexNormals()
  return g
}

/** Flat hairspring as a thin tube following an Archimedean spiral. */
export function hairspringGeometry(r0 = 0.03, r1 = 0.15, turns = 9) {
  const pts = []
  const n = turns * 48
  for (let i = 0; i <= n; i++) {
    const t = i / n
    const a = t * turns * TAU
    const r = r0 + (r1 - r0) * t
    pts.push(new THREE.Vector3(Math.cos(a) * r, Math.sin(a) * r, 0))
  }
  const curve = new THREE.CatmullRomCurve3(pts)
  return new THREE.TubeGeometry(curve, n, 0.0022, 4, false)
}

export function roundedBox(w, h, d, r, seg = 3) {
  return new RoundedBoxGeometry(w, h, d, seg, r)
}
