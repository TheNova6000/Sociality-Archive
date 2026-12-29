// All motion lives here (recipes R1, R2/R3, R12, R24 from the Rebuild Recipe file).
// Everything is skipped when the visitor's system asks for reduced motion.
import { useEffect, useLayoutEffect, useRef, useState } from "react";
import gsap from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import Lenis from "lenis";
import "lenis/dist/lenis.css";

gsap.registerPlugin(ScrollTrigger);

export const reducedMotion = () => window.matchMedia("(prefers-reduced-motion: reduce)").matches;

// R1: smooth scrolling. Lenis and ScrollTrigger share GSAP's clock, so they never disagree about where we are.
let lenis = null;
export function startSmoothScroll() {
  if (lenis || reducedMotion()) return;
  lenis = new Lenis({ lerp: 0.12, wheelMultiplier: 1.1 });
  lenis.on("scroll", ScrollTrigger.update);
  gsap.ticker.add((time) => lenis.raf(time * 1000));
  gsap.ticker.lagSmoothing(0);
}

export function scrollToTop() {
  if (lenis) lenis.scrollTo(0, { immediate: true });
  else window.scrollTo(0, 0);
}

// Content arrives from the API after the page draws, which moves things down. Re-measure once it settles.
let pending = 0;
export function remeasure() {
  clearTimeout(pending);
  pending = setTimeout(() => ScrollTrigger.refresh(), 120);
}

// R2/R3: an element rises and fades in the first time it scrolls into view.
export function Reveal({ as: Tag = "div", delay = 0, children, ...rest }) {
  const ref = useRef(null);
  useLayoutEffect(() => {
    if (reducedMotion()) return undefined;
    const ctx = gsap.context(() => {
      gsap.from(ref.current, {
        y: 22, opacity: 0, filter: "blur(6px)", duration: 0.7, ease: "expo.out", delay,
        scrollTrigger: { trigger: ref.current, start: "top 94%", once: true },
      });
    });
    remeasure();
    return () => ctx.revert();
  }, []);
  return <Tag ref={ref} {...rest}>{children}</Tag>;
}

// R12-style: a number counts up from 0 when it first appears.
export function CountUp({ value, duration = 1.1 }) {
  const [shown, setShown] = useState(reducedMotion() ? value : 0);
  useEffect(() => {
    if (reducedMotion() || !value) return setShown(value);
    const state = { n: 0 };
    const tween = gsap.to(state, { n: value, duration, ease: "power3.out", onUpdate: () => setShown(Math.round(state.n)) });
    return () => tween.kill();
  }, [value, duration]);
  // Screen readers get the real number straight away, not the counting.
  return <span aria-label={value.toLocaleString("en-IN")}><span aria-hidden="true">{shown.toLocaleString("en-IN")}</span></span>;
}

// R24: a line that draws itself down a list as you scroll through it (the story's "How it developed").
export function useLineDraw() {
  const list = useRef(null);
  const line = useRef(null);
  useLayoutEffect(() => {
    if (reducedMotion() || !list.current || !line.current) return undefined;
    const ctx = gsap.context(() => {
      gsap.fromTo(line.current, { scaleY: 0 }, {
        scaleY: 1, ease: "none",
        scrollTrigger: { trigger: list.current, start: "top 80%", end: "bottom 55%", scrub: 0.6 },
      });
    });
    remeasure();
    return () => ctx.revert();
  });
  return { list, line };
}
