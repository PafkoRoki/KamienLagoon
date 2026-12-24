// Liquid Drag z React Bits (reactbits.dev/components/liquid-drag), dostosowany do zdjęć architektury:
// zdjęcie wypełnia cały kadr zamiast stać na kolorowym tle, bez napisów.
import { useEffect, useRef, useState, type CSSProperties } from 'react';
import { liquidShape, nextWave } from '../lib/liquidShape';
import './LiquidDrag.css';

export type LiquidDragItem = {
  image: string;
  /** punkt zdjęcia (0-1 w poziomie), który zostaje w kadrze na wąskim ekranie */
  focus?: number;
  alt: string;
};

export type LiquidDragProps = {
  items?: LiquidDragItem[];
  initialIndex?: number;
  draggable?: boolean;
  keyboard?: boolean;
  showArrows?: boolean;
  loop?: boolean;
  duration?: number;
  dragSensitivity?: number;
  distortion?: number;
  dispersion?: number;
  shine?: number;
  maxDpr?: number;
  onIndexChange?: (index: number) => void;
  className?: string;
  style?: CSSProperties;
  ariaLabel?: string;
  previousLabel?: string;
  nextLabel?: string;
};

const vertex = `#version 300 es
out vec2 uv;
void main() {
  vec2 p = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2);
  uv = vec2(p.x, 1.0 - p.y);
  gl_Position = vec4(p * 2.0 - 1.0, 0.0, 1.0);
}`;

const fragment = `#version 300 es
precision highp float;
in vec2 uv;
out vec4 fragColor;
uniform sampler2D imageA, imageB;
uniform vec2 layoutA, layoutB;
uniform vec3 effects;
uniform float aspect, progress, velocity, centre, seed;
${liquidShape}
vec3 layer(sampler2D tex, vec2 p, float split, vec3 base) {
  vec2 dx = dFdx(p), dy = dFdy(p);
  vec4 c = textureGrad(tex, p, dx, dy);
  if (split < 0.00005) return c.rgb + base * (1.0 - c.a);
  vec4 r = textureGrad(tex, p - vec2(split, 0.0), dx, dy);
  vec4 b = textureGrad(tex, p + vec2(split, 0.0), dx, dy);
  return vec3(r.r, c.g, b.b) + base * (1.0 - vec3(r.a, c.a, b.a));
}

// zdjęcie na cały kadr, z lekkim przesunięciem w czasie przeciągania; metrics: proporcje zdjęcia i punkt, który zostaje w kadrze
vec3 slide(vec2 p, float offset, sampler2D photo, vec2 metrics, float split) {
  vec2 cover = aspect > metrics.x ? vec2(1.0, metrics.x / aspect) : vec2(aspect / metrics.x, 1.0);
  float room = 1.0 - cover.x;
  vec2 origin = vec2(clamp(metrics.y - cover.x * 0.5, 0.0, room), (1.0 - cover.y) * 0.1);
  vec2 i = origin + (p + vec2(offset * 0.26, 0.0)) * cover;
  return layer(photo, i, split * cover.x, vec3(0.0));
}

void main() {
  float amount = smoothstep(0.0, 0.18, min(progress, 1.0 - progress));
  float speed = clamp(velocity, -3.0, 3.0);
  float y = uv.y - centre;
  float bow = bulge(uv.y, centre);
  float curl = ripple(uv.y, seed);
  float edge = 1.125 - 1.25 * progress + amount * (curl + 0.035 * speed - tanh(speed * 0.62) * (0.2 * bow - 0.055 * echo(uv.y, centre)));
  float d = uv.x - edge;
  float w = 1.0 + 0.08 * sin(uv.y * 5.4 - progress * 4.0 + seed) - 0.16 * bow;
  float x = d / w;
  float lens = bell(x * (14.0 + 2.0 * bow));
  float band = bell(x * 6.2);
  vec2 p = uv;
  p.x += (x * 1.22 * lens - 0.004 * sin(x * 48.0) * band + 0.012 * speed * band) * amount * effects.x;
  p.y += (y * 0.023 * lens + 0.013 * sin(uv.y * 7.5 + x * 21.0 + seed) * band) * amount * effects.x;
  float split = (0.006 * lens + 0.0018 * band) * effects.y * amount;
  float mixEdge = smoothstep(-0.014, 0.014, d);
  vec3 color;
  if (mixEdge < 1.0) color = slide(p, progress, imageA, layoutA, split);
  if (mixEdge > 0.0) {
    vec3 other = slide(p, progress - 1.0, imageB, layoutB, split);
    color = mixEdge == 1.0 ? other : mix(color, other, mixEdge);
  }
  float ridge = x + 0.008 + 1.3 * ripple(uv.y, seed + 1.9);
  float glint = smoothstep(-1.25, 1.25, speed);
  float gleam = 0.19 * bell(ridge * 63.0) + 0.095 * bell(ridge * 34.0);
  gleam += mix(0.23, 0.035, glint) * bell((ridge + 0.083) * 90.0);
  gleam += mix(0.052, 0.223, glint) * bell((ridge - 0.134) * 92.0);
  gleam += 0.075 * bell((ridge - 0.207) * 52.0) + 0.061 * bell((ridge + 0.174) * 44.0);
  color += amount * effects.z * (gleam * (1.0 - color * 0.62) + 0.13 * band * (0.53 - color));
  fragColor = vec4(color, 1.0);
}`;

