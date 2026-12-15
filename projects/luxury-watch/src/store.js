// Shared, mutable animation state. Written by ScrollTrigger / input handlers,
// read every frame inside the R3F render loop (no React re-renders involved).
export const store = {
  // Per-section scroll progress (0..1), set by ScrollTrigger.
  sections: { hero: 0, asm: 0, det: 0, craft: 0, show: 0 },
  T: 0, // global "story time": hero 0-1, assembly 1-5, details 5-10, craft 10-12, showcase 12-13
  Ts: 0, // smoothed story time
  A: 0, // assembly progress 0 (exploded) .. 1 (assembled)
  intro: 0, // intro fly-in 0..1 (on load)
  velocity: 0, // scroll velocity (from Lenis)
  mouse: { x: 0, y: 0 },
  mobile: false,
  reducedMotion: false,
}

export const SECTION_WEIGHTS = { hero: 1, asm: 4, det: 5, craft: 2, show: 1 }

export function computeT() {
  const s = store.sections
  return (
    s.hero * SECTION_WEIGHTS.hero +
    s.asm * SECTION_WEIGHTS.asm +
    s.det * SECTION_WEIGHTS.det +
    s.craft * SECTION_WEIGHTS.craft +
    s.show * SECTION_WEIGHTS.show
  )
}

export const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v))
export const lerp = (a, b, t) => a + (b - a) * t
export const easeInOutCubic = (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2)
export const easeOutCubic = (t) => 1 - Math.pow(1 - t, 3)
export const smoothstep = (a, b, v) => {
  const t = clamp((v - a) / (b - a))
  return t * t * (3 - 2 * t)
}

// Map story time to assembly progress (small holds at both ends of the pinned section).
export const assemblyFromT = (T) => clamp((T - 1.12) / 3.62)
