import { useLayoutEffect, useRef, useState } from "react";
import { gsap } from "gsap";
import logo from "../assets/logo.svg";
import { createLiquidCurtain } from "../lib/liquidCurtain";
import "./AppLoader.css";

// logo widać co najmniej tyle; najdłuższe czekanie na zdjęcie główne (potem strona otwiera się i tak)
const MIN_TIME = 900;
const MAX_WAIT = 2500;

const wait = (time: number) => new Promise((resolve) => setTimeout(resolve, time));

/** Ekran startowy: ciemna szklana tafla odpływa i zagina zdjęcie główne, tak jak slajdy w galerii. */
export default function AppLoader() {
  const root = useRef<HTMLDivElement>(null);
  const canvas = useRef<HTMLCanvasElement>(null);
  const mark = useRef<HTMLImageElement>(null);
  const [done, setDone] = useState(false);

  useLayoutEffect(() => {
    let animation: gsap.core.Tween | undefined;
    let cancelled = false;
    const finish = () => setDone(true);

    const start = () => {
      if (cancelled) return;
      const overlay = root.current!;
      const photo = document.querySelector<HTMLImageElement>(".hero__image");
      const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
      const ready = !reduced && photo?.complete && photo.naturalWidth > 0;
      const draw = ready ? createLiquidCurtain(canvas.current!, { logo: mark.current!, photo }) : null;

      if (!draw) {
        animation = gsap.to(overlay, { autoAlpha: 0, duration: 0.4, onComplete: finish });
        return;
      }

      const state = { progress: 0 };
      let last = 0;
      let time = performance.now();
      let velocity = 0;
      draw(0, 0);
      overlay.classList.add("loader--glass");
      animation = gsap.to(state, {
        progress: 1,
        duration: 1.7,
        ease: "power2.inOut",
        onUpdate: () => {
          const now = performance.now();
          const step = Math.max(0.004, (now - time) / 1000);
          velocity += ((state.progress - last) / step - velocity) * (1 - Math.exp(-step / 0.05));
          last = state.progress;
          time = now;
          draw(state.progress, velocity);
        },
        onComplete: finish,
      });
    };

    const photo = document.querySelector<HTMLImageElement>(".hero__image");
    const loaded = Promise.all([photo?.decode().catch(() => undefined), mark.current?.decode().catch(() => undefined)]);
    Promise.all([wait(MIN_TIME), Promise.race([loaded, wait(MAX_WAIT)])]).then(start);

    return () => {
      cancelled = true;
      animation?.kill();
    };
  }, []);

  if (done) return null;

  return (
    <div ref={root} className="loader" aria-hidden="true">
      <canvas ref={canvas} className="loader__canvas" />
      <img ref={mark} className="loader__logo" src={logo} alt="" />
    </div>
  );
}
