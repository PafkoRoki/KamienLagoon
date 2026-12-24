// Ciemna szklana tafla, która odpływa w lewo i zagina na krawędzi zdjęcie główne.
// Krawędź, załamanie i błyski jak w Liquid Drag (reactbits.dev), ale tło za taflą jest przezroczyste:
// szkło rysuje kopię zdjęcia tylko przy krawędzi, dalej widać prawdziwą stronę.

import { GOLDEN, liquidShape } from "./liquidShape";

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
uniform sampler2D logo, photo;
uniform vec4 logoBox, frame;
uniform vec3 crop;
uniform float aspect, progress, velocity;
uniform bool wide;

const vec3 NAVY = vec3(0.027, 0.114, 0.141);
const vec3 PAGE = vec3(0.953, 0.957, 0.945);

const float CENTRE = ${GOLDEN};
const float SEED = 5.6;
${liquidShape}
// tafla z logo; logo lekko wyprzedza krawędź, jak przedmioty w Liquid Drag
vec3 pane(vec2 p, float split) {
  vec2 light = (p - vec2(0.5 - progress * 0.2, 0.42)) * vec2(aspect, 1.0);
  vec3 color = NAVY + 0.05 * exp(-2.55 * dot(light, light));
  vec2 q = (p + vec2(progress * 0.26, 0.0) - logoBox.xy) / logoBox.zw;
  float s = split / logoBox.z;
  vec3 mark = vec3(texture(logo, q - vec2(s, 0.0)).a, texture(logo, q).a, texture(logo, q + vec2(s, 0.0)).a);
  return mix(color, vec3(1.0), mark);
}

// zdjęcie główne dokładnie tam, gdzie leży na stronie, z tym samym przyciemnieniem co w 1_Hero.css
vec3 hero(vec2 p, float split) {
  vec2 f = (p - frame.xy) / frame.zw;
  vec2 view = frame.zw * vec2(aspect, 1.0);
  float shape = view.x / view.y;
  vec2 cover = shape > crop.x ? vec2(1.0, crop.x / shape) : vec2(shape / crop.x, 1.0);
  vec2 i = crop.yz * (1.0 - cover) + f * cover;
  vec3 color = vec3(texture(photo, i - vec2(split, 0.0)).r, texture(photo, i).g, texture(photo, i + vec2(split, 0.0)).b);
  float up = 1.0 - f.y;
  if (wide) {
    float r = length(vec2(f.x / 0.78, up / 0.82));
    color = mix(color, NAVY, r < 0.5 ? mix(0.9, 0.68, r * 2.0) : 0.68 * max(0.0, 2.0 - r * 2.0));
    color = mix(color, NAVY, 0.6 * max(0.0, 1.0 - up / 0.3));
  } else {
    color = mix(color, NAVY, up < 0.35 ? mix(0.88, 0.62, up / 0.35) : 0.62 * max(0.0, 1.0 - (up - 0.35) / 0.37));
  }
  vec2 inside = step(vec2(0.0), f) * step(f, vec2(1.0));
  return mix(PAGE, color, inside.x * inside.y);
}

