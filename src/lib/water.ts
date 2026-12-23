import * as THREE from "three";
import { Water } from "three/examples/jsm/objects/Water.js";

/** Rozmiar makiety w metrach (wschód–zachód, północ–południe). */
const SIZE = [1400, 1350] as const;

const fragmentShader = /* glsl */ `
  uniform sampler2D mirrorSampler;
  uniform sampler2D normalSampler;
  uniform sampler2D shoreSampler;
  uniform float time;
  uniform vec3 sunColor;
  uniform vec3 sunDirection;
  uniform vec3 eye;
  uniform vec3 waterColor;
  uniform vec3 shallowColor;

  varying vec4 mirrorCoord;
  varying vec4 worldPosition;

  #include <common>
  #include <packing>
  #include <bsdfs>
  #include <lights_pars_begin>
  #include <shadowmap_pars_fragment>
  #include <shadowmask_pars_fragment>

  vec2 slope(vec2 uv) {
    return texture2D(normalSampler, uv).xy * 2.0 - 1.0;
  }

  void main() {
    vec2 p = worldPosition.xz;
    vec2 turned = vec2(p.x * 0.82 - p.y * 0.57, p.x * 0.57 + p.y * 0.82);

    // odległość od brzegu w metrach
    float shore = texture2D(shoreSampler, p / vec2(${SIZE[0]}.0, ${SIZE[1]}.0) + 0.5).r;
    shore = shore * shore * 80.0;

    // podmuchy wiatru: pasma gładszej i bardziej zmarszczonej wody
    float gust = slope(turned / vec2(2300.0, 900.0) + time * 0.0006).x + slope(p / 1300.0 - time * 0.0004).y;
    gust = smoothstep(-0.45, 0.45, gust);

    // fale w kilku skalach, przy brzegu spokojniejsze
    vec2 waves =
      slope(p / 19.0 + vec2(time * 0.022, time * 0.014)) * 0.8 +
      slope(turned / 31.0 - vec2(time * 0.012, time * 0.017)) * 0.8 +
      slope(p / 97.0 + vec2(time * 0.005, -time * 0.003)) * 0.45 +
      slope(turned / 310.0 + time * 0.0015) * 0.22;
    waves *= mix(0.35, 1.0, gust) * mix(0.3, 1.0, smoothstep(2.0, 45.0, shore));
    vec3 normal = normalize(vec3(waves.x * 0.24, 1.0, waves.y * 0.24));

    vec3 toEye = eye - worldPosition.xyz;
    float range = length(toEye);
    toEye /= range;

    // odbicie otoczenia, a tam gdzie widać samo tło – niebo ciemniejące ku zenitowi
    vec2 shift = normal.xz * (0.012 + 9.0 / range);
    vec3 mirror = texture2D(mirrorSampler, mirrorCoord.xy / mirrorCoord.w + shift).rgb;
    vec3 ray = reflect(-toEye, normal);
    vec3 sky = mix(vec3(0.74, 0.82, 0.86), vec3(0.27, 0.42, 0.58), pow(clamp(ray.y, 0.0, 1.0), 0.6));
    float isSky = 1.0 - smoothstep(0.02, 0.12, distance(mirror, vec3(0.723, 0.784, 0.799)));
    vec3 reflection = mix(mirror, sky, isSky);

    float facing = max(dot(toEye, normal), 0.0);
    float fresnel = 0.02 + 0.98 * pow(1.0 - facing, 5.0);

    float shadow = getShadowMask();
    float light = max(dot(sunDirection, normal), 0.0);
    vec3 body = mix(shallowColor, waterColor, 1.0 - exp(-shore / 16.0));
    body *= (0.45 + 0.85 * light * mix(0.35, 1.0, shadow)) * mix(1.12, 0.92, gust);

    vec3 halfway = normalize(sunDirection + toEye);
    float glint = pow(max(dot(normal, halfway), 0.0), 420.0) * 1.1 * mix(0.35, 1.0, gust) * shadow;

    // płycizna przepuszcza widok dna i trzcin
    float alpha = max(0.97 * (1.0 - exp(-shore / 3.2)), fresnel) * smoothstep(0.0, 1.6, shore);

    gl_FragColor = vec4(mix(body, reflection, fresnel) + sunColor * glint, alpha);

    #include <tonemapping_fragment>
    #include <colorspace_fragment>
  }
`;

export type LagoonWater = {
  mesh: THREE.Mesh;
  setTime: (seconds: number) => void;
  /** Zawartość sceny się zmieniła, trzeba odświeżyć odbicie. */
  refresh: () => void;
  dispose: () => void;
};

export function createWater(
  waves: THREE.Texture,
  shore: THREE.Texture,
  sun: readonly [number, number, number],
  reflectionSize: number,
): LagoonWater {
  const normals = waves.clone();
  normals.wrapS = normals.wrapT = THREE.RepeatWrapping;
  normals.anisotropy = 8;
  const depth = shore.clone();
  depth.flipY = false;

  const water = new Water(new THREE.PlaneGeometry(...SIZE), {
    textureWidth: reflectionSize,
    textureHeight: reflectionSize,
    waterNormals: normals,
    sunDirection: new THREE.Vector3(...sun).normalize(),
    sunColor: "#fff1dc",
    waterColor: "#31505a",
  });
  const { material } = water;
  material.fragmentShader = fragmentShader;
  material.uniforms.shoreSampler = { value: depth };
  material.uniforms.shallowColor = { value: new THREE.Color("#55695f") };
  material.transparent = true;
  material.depthWrite = false;

  water.rotation.x = -Math.PI / 2;
  water.receiveShadow = true;
  water.renderOrder = -1;
  water.raycast = () => {};

  // Odbicie to drugi render całej sceny, więc liczymy je tylko po ruchu kamery lub zmianie widoku.
  const renderReflection = water.onBeforeRender;
  const lastCamera = new THREE.Matrix4();
  const lastProjection = new THREE.Matrix4();
  let stale = true;
  water.onBeforeRender = function (renderer, scene, camera, ...rest) {
    if (!stale && lastCamera.equals(camera.matrixWorld) && lastProjection.equals(camera.projectionMatrix)) return;
    stale = false;
    lastCamera.copy(camera.matrixWorld);
    lastProjection.copy(camera.projectionMatrix);
    renderReflection.call(this, renderer, scene, camera, ...rest);
  };

  return {
    mesh: water,
    setTime: (seconds) => {
      material.uniforms.time.value = seconds;
    },
    refresh: () => {
      stale = true;
    },
    dispose: () => {
      water.geometry.dispose();
      (material.uniforms.mirrorSampler.value as THREE.Texture).renderTarget?.dispose();
      material.dispose();
      normals.dispose();
      depth.dispose();
    },
  };
}
