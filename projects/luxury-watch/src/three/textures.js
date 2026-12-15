import * as THREE from 'three'

const TAU = Math.PI * 2
const SERIF = "'Cormorant Garamond', 'Times New Roman', serif"
const SANS = "'Inter', 'Helvetica Neue', Arial, sans-serif"

function makeCanvas(size) {
  const c = document.createElement('canvas')
  c.width = c.height = size
  return c
}

function finish(canvas, { srgb = true, aniso = 8 } = {}) {
  const t = new THREE.CanvasTexture(canvas)
  if (srgb) t.colorSpace = THREE.SRGBColorSpace
  t.anisotropy = aniso
  t.needsUpdate = true
  return t
}

function textOnArc(ctx, text, cx, cy, radius, startAngle, spacing, inward = false) {
  ctx.save()
  let a = startAngle
  for (const ch of text) {
    const w = ctx.measureText(ch).width
    const da = (w + spacing) / radius
    ctx.save()
    ctx.translate(cx + Math.cos(a + da / 2) * radius, cy + Math.sin(a + da / 2) * radius)
    ctx.rotate(a + da / 2 + (inward ? -Math.PI / 2 : Math.PI / 2))
    ctx.fillText(ch, 0, 0)
    ctx.restore()
    a += da
  }
  ctx.restore()
}

/** Black sunburst dial with minute track, signature and date window. */
export function drawDial(canvas, size) {
  const ctx = canvas.getContext('2d')
  const c = size / 2
  ctx.clearRect(0, 0, size, size)

  // Base
  const base = ctx.createRadialGradient(c, c * 0.9, 0, c, c, c)
  base.addColorStop(0, '#191919')
  base.addColorStop(0.7, '#0e0e0e')
  base.addColorStop(1, '#070707')
  ctx.fillStyle = base
  ctx.fillRect(0, 0, size, size)

  // Sunburst: thousands of radial hairlines with varying tone
  ctx.save()
  ctx.translate(c, c)
  for (let i = 0; i < 1800; i++) {
    const a = (i / 1800) * TAU
    const v = 0.5 + 0.5 * Math.cos(a * 2)
    const g = Math.floor(14 + v * 26 + Math.random() * 10)
    ctx.strokeStyle = `rgba(${g},${g},${g},0.55)`
    ctx.lineWidth = 1.2
    ctx.beginPath()
    ctx.moveTo(Math.cos(a) * c * 0.02, Math.sin(a) * c * 0.02)
    ctx.lineTo(Math.cos(a) * c, Math.sin(a) * c)
    ctx.stroke()
  }
  ctx.restore()

  // Inner guilloché rings
  ctx.save()
  ctx.translate(c, c)
  ctx.strokeStyle = 'rgba(255,255,255,0.05)'
  for (let r = c * 0.06; r < c * 0.5; r += c * 0.012) {
    ctx.lineWidth = 1
    ctx.beginPath()
    ctx.arc(0, 0, r, 0, TAU)
    ctx.stroke()
  }
  ctx.restore()

  // Minute track
  ctx.save()
  ctx.translate(c, c)
  for (let i = 0; i < 300; i++) {
    const a = (i / 300) * TAU - Math.PI / 2
    const major = i % 25 === 0
    const mid = i % 5 === 0
    const r0 = major ? c * 0.885 : mid ? c * 0.905 : c * 0.93
    const r1 = c * 0.955
    ctx.strokeStyle = major ? '#F5F3EF' : mid ? 'rgba(245,243,239,0.85)' : 'rgba(245,243,239,0.35)'
    ctx.lineWidth = major ? 6 : mid ? 3.2 : 1.4
    ctx.beginPath()
    ctx.moveTo(Math.cos(a) * r0, Math.sin(a) * r0)
    ctx.lineTo(Math.cos(a) * r1, Math.sin(a) * r1)
    ctx.stroke()
  }
  ctx.strokeStyle = 'rgba(245,243,239,0.35)'
  ctx.lineWidth = 1.5
  ctx.beginPath()
  ctx.arc(0, 0, c * 0.958, 0, TAU)
  ctx.stroke()
  ctx.beginPath()
  ctx.arc(0, 0, c * 0.875, 0, TAU)
  ctx.stroke()

  // Small minute numerals
  ctx.fillStyle = 'rgba(245,243,239,0.7)'
  ctx.font = `400 ${size * 0.022}px ${SANS}`
  ctx.textAlign = 'center'
  ctx.textBaseline = 'middle'
  for (let i = 1; i <= 12; i++) {
    if (i === 3) continue
    const a = (i / 12) * TAU - Math.PI / 2
    const r = c * 0.985
    ctx.save()
    ctx.translate(Math.cos(a) * r, Math.sin(a) * r)
    ctx.fillText(String(i * 5).padStart(2, '0'), 0, 0)
    ctx.restore()
  }
  ctx.restore()

  // Signature
  ctx.fillStyle = '#F5F3EF'
  ctx.textAlign = 'center'
  ctx.textBaseline = 'middle'
  ctx.font = `400 ${size * 0.075}px ${SERIF}`
  ctx.save()
  ctx.translate(c, c - c * 0.4)
  spaced(ctx, 'ORVEN', 0, 0, size * 0.018)
  ctx.restore()
  ctx.font = `300 ${size * 0.019}px ${SANS}`
  ctx.fillStyle = 'rgba(245,243,239,0.65)'
  spaced(ctx, 'GENÈVE', c, c - c * 0.3, size * 0.008)

  ctx.font = `400 ${size * 0.022}px ${SANS}`
  ctx.fillStyle = 'rgba(245,243,239,0.85)'
  spaced(ctx, 'AUTOMATIC', c, c + c * 0.32, size * 0.009)
  ctx.font = `italic 300 ${size * 0.03}px ${SERIF}`
  ctx.fillStyle = 'rgba(245,243,239,0.6)'
  ctx.fillText('Chronomètre', c, c + c * 0.4)

  // Date window at 3 o'clock
  const dw = size * 0.075
  const dh = size * 0.06
  const dx = c + c * 0.62
  ctx.fillStyle = '#2a2a2a'
  ctx.fillRect(dx - dw / 2 - 4, c - dh / 2 - 4, dw + 8, dh + 8)
  ctx.fillStyle = '#F5F3EF'
  ctx.fillRect(dx - dw / 2, c - dh / 2, dw, dh)
  ctx.fillStyle = '#111'
  ctx.font = `500 ${size * 0.04}px ${SANS}`
  ctx.fillText(String(new Date().getDate()), dx, c + size * 0.002)
}