void main() {
  float amount = smoothstep(0.0, 0.18, min(progress, 1.0 - progress));
  float speed = clamp(velocity, -3.0, 3.0);
  float y = uv.y - CENTRE;
  float bow = bulge(uv.y, CENTRE);
  float edge = 1.125 - 1.25 * progress
    + amount * (ripple(uv.y, SEED) + 0.035 * speed - tanh(speed * 0.62) * (0.2 * bow - 0.055 * echo(uv.y, CENTRE)));
  float d = uv.x - edge;
  float w = 1.0 + 0.08 * sin(uv.y * 5.4 - progress * 4.0) - 0.16 * bow;
  float x = d / w;
  float lens = bell(x * (14.0 + 2.0 * bow));
  float band = bell(x * 6.2);
  vec2 p = uv;
  p.x += (x * 1.22 * lens - 0.004 * sin(x * 48.0) * band + 0.012 * speed * band) * amount;
  p.y += (y * 0.023 * lens + 0.013 * sin(uv.y * 7.5 + x * 21.0) * band) * amount;
  float split = (0.006 * lens + 0.0018 * band) * amount;

  float open = smoothstep(-0.014, 0.014, d);
  float glass = smoothstep(0.02, 0.4, band) * amount;
  float cover = mix(1.0, glass, open);
  vec3 color = vec3(0.0);
  if (cover > 0.0) color = mix(pane(p, split), hero(p, split), open);

  float ridge = x + 0.008 + 1.3 * ripple(uv.y, SEED + 1.9);
  float glint = smoothstep(-1.25, 1.25, speed);
  float gleam = 0.19 * bell(ridge * 63.0) + 0.095 * bell(ridge * 34.0);
  gleam += mix(0.23, 0.035, glint) * bell((ridge + 0.083) * 90.0);
  gleam += mix(0.052, 0.223, glint) * bell((ridge - 0.134) * 92.0);
  gleam += 0.075 * bell((ridge - 0.207) * 52.0) + 0.061 * bell((ridge + 0.174) * 44.0);
  color += amount * (gleam * (1.0 - color * 0.62) + 0.13 * band * (0.53 - color));
  fragColor = vec4(clamp(color, 0.0, 1.0) * cover, cover);
}`;

type Parts = { logo: HTMLImageElement; photo: HTMLImageElement };

/** Zwraca funkcję rysującą taflę dla postępu 0-1 albo null, gdy WebGL jest niedostępny. */
export function createLiquidCurtain(canvas: HTMLCanvasElement, { logo, photo }: Parts) {
  const gl = canvas.getContext("webgl2", { alpha: true, premultipliedAlpha: true, antialias: false, depth: false });
  if (!gl) return null;

  const program = gl.createProgram();
  for (const [type, source] of [
    [gl.VERTEX_SHADER, vertex],
    [gl.FRAGMENT_SHADER, fragment],
  ] as const) {
    const shader = gl.createShader(type)!;
    gl.shaderSource(shader, source);
    gl.compileShader(shader);
    gl.attachShader(program, shader);
  }
  gl.linkProgram(program);
  if (!gl.getProgramParameter(program, gl.LINK_STATUS)) return null;
  gl.useProgram(program);

  const at = (name: string) => gl.getUniformLocation(program, name);

  const place = logo.getBoundingClientRect();
  const dpr = Math.min(window.devicePixelRatio || 1, 1.5);
  // logo z marginesem, żeby przezroczysta krawędź tekstury nie rozciągała się na całą taflę
  const mark = document.createElement("canvas");
  mark.width = Math.ceil(place.width * 1.2 * 2 * dpr);
  mark.height = Math.ceil(place.height * 1.2 * 2 * dpr);
  const pen = mark.getContext("2d")!;
  pen.drawImage(logo, mark.width / 12, mark.height / 12, mark.width / 1.2, mark.height / 1.2);

  [mark, photo].forEach((source, unit) => {
    gl.activeTexture(gl.TEXTURE0 + unit);
    gl.bindTexture(gl.TEXTURE_2D, gl.createTexture());
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, source);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
    gl.generateMipmap(gl.TEXTURE_2D);
  });
  gl.uniform1i(at("logo"), 0);
  gl.uniform1i(at("photo"), 1);

  const [cropX, cropY] = getComputedStyle(photo)
    .objectPosition.split(" ")
    .map((value) => parseFloat(value) / 100);
  gl.uniform3f(at("crop"), photo.naturalWidth / photo.naturalHeight, cropX, cropY);

  const uniforms = {
    aspect: at("aspect"),
    progress: at("progress"),
    velocity: at("velocity"),
    logoBox: at("logoBox"),
    frame: at("frame"),
    wide: at("wide"),
  };

  return (progress: number, velocity: number) => {
    const width = canvas.clientWidth;
    const height = canvas.clientHeight;
    const w = Math.round(width * dpr);
    const h = Math.round(height * dpr);
    if (canvas.width !== w || canvas.height !== h) {
      canvas.width = w;
      canvas.height = h;
      gl.viewport(0, 0, w, h);
    }
    const frame = photo.getBoundingClientRect(); // na bieżąco, bo strona może się w tym czasie przewinąć
    gl.uniform4f(uniforms.frame, frame.left / width, frame.top / height, frame.width / width, frame.height / height);
    gl.uniform4f(
      uniforms.logoBox,
      (place.left - place.width * 0.1) / width,
      (place.top - place.height * 0.1) / height,
      (place.width * 1.2) / width,
      (place.height * 1.2) / height,
    );
    gl.uniform1i(uniforms.wide, width > 700 ? 1 : 0);
    gl.uniform1f(uniforms.aspect, width / height);
    gl.uniform1f(uniforms.progress, progress);
    gl.uniform1f(uniforms.velocity, velocity);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
  };
}
