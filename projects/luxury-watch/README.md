# ORVEN Monolith: scroll-assembled luxury watch

A one-page luxury watch site. A mechanical watch starts fully exploded and
puts itself together as you scroll.

**Stack:** React 18 · Three.js · React Three Fiber · drei · GSAP ScrollTrigger · Lenis · Vite

## Run

```bash
npm install
npm run dev      # http://localhost:5173
npm run build    # production build in dist/
npm run preview  # serve the build
```

## How it works

- **The watch is real 3D geometry, built in code** (`src/three/`). There are no
  images or downloaded models. It has a lathed case with extruded lugs, a polished
  bezel with engraved ticks, a crown with knurling, a canvas-textured sunburst dial
  with raised indices and lume, hands, a sapphire crystal, a striped mainplate,
  toothed gears with spokes, an escape wheel, a balance wheel with hairspring,
  bridges with jewels and screws, a rotor, an exhibition caseback with engraving,
  six caseback screws and an articulated bracelet. The gears turn, the balance
  swings, the seconds hand follows real time and the rotor reacts to scroll speed.
- **Story time.** Each section has a ScrollTrigger that reports its progress. These
  combine into one value `T`: hero 0–1, assembly 1–5 (pinned), details 5–10,
  atelier 10–12, showcase 12–13 (`src/store.js`).
- **Poses.** `src/three/poses.js` maps `T` to the whole watch's position, rotation,
  scale and light level using eased keyframes. Each pose holds briefly so the
  close-ups settle.
- **Per-part assembly.** Every component is wrapped in `<Part>`. Each one has its
  own window of assembly progress, an exploded offset, a tilt and a spin. Screws
  and the crown turn as they go in, and the bracelet links arrive one after another.
- **Lighting.** A studio environment is made from drei `Lightformer` panels, so no
  HDR file is downloaded. Light intensity rises as the watch comes together.
- **Mobile.** Below 768 px the site uses fewer bracelet links, no shadows, lower
  DPR and smaller textures. The exploded view is tighter, the watch is centred and
  the text sits at the bottom.
- **Accessibility.** `prefers-reduced-motion` turns off smooth scrolling and the
  decorative loops.

## Structure

```
src/
  App.jsx            sections + GSAP/ScrollTrigger choreography + Lenis
  content.js         copy for steps, details, stats
  store.js           shared animation state, easing helpers
  styles.css         layout & typography
  three/
    Scene.jsx        canvas, studio lighting, environment
    Watch.jsx        all watch components + assembly logic
    poses.js         scroll keyframes for the watch
    geometry.js      gear / lug / rotor / hand / bridge builders
    textures.js      canvas textures (dial, Côtes de Genève, caseback)
```

ORVEN is a made-up brand created for this project.
