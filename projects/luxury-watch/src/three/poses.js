import { clamp, easeInOutCubic, lerp } from '../store'

// A "pose" is where the whole watch sits on screen for a given story time T.
// x/y: position, rx/ry/rz: rotation, s: scale, env: light level,
// spin: showcase turntable amount, idle: hero drift amount, my: extra y offset on portrait screens.
const P = (x, y, rx, ry, rz, s, env, extra = {}) => ({
  x, y, rx, ry, rz, s, env, spin: 0, idle: 0, my: 0, ...extra,
})

const PI = Math.PI

const hero = P(0.85, 0.32, -0.34, 0.98, 0.14, 0.56, 0.42, { idle: 1, my: 0.25 })
const asmStart = P(0, 0.02, -0.3, 0.88, 0.1, 0.62, 0.55, { idle: 0.25 })
const asmMid = P(0, 0, -0.24, 0.52, 0.05, 0.78, 0.82)
const assembled = P(0, 0, -0.2, 0.2, 0.0, 0.98, 1.0)

const details = [
  P(1.55, 0, 0.12, PI - 0.42, 0.18, 1.45, 1.0, { my: 0.62 }), // movement (back)
  P(-1.45, -0.05, -0.06, 0.14, -0.06, 1.85, 1.05, { my: 0.62 }), // dial
  P(1.55, 0.05, -0.9, 0.5, 0.32, 1.35, 1.15, { my: 0.62 }), // crystal
  P(-1.5, 0, 0.06, -1.22, 0.0, 1.5, 1.05, { my: 0.62 }), // case profile, crown
  P(1.35, -0.15, 0.95, 0.6, -0.42, 0.9, 1.0, { my: 0.5 }), // bracelet
]

const craft = P(2.55, -0.2, 0.1, PI + 0.28, 0.42, 2.7, 0.78, { my: 0.7 })
const showcase = P(0, 0.42, -0.32, 0, 0, 0.82, 1.2, { spin: 1, my: 0.15 })

const HOLD = 0.24
export const KEYS = [
  [0, hero],
  [1.0, asmStart],
  [1.15, asmStart],
  [3.0, asmMid],
  [4.75, assembled],
  [5.2, assembled],
  ...details.flatMap((p, i) => [
    [6 + i - HOLD, p],
    [6 + i + HOLD, p],
  ]),
  [11.0, craft],
  [12.0, craft],
  [12.85, showcase],
  [14, showcase],
]

const out = { x: 0, y: 0, rx: 0, ry: 0, rz: 0, s: 1, env: 1, spin: 0, idle: 0, my: 0 }
const FIELDS = Object.keys(out)

export function samplePose(T) {
  let i = 0
  while (i < KEYS.length - 2 && T > KEYS[i + 1][0]) i++
  const [ta, a] = KEYS[i]
  const [tb, b] = KEYS[i + 1]
  const t = easeInOutCubic(clamp((T - ta) / (tb - ta || 1)))
  for (const f of FIELDS) out[f] = lerp(a[f], b[f], t)
  return out
}