const clamp = (n: number, min: number, max: number) => Math.min(max, Math.max(min, n));

function makeProgram(gl: WebGL2RenderingContext) {
  const program = gl.createProgram()!;
  for (const [type, source] of [
    [gl.VERTEX_SHADER, vertex],
    [gl.FRAGMENT_SHADER, fragment]
  ] as const) {
    const shader = gl.createShader(type)!;
    gl.shaderSource(shader, source);
    gl.compileShader(shader);
    gl.attachShader(program, shader);
    gl.deleteShader(shader);
  }
  gl.linkProgram(program);
  if (!gl.getProgramParameter(program, gl.LINK_STATUS)) {
    gl.deleteProgram(program);
    return null;
  }
  gl.useProgram(program);
  return program;
}

type Settings = Required<
  Pick<
    LiquidDragProps,
    | 'distortion'
    | 'dispersion'
    | 'shine'
    | 'maxDpr'
  >
>;
type Slide = {
  product: WebGLTexture;
  image: HTMLImageElement;
  metrics: number[];
  ready: boolean;
};

function createRenderer(canvas: HTMLCanvasElement, items: LiquidDragItem[], refresh: () => void) {
  const context = canvas.getContext('webgl2', { alpha: false, antialias: false, depth: false });
  if (!context) return null;
  const gl = context;
  const program = makeProgram(gl);
  if (!program) return null;
  const uniforms: Record<string, WebGLUniformLocation | null> = {};
  for (const key of [
    'aspect',
    'progress',
    'velocity',
    'centre',
    'seed',
    'layoutA',
    'layoutB',
    'effects'
  ]) {
    uniforms[key] = gl.getUniformLocation(program, key);
  }
  ['imageA', 'imageB'].forEach((name, i) => gl.uniform1i(gl.getUniformLocation(program, name), i));
  gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);

  const cache = new Map<number, Slide>();

  // lustrzana krawędź, gdy szkło wygnie obraz poza kadr
  function upload(texture: WebGLTexture, source: TexImageSource) {
    gl.bindTexture(gl.TEXTURE_2D, texture);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, source);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.MIRRORED_REPEAT);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.MIRRORED_REPEAT);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
    gl.generateMipmap(gl.TEXTURE_2D);
  }

  function load(index: number) {
    const cached = cache.get(index);
    if (cached) return cached;
    const image = new Image();
    const entry: Slide = {
      product: gl.createTexture()!,
      image,
      metrics: [1.5, items[index].focus ?? 0.5],
      ready: false
    };
    cache.set(index, entry);
    image.crossOrigin = 'anonymous';
    image.decoding = 'async';
    image.onload = () => {
      entry.metrics[0] = image.naturalWidth / image.naturalHeight;
      upload(entry.product, image);
      entry.ready = true;
      refresh();
    };
    image.src = items[index].image;
    return entry;
  }

  function remove(entry: Slide, index: number) {
    entry.image.onload = null;
    gl.deleteTexture(entry.product);
    cache.delete(index);
  }

  function bind(entry: Slide, unit: number) {
    gl.activeTexture(gl.TEXTURE0 + unit);
    gl.bindTexture(gl.TEXTURE_2D, entry.product);
  }

  return {
    draw(position: number, speed: number, wave: { centre: number; seed: number }, options: Settings, at: (n: number) => number) {
      const { distortion, dispersion, shine } = options;
      const base = Math.floor(position);
      const progress = position - base;
      const current = at(base),
        next = at(base + 1),
        prev = at(base - 1);
      const a = load(current);
      const b = progress ? load(next) : a;
      if (!progress) {
        if (a.ready) {
          load(next);
          load(prev);
        }
        cache.forEach((entry, index) => {
          if (index !== current && index !== next && index !== prev) remove(entry, index);
        });
      }
      if (!a.ready || !b.ready) return false;

      bind(a, 0);
      bind(b, 1);
      gl.uniform2fv(uniforms.layoutA, a.metrics);
      gl.uniform2fv(uniforms.layoutB, b.metrics);
      gl.uniform3f(uniforms.effects, distortion, dispersion, shine);
      gl.uniform1f(uniforms.aspect, canvas.width / canvas.height);
      gl.uniform1f(uniforms.progress, progress);
      gl.uniform1f(uniforms.velocity, speed);
      gl.uniform1f(uniforms.centre, wave.centre);
      gl.uniform1f(uniforms.seed, wave.seed);
      gl.viewport(0, 0, canvas.width, canvas.height);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
      return true;
    },
    dispose() {
      cache.forEach(remove);
      gl.deleteProgram(program);
    }
  };
}