function spaced(ctx, text, x, y, spacing) {
  const widths = [...text].map((ch) => ctx.measureText(ch).width)
  const total = widths.reduce((a, b) => a + b, 0) + spacing * (text.length - 1)
  let cx = x - total / 2
  ctx.save()
  ctx.textAlign = 'left'
  ;[...text].forEach((ch, i) => {
    ctx.fillText(ch, cx, y)
    cx += widths[i] + spacing
  })
  ctx.restore()
}

export function createDialTexture(size = 2048) {
  const canvas = makeCanvas(size)
  drawDial(canvas, size)
  const tex = finish(canvas, { aniso: 16 })
  if (document.fonts && document.fonts.ready) {
    document.fonts.ready.then(() => {
      drawDial(canvas, size)
      tex.needsUpdate = true
    })
  }
  return tex
}

/** Côtes de Genève striping for the movement plate / rotor. */
export function createStripesTexture(size = 1024, engraving = null) {
  const canvas = makeCanvas(size)
  const draw = () => {
    const ctx = canvas.getContext('2d')
    const bands = 14
    const bw = size / bands
    for (let i = 0; i < bands; i++) {
      const g = ctx.createLinearGradient(i * bw, 0, (i + 1) * bw, 0)
      g.addColorStop(0, '#8a8a8a')
      g.addColorStop(0.45, '#e6e6e6')
      g.addColorStop(0.55, '#d0d0d0')
      g.addColorStop(1, '#7a7a7a')
      ctx.fillStyle = g
      ctx.fillRect(i * bw, 0, bw, size)
    }
    if (engraving) {
      ctx.save()
      ctx.translate(size / 2, size / 2)
      ctx.fillStyle = '#2b2b2b'
      ctx.textAlign = 'center'
      ctx.textBaseline = 'middle'
      ctx.font = `400 ${size * 0.05}px ${SERIF}`
      ctx.fillText(engraving[0], 0, size * 0.24)
      ctx.font = `400 ${size * 0.022}px ${SANS}`
      ctx.fillText(engraving[1], 0, size * 0.31)
      ctx.restore()
    }
  }
  draw()
  const tex = finish(canvas)
  if (engraving && document.fonts) document.fonts.ready.then(() => { draw(); tex.needsUpdate = true })
  return tex
}

/** Engraved caseback ring text. */
export function createCasebackTexture(size = 1024) {
  const canvas = makeCanvas(size)
  const draw = () => {
    const ctx = canvas.getContext('2d')
    const c = size / 2
    ctx.fillStyle = '#b9b9b9'
    ctx.fillRect(0, 0, size, size)
    // circular brushing
    ctx.save()
    ctx.translate(c, c)
    for (let r = c * 0.5; r < c; r += 1.5) {
      const v = 165 + Math.floor(Math.random() * 40)
      ctx.strokeStyle = `rgb(${v},${v},${v})`
      ctx.lineWidth = 1
      ctx.beginPath()
      ctx.arc(0, 0, r, 0, TAU)
      ctx.stroke()
    }
    ctx.fillStyle = '#3a3a3a'
    ctx.font = `500 ${size * 0.028}px ${SANS}`
    ctx.textBaseline = 'middle'
    textOnArc(
      ctx,
      'ORVEN  ·  CALIBRE O-1  ·  SAPPHIRE CRYSTAL  ·  100 M  ·  STAINLESS STEEL  ·  N° 0001 / 0250  ·',
      0,
      0,
      c * 0.78,
      -Math.PI / 2,
      size * 0.0055
    )
    ctx.restore()
  }
  draw()
  const tex = finish(canvas)
  if (document.fonts) document.fonts.ready.then(() => { draw(); tex.needsUpdate = true })
  return tex
}

/** Fine brushed-metal roughness noise (linear). */
export function createBrushedTexture(size = 512) {
  const canvas = makeCanvas(size)
  const ctx = canvas.getContext('2d')
  ctx.fillStyle = '#808080'
  ctx.fillRect(0, 0, size, size)
  for (let i = 0; i < 3000; i++) {
    const y = Math.random() * size
    const v = 90 + Math.floor(Math.random() * 90)
    ctx.strokeStyle = `rgba(${v},${v},${v},0.35)`
    ctx.lineWidth = Math.random() * 1.5
    ctx.beginPath()
    ctx.moveTo(0, y)
    ctx.lineTo(size, y + (Math.random() - 0.5) * 2)
    ctx.stroke()
  }
  const t = finish(canvas, { srgb: false })
  t.wrapS = t.wrapT = THREE.RepeatWrapping
  return t
}
