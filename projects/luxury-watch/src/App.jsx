import React, { useEffect, useLayoutEffect, useRef, useState } from 'react'
import gsap from 'gsap'
import { ScrollTrigger } from 'gsap/ScrollTrigger'
import Lenis from 'lenis'
import Scene from './three/Scene'
import { store, computeT, assemblyFromT } from './store'
import { STEPS, DETAILS, STATS } from './content'

gsap.registerPlugin(ScrollTrigger)

const TOTAL_PARTS = 212

function useIsMobile() {
  const query = '(max-width: 768px)'
  const [m, setM] = useState(() => typeof window !== 'undefined' && window.matchMedia(query).matches)
  useEffect(() => {
    const mq = window.matchMedia(query)
    const fn = () => setM(mq.matches)
    mq.addEventListener('change', fn)
    return () => mq.removeEventListener('change', fn)
  }, [])
  return m
}

export default function App() {
  const mobile = useIsMobile()
  const root = useRef()
  const [loaded, setLoaded] = useState(false)
  store.mobile = mobile

  // Smooth scrolling + pointer
  useEffect(() => {
    const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches
    store.reducedMotion = reduced
    let lenis
    const raf = (time) => lenis && lenis.raf(time * 1000)
    if (!reduced) {
      lenis = new Lenis({ duration: 1.25, easing: (t) => 1 - Math.pow(1 - t, 4), smoothWheel: true, syncTouch: false })
      lenis.on('scroll', (e) => {
        store.velocity = e.velocity
        ScrollTrigger.update()
      })
      gsap.ticker.add(raf)
      gsap.ticker.lagSmoothing(0)
      window.__lenis = lenis
    }
    const onMove = (e) => {
      store.mouse.x = (e.clientX / window.innerWidth) * 2 - 1
      store.mouse.y = (e.clientY / window.innerHeight) * 2 - 1
    }
    window.addEventListener('pointermove', onMove, { passive: true })
    return () => {
      gsap.ticker.remove(raf)
      lenis && lenis.destroy()
      window.removeEventListener('pointermove', onMove)
    }
  }, [])

  // Loader -> intro
  useEffect(() => {
    const done = () => setTimeout(() => setLoaded(true), 900)
    if (document.readyState === 'complete') done()
    else window.addEventListener('load', done, { once: true })
  }, [])

  useEffect(() => {
    if (!loaded) return
    const tl = gsap.timeline()
    tl.to('.loader', { autoAlpha: 0, duration: 1.1, ease: 'power2.inOut' })
      .to(store, { intro: 1, duration: 3.2, ease: 'power3.out' }, 0.2)
      .from('.nav > *', { y: -20, autoAlpha: 0, stagger: 0.08, duration: 1, ease: 'power3.out' }, 0.6)
      .from('.hero .line > span', { yPercent: 110, duration: 1.4, stagger: 0.12, ease: 'expo.out' }, 0.7)
      .from('.hero .fade', { autoAlpha: 0, y: 16, stagger: 0.1, duration: 1.2, ease: 'power3.out' }, 1.1)
    return () => tl.kill()
  }, [loaded])

  // Scroll choreography
  useLayoutEffect(() => {
    const ctx = gsap.context(() => {
      const setT = () => {
        store.T = computeT()
      }
      const track = (key, trigger, opts) =>
        ScrollTrigger.create({
          trigger,
          ...opts,
          onUpdate: (self) => {
            store.sections[key] = self.progress
            setT()
            opts.onUpdate && opts.onUpdate(self)
          },
          onRefresh: (self) => {
            store.sections[key] = self.progress
            setT()
          },
        })

      track('hero', '.hero', { start: 'top top', end: 'bottom top' })

      // ---- Assembly: pinned scroll sequence ----
      const counter = document.querySelector('.asm-count')
      const pct = document.querySelector('.asm-pct')
      const bar = document.querySelector('.asm-bar i')
      const stages = gsap.utils.toArray('.asm-stage')
      track('asm', '.assembly', {
        start: 'top top',
        end: () => '+=' + window.innerHeight * 4,
        pin: true,
        anticipatePin: 1,
        onUpdate: () => {
          const A = assemblyFromT(store.T)
          counter.textContent = String(Math.round(A * TOTAL_PARTS)).padStart(3, '0')
          pct.textContent = Math.round(A * 100) + '%'
          bar.style.transform = `scaleY(${A})`
          stages.forEach((el, i) => {
            const [a] = STEPS[i].range
            el.classList.toggle('on', A >= a - 0.001 && (i === STEPS.length - 1 || A < STEPS[i + 1].range[0]))
            el.classList.toggle('done', A >= STEPS[i].range[1] - 0.001)
          })
        },
      })

      // Captions scrubbed against the pinned scroll (timeline in assembly-progress units)
      const q = (A) => (A * 3.62 + 0.12) / 4
      const capTl = gsap.timeline({
        defaults: { ease: 'none' },
        scrollTrigger: { trigger: '.assembly', start: 'top top', end: () => '+=' + window.innerHeight * 4, scrub: 0.6 },
      })
      capTl.set({}, {}, 1)
      gsap.utils.toArray('.caption').forEach((el, i) => {
        const [a, b] = STEPS[i].range
        const inAt = i === 0 ? 0 : q(a) - 0.012
        const outAt = q(b) - 0.05
        const parts = el.querySelectorAll('.rv')
        if (i > 0) capTl.fromTo(parts, { autoAlpha: 0, y: 40 }, { autoAlpha: 1, y: 0, stagger: 0.006, duration: 0.035 }, inAt)
        if (i < STEPS.length - 1) capTl.to(parts, { autoAlpha: 0, y: -30, stagger: 0.004, duration: 0.03 }, outAt)
      })
      capTl.fromTo('.asm-intro', { autoAlpha: 1 }, { autoAlpha: 0, duration: 0.06 }, 0.03)

      // Hero parallax exit
      gsap.to('.hero-copy', {
        yPercent: -40,
        autoAlpha: 0,
        ease: 'none',
        scrollTrigger: { trigger: '.hero', start: 'top top', end: 'bottom 30%', scrub: true },
      })
      gsap.to('.hero-meta, .scroll-cue', {
        autoAlpha: 0,
        ease: 'none',
        scrollTrigger: { trigger: '.hero', start: 'top top', end: '30% top', scrub: true },
      })

      // ---- Details ----
      track('det', '.details', { start: 'top bottom', end: 'bottom bottom' })
      gsap.utils.toArray('.detail').forEach((el) => {
        const items = el.querySelectorAll('.rv')
        const tl = gsap.timeline({
          scrollTrigger: { trigger: el, start: 'top bottom', end: 'bottom top', scrub: 0.5 },
        })
        tl.fromTo(items, { autoAlpha: 0, y: 70 }, { autoAlpha: 1, y: 0, stagger: 0.04, duration: 0.25, ease: 'power2.out' }, 0.1)
          .to(items, { autoAlpha: 0, y: -60, stagger: 0.03, duration: 0.2, ease: 'power2.in' }, 0.72)
        const line = el.querySelector('.detail-rule')
        tl.fromTo(line, { scaleX: 0 }, { scaleX: 1, duration: 0.3, ease: 'power2.out' }, 0.15)
      })

      // ---- Craftsmanship ----
      track('craft', '.craft', { start: 'top bottom', end: 'bottom bottom' })
      gsap.utils.toArray('.craft [data-speed]').forEach((el) => {
        const s = parseFloat(el.dataset.speed)
        gsap.fromTo(
          el,
          { y: () => s * window.innerHeight * 0.25 },
          {
            y: () => -s * window.innerHeight * 0.25,
            ease: 'none',
            scrollTrigger: { trigger: el, start: 'top bottom', end: 'bottom top', scrub: true, invalidateOnRefresh: true },
          }
        )
      })
      gsap.utils.toArray('.craft .line > span').forEach((el) => {
        gsap.from(el, {
          yPercent: 110,
          ease: 'expo.out',
          duration: 1.4,
          scrollTrigger: { trigger: el, start: 'top 88%' },
        })
      })
      gsap.utils.toArray('.craft .rv').forEach((el) => {
        gsap.from(el, { autoAlpha: 0, y: 40, duration: 1.2, ease: 'power3.out', scrollTrigger: { trigger: el, start: 'top 88%' } })
      })
      gsap.utils.toArray('.stat-num').forEach((el) => {
        const end = parseFloat(el.dataset.value)
        const decimals = (el.dataset.value.split('.')[1] || '').length
        const o = { v: 0 }
        gsap.to(o, {
          v: end,
          duration: 2,
          ease: 'power2.out',
          scrollTrigger: { trigger: el, start: 'top 90%' },
          onUpdate: () => (el.textContent = o.v.toFixed(decimals)),
        })
      })
      gsap.fromTo(
        '.marquee-track',
        { xPercent: 0 },
        { xPercent: -50, ease: 'none', scrollTrigger: { trigger: '.marquee', start: 'top bottom', end: 'bottom top', scrub: true } }
      )

      // ---- Showcase ----
      track('show', '.showcase', { start: 'top bottom', end: 'bottom bottom' })
      gsap.fromTo(
        '.showcase-name span',
        { scale: 1.18, autoAlpha: 0 },
        {
          scale: 1,
          autoAlpha: 1,
          ease: 'none',
          scrollTrigger: { trigger: '.showcase', start: 'top 80%', end: 'top 10%', scrub: true },
        }
      )
      gsap.fromTo(
        '.showcase .rv',
        { autoAlpha: 0, y: 30 },
        {
          autoAlpha: 1,
          y: 0,
          stagger: 0.1,
          ease: 'power2.out',
          scrollTrigger: { trigger: '.showcase', start: 'top 35%', end: 'top top', scrub: true },
        }
      )
      gsap.fromTo(
        '.spotlight',
        { autoAlpha: 0 },
        { autoAlpha: 1, ease: 'none', scrollTrigger: { trigger: '.showcase', start: 'top 70%', end: 'top top', scrub: true } }
      )
      gsap.fromTo(
        '.ambient',
        { autoAlpha: 0 },
        { autoAlpha: 1, ease: 'none', scrollTrigger: { trigger: '.assembly', start: 'top top', end: () => '+=' + window.innerHeight * 4, scrub: true } }
      )
    }, root)

    const onResize = () => ScrollTrigger.refresh()
    window.addEventListener('orientationchange', onResize)
    return () => {
      window.removeEventListener('orientationchange', onResize)
      ctx.revert()
    }
  }, [])

  const scrollTo = (sel) => (e) => {
    e.preventDefault()
    if (window.__lenis) window.__lenis.scrollTo(sel, { duration: 2 })
    else document.querySelector(sel)?.scrollIntoView({ behavior: 'smooth' })
  }

  return (
    <div ref={root}>
      <div className="loader" aria-hidden="true">
        <div className="loader-mark">ORVEN</div>
        <div className="loader-line"><i /></div>
      </div>

      <div className="ambient" aria-hidden="true" />
      <div className="spotlight" aria-hidden="true" />
      <div className="stage" aria-hidden="true">
        <Scene mobile={mobile} />
      </div>
      <div className="vignette" aria-hidden="true" />
      <div className="grain" aria-hidden="true" />

      <header className="nav">
        <a href="#top" className="brand" onClick={scrollTo('#top')}>ORVEN</a>
        <nav className="nav-links" aria-label="Primary">
          <a href="#calibre" onClick={scrollTo('#calibre')}>Calibre</a>
          <a href="#atelier" onClick={scrollTo('#atelier')}>Atelier</a>
          <a href="#collection" onClick={scrollTo('#collection')}>Collection</a>
        </nav>
        <a href="#collection" className="nav-cta" onClick={scrollTo('#collection')}>Reserve</a>
      </header>

      <main>
        {/* 1 — HERO */}
        <section className="hero" id="top">
          <div className="hero-copy">
            <p className="eyebrow fade">Monolith — Calibre O-1</p>
            <h1 className="display">
              <span className="line"><span>Precision in</span></span>
              <span className="line"><span><em>Every Second.</em></span></span>
            </h1>
            <p className="lede fade">Two hundred and twelve components. One heartbeat.<br />Scroll to assemble.</p>
          </div>
          <div className="hero-meta fade">
            <span>Ref. MN-41</span>
            <span>Stainless steel · 41 mm</span>
          </div>
          <div className="scroll-cue fade" aria-hidden="true">
            <span>Scroll</span>
            <i />
          </div>
        </section>

        {/* 2 — ASSEMBLY (pinned) */}
        <section className="assembly" id="calibre" aria-label="Assembly sequence">
          <div className="asm-intro">
            <p className="eyebrow">The Assembly</p>
          </div>
          <div className="captions">
            {STEPS.map((s, i) => (
              <article className="caption" key={s.n} style={{ opacity: i === 0 ? 1 : undefined }}>
                <p className="rv eyebrow">{s.n} — 05</p>
                <h2 className="rv h2">{s.title}</h2>
                <p className="rv body">{s.text}</p>
              </article>
            ))}
          </div>

          <aside className="asm-hud">
            <div className="asm-counter">
              <span className="asm-count">000</span>
              <span className="asm-total">/ {TOTAL_PARTS}</span>
            </div>
            <p className="asm-label">Components in place</p>
            <div className="asm-progress">
              <div className="asm-bar"><i /></div>
              <ol>
                {STEPS.map((s) => (
                  <li className="asm-stage" key={s.n}>
                    <span>{s.n}</span> {s.title.replace('The ', '')}
                  </li>
                ))}
              </ol>
            </div>
          </aside>

          <div className="asm-foot">
            <span className="asm-pct">0%</span>
            <span>Assembled</span>
          </div>
        </section>

        {/* 3 — DETAILS */}
        <section className="details" aria-label="Details">
          {DETAILS.map((d, i) => (
            <article className={`detail ${i % 2 ? 'right' : 'left'}`} key={d.n}>
              <div className="detail-inner">
                <p className="rv eyebrow">
                  {d.n} <span className="dim">/ 05</span> &nbsp;·&nbsp; {d.label}
                </p>
                <h2 className="rv h1">
                  {d.title[0]}
                  <br />
                  <em>{d.title[1]}</em>
                </h2>
                <div className="detail-rule" />
                <p className="rv body">{d.text}</p>
                <dl className="rv specs">
                  {d.specs.map(([k, v]) => (
                    <div key={k}>
                      <dt>{k}</dt>
                      <dd>{v}</dd>
                    </div>
                  ))}
                </dl>
              </div>
            </article>
          ))}
        </section>

        {/* 4 — CRAFTSMANSHIP */}
        <section className="craft" id="atelier" aria-label="Craftsmanship">
          <div className="craft-head">
            <p className="eyebrow rv">The Atelier</p>
            <h2 className="mega">
              <span className="line"><span>Four hundred hours</span></span>
              <span className="line"><span><em>for a single watch.</em></span></span>
            </h2>
          </div>

          <div className="craft-grid">
            <div className="craft-col" data-speed="0.15">
              <p className="rv body large">
                Every bevel on the Calibre O-1 is drawn by hand with a wooden peg and diamond paste. Every screw head is
                black-polished until it turns from silver to night. Surfaces that will never see daylight are finished as if
                they were the dial.
              </p>
            </div>
            <div className="craft-col" data-speed="-0.1">
              <p className="rv body">
                A single watchmaker assembles each movement from the first plate to the final screw, then signs the caseback
                ledger. The watch is regulated in five positions over twenty-one days before it is allowed to leave the
                bench.
              </p>
            </div>
          </div>

          <ul className="stats">
            {STATS.map(([v, l]) => (
              <li key={l} className="rv">
                <span className="stat-num" data-value={v}>{v}</span>
                <span className="stat-label">{l}</span>
              </li>
            ))}
          </ul>

          <blockquote className="quote" data-speed="0.08">
            <p className="rv">“We do not make watches faster. We make them once, and we make them right.”</p>
            <cite className="rv">— Atelier Orven</cite>
          </blockquote>

          <div className="marquee" aria-hidden="true">
            <div className="marquee-track">
              {Array.from({ length: 2 }).map((_, j) => (
                <span key={j}>
                  Bevelled <i>·</i> Polished <i>·</i> Assembled <i>·</i> Regulated <i>·</i> Sealed <i>·</i> Signed <i>·</i>&nbsp;
                </span>
              ))}
            </div>
          </div>
        </section>

        {/* 5 — SHOWCASE */}
        <section className="showcase" id="collection" aria-label="The Monolith">
          <h2 className="showcase-name"><span>MONOLITH</span></h2>
          <div className="showcase-copy">
            <p className="rv eyebrow">ORVEN — The 2027 Collection</p>
            <p className="rv showcase-sub">Calibre O-1 · 41 mm · Stainless steel · 250 pieces</p>
            <div className="rv showcase-actions">
              <a className="btn" href="#collection" onClick={(e) => e.preventDefault()}>
                <span>Discover the Collection</span>
                <i aria-hidden="true" />
              </a>
              <a className="link" href="#collection" onClick={(e) => e.preventDefault()}>Book a private viewing</a>
            </div>
          </div>
        </section>
      </main>

      <footer className="footer">
        <span className="brand">ORVEN</span>
        <span>Atelier Orven · Haute Horlogerie</span>
        <span>© 2026</span>
      </footer>
    </div>
  )
}