function Arrow({ back = false }: { back?: boolean }) {
  return (
    <svg
      width="18"
      height="18"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.8"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
      style={back ? { transform: 'rotate(180deg)' } : undefined}
    >
      <path d="M5 12h14m-6-6 6 6-6 6" />
    </svg>
  );
}

export default function LiquidDrag({
  items = [],
  initialIndex = 0,
  draggable = true,
  keyboard = true,
  showArrows = true,
  loop = true,
  duration = 0.85,
  dragSensitivity = 1,
  distortion = 1,
  dispersion = 1,
  shine = 1,
  maxDpr = 2,
  onIndexChange,
  className = '',
  style,
  ariaLabel,
  previousLabel = 'Previous slide',
  nextLabel = 'Next slide'
}: LiquidDragProps) {
  const root = useRef<HTMLDivElement>(null);
  const surface = useRef<HTMLCanvasElement>(null);
  const controls = useRef<{ go: (step: number) => void; refresh: () => void } | null>(null);
  const options = {
    draggable,
    loop,
    duration,
    dragSensitivity,
    distortion,
    dispersion,
    shine,
    maxDpr,
    onIndexChange
  };
  const latest = useRef(options);
  const count = items.length;
  const start = clamp(Math.round(initialIndex), 0, Math.max(0, count - 1));
  const [index, setIndex] = useState(start);
  const [fallback, setFallback] = useState(true);
  const shown = useRef(start); // przy zmianie języka zostaje ten sam slajd
  const playlist = JSON.stringify(items);

  useEffect(() => {
    latest.current = options;
  });

  useEffect(() => {
    controls.current?.refresh();
  }, [loop, distortion, dispersion, shine, maxDpr]);

  useEffect(() => {
    if (!count) return;
    const host = root.current!;
    const canvas = surface.current!;
    const slides: LiquidDragItem[] = JSON.parse(playlist);
    const motion = window.matchMedia('(prefers-reduced-motion: reduce)');
    const at = (n: number) => (latest.current.loop ? ((n % count) + count) % count : clamp(n, 0, count - 1));
    let frame = 0;
    let last = 0;
    let selected = shown.current;
    let position = shown.current;
    let target = shown.current;
    let velocity = 0;
    let waves = 0;
    let wave = nextWave(waves);
    let centre = wave.centre; // dokąd zmierza środek fali
    let drag: { id: number; x: number; origin: number; bounds: DOMRect; time: number; speed: number } | null = null;
    let tween: { from: number; to: number; start: number; length: number; momentum: number | null } | null = null;

    function refresh() {
      if (!frame) frame = requestAnimationFrame(tick);
    }

    // zdjęcia i WebGL startują dopiero, gdy sekcja zbliża się do ekranu
    let renderer: ReturnType<typeof createRenderer> = null;
    const nearby = new IntersectionObserver(
      ([entry]) => {
        if (!entry.isIntersecting) return;
        nearby.disconnect();
        renderer = createRenderer(canvas, slides, refresh);
        refresh();
      },
      { rootMargin: '600px' }
    );
    nearby.observe(host);

    function tick(now: number) {
      frame = 0;
      const dt = clamp((now - last) / 1000, 0.001, 0.05);
      last = now;
      const opts = latest.current;
      const before = position;
      wave.centre += (centre - wave.centre) * (1 - Math.exp(-8 * dt));
      if (drag && renderer && !motion.matches) {
        const offset = position - target;
        const decay = Math.exp(-20 * dt);
        const travel = (velocity + 20 * offset) * dt;
        position = target + (offset + travel) * decay;
        velocity = (velocity - 20 * travel) * decay;
        if (Math.abs(target - position) < 0.0001 && Math.abs(velocity) < 0.001) {
          position = target;
          velocity = 0;
        }
      } else if (tween) {
        const t =
          !renderer || motion.matches || tween.length <= 0 ? 1 : clamp((now - tween.start) / tween.length, 0, 1);
        let ease = t * t * (3 - 2 * t);
        if (tween.momentum !== null) {
          const slope = 1 - tween.momentum;
          ease = (1 - (1 + 7 * t * slope) * Math.exp(-7 * t)) / (1 - (1 + 7 * slope) * Math.exp(-7));
        }
        position = tween.from + (tween.to - tween.from) * ease;
        velocity += ((position - before) / dt - velocity) * (1 - Math.exp(-dt / 0.035));
        if (t === 1) {
          selected = position = target = at(tween.to);
          tween = null;
          velocity = 0;
        }
      }

      const width = host.clientWidth,
        height = host.clientHeight;
      if (width && height && renderer) {
        const dpr = Math.min(
          window.devicePixelRatio || 1,
          Math.max(0.5, opts.maxDpr),
          Math.sqrt(2400000 / (width * height))
        );
        const w = Math.round(width * dpr),
          h = Math.round(height * dpr);
        if (canvas.width !== w || canvas.height !== h) {
          canvas.width = w;
          canvas.height = h;
        }
        const ready = renderer.draw(position, velocity, wave, opts, at);
        if (!tween && !drag) setFallback(!ready);
      } else if (!renderer) setFallback(true);

      if (tween || (drag && renderer && !motion.matches && (position !== target || Math.abs(velocity) > 0.001)))
        refresh();
    }

    function animate(to: number, release: boolean) {
      const opts = latest.current;
      const lead = target - position;
      target = opts.loop ? to : at(to);
      const next = at(target);
      const distance = Math.min(1, Math.abs(target - position));
      const length = Math.max(0, opts.duration) * (release ? 800 : 1000 * Math.sqrt(distance));
      tween = {
        from: position,
        to: target,
        start: performance.now(),
        length: position === target ? 0 : length,
        momentum: release && distance > 0 ? clamp((1.38 * lead) / (target - position), 0, 1) : null
      };
      if (next !== selected) {
        selected = next;
        shown.current = next;
        setIndex(next);
        opts.onIndexChange?.(next);
      }
      refresh();
    }

    // nowa fala tylko w spoczynku, żeby kształt nie przeskoczył w trakcie ruchu
    function newWave() {
      if (Number.isInteger(position)) wave = nextWave(++waves);
    }

    // przy przeciąganiu fala idzie za palcem, ale trzyma się złotego podziału
    function follow(clientY: number, bounds: DOMRect) {
      const pointer = clamp((clientY - bounds.top) / bounds.height, 0, 1);
      centre = nextWave(waves).centre + (pointer - 0.5) * 0.3;
    }

    function go(step: number) {
      if (count < 2 || drag) return;
      newWave();
      centre = nextWave(waves).centre;
      const next = (tween?.to ?? selected) + step;
      if (Math.abs(next - position) > 2 || (!latest.current.loop && at(next) !== next)) return;
      animate(next, false);
    }

    function down(e: PointerEvent) {
      if (
        !e.isPrimary ||
        e.button !== 0 ||
        !latest.current.draggable ||
        count < 2 ||
        (e.target as Element).closest('button')
      )
        return;
      const bounds = host.getBoundingClientRect();
      host.setPointerCapture(e.pointerId);
      host.style.cursor = 'grabbing';
      host.focus({ preventScroll: true });
      drag = { id: e.pointerId, x: e.clientX, origin: position, time: e.timeStamp, speed: 0, bounds };
      tween = null;
      newWave();
      velocity = 0;
      target = position;
      follow(e.clientY, bounds);
    }

    function move(e: PointerEvent) {
      if (!drag || drag.id !== e.pointerId) return;
      const { bounds, origin, x } = drag;
      const delta = ((x - e.clientX) * latest.current.dragSensitivity) / bounds.width;
      const value = clamp(origin + delta, Math.ceil(origin) - 1, Math.floor(origin) + 1);
      const next = latest.current.loop ? value : at(value);
      const speed = ((next - target) * 1000) / Math.max(8, e.timeStamp - drag.time);
      drag.speed = 0.4 * drag.speed + 0.6 * speed;
      drag.time = e.timeStamp;
      follow(e.clientY, bounds);
      target = next;
      refresh();
    }

    function up(e: PointerEvent) {
      if (!drag || drag.id !== e.pointerId) return;
      const { origin, speed, time } = drag;
      const delta = target - origin;
      const flick = e.timeStamp - time < 100 && Math.abs(speed) > 0.55 && Math.abs(delta) > 0.025;
      const advance = e.type === 'pointerup' && (Math.abs(delta) > 0.15 || flick);
      const to = advance ? (delta > 0 ? Math.floor(origin) + 1 : Math.ceil(origin) - 1) : Math.round(origin);
      drag = null;
      host.style.cursor = latest.current.draggable ? 'grab' : '';
      animate(to, true);
    }

    function lost(event: Event) {
      event.preventDefault();
      renderer?.dispose();
      renderer = null;
      setFallback(true);
    }

    function restored() {
      renderer = createRenderer(canvas, slides, refresh);
      refresh();
    }

    controls.current = { go, refresh };
    const observer = new ResizeObserver(refresh);
    observer.observe(host);
    host.addEventListener('pointerdown', down);
    host.addEventListener('pointermove', move);
    host.addEventListener('pointerup', up);
    host.addEventListener('pointercancel', up);
    host.addEventListener('lostpointercapture', up);
    canvas.addEventListener('webglcontextlost', lost);
    canvas.addEventListener('webglcontextrestored', restored);
    refresh();
    return () => {
      controls.current = null;
      if (drag) host.style.cursor = latest.current.draggable ? 'grab' : '';
      observer.disconnect();
      nearby.disconnect();
      host.removeEventListener('pointerdown', down);
      host.removeEventListener('pointermove', move);
      host.removeEventListener('pointerup', up);
      host.removeEventListener('pointercancel', up);
      host.removeEventListener('lostpointercapture', up);
      canvas.removeEventListener('webglcontextlost', lost);
      canvas.removeEventListener('webglcontextrestored', restored);
      cancelAnimationFrame(frame);
      renderer?.dispose();
    };
  }, [playlist, count]);

  if (!count) return null;
  const item = items[index] ?? items[start];
  const canDrag = draggable && count > 1;

  return (
    <div
      ref={root}
      className={`liquid-drag ${className}`}
      role="region"
      aria-label={ariaLabel}
      aria-roledescription="carousel"
      tabIndex={keyboard && count > 1 ? 0 : undefined}
      onKeyDown={e => {
        if (!keyboard || count < 2 || e.altKey || e.ctrlKey || e.metaKey || e.repeat) return;
        if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') {
          e.preventDefault();
          controls.current?.go(e.key === 'ArrowRight' ? 1 : -1);
        }
      }}
      style={{
        touchAction: canDrag ? 'pan-y pinch-zoom' : 'auto',
        cursor: canDrag ? 'grab' : undefined,
        ...style
      }}
    >
      <canvas
        ref={surface}
        aria-hidden="true"
        className="liquid-drag__canvas"
        style={{ visibility: fallback ? 'hidden' : 'visible' }}
      />
      {fallback && (
        <div className="liquid-drag__fallback" aria-hidden="true">
          <img
            alt=""
            src={item.image}
            loading="lazy"
            draggable={false}
            style={{ objectPosition: `${(item.focus ?? 0.5) * 100}% 10%` }}
          />
        </div>
      )}
      <span className="liquid-drag__status" aria-live="polite" aria-atomic="true">
        {index + 1} / {count}. {item.alt}
      </span>
      {showArrows && count > 1 && (
        <>
          <button
            type="button"
            className="liquid-drag__arrow liquid-drag__prev"
            aria-label={previousLabel}
            disabled={!loop && index === 0}
            onClick={() => controls.current?.go(-1)}
          >
            <Arrow back />
          </button>
          <button
            type="button"
            className="liquid-drag__arrow"
            aria-label={nextLabel}
            disabled={!loop && index === count - 1}
            onClick={() => controls.current?.go(1)}
          >
            <Arrow />
          </button>
        </>
      )}
    </div>
  );
}
