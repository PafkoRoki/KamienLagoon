import { Suspense, useEffect, useLayoutEffect, useMemo, useRef } from "react";
import { Canvas, useFrame, useLoader, useThree, type ThreeEvent } from "@react-three/fiber";
import { Line, OrbitControls } from "@react-three/drei";
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";

import modelUrl from "../assets/model/lagoon.glb?url";
import asphaltTexture from "../assets/model/faktura-asfalt.webp";
import paverTexture from "../assets/model/faktura-kostka.webp";
import groundNow from "../assets/model/teren-obecny.webp";
import groundPlan from "../assets/model/teren-projekt.webp";
import waterShore from "../assets/model/woda-glebia.webp";
import waterWaves from "../assets/model/woda-fale.webp";
import scene from "../assets/model/scena.json";
import { createWater } from "../lib/water";
import { zoning, type ZoneId } from "../lib/zoning";

export type ModelMode = "now" | "plan" | "limits";

type SiteModelProps = {
  mode: ModelMode;
  selected: ZoneId | null;
  onSelect: (zone: ZoneId | null) => void;
  onReady: () => void;
};

// Układ: 1 jednostka = 1 m, x = wschód, z = południe, y = wysokość n.p.m.
const zones = scene.zones as { id: ZoneId; poly: [number, number][] }[];
const limits = scene.limits as { id: ZoneId; h: number; base: number; poly: [number, number][] }[];
const SUN: [number, number, number] = [-420, 520, 330];
/** Obrysy i bryły limitów: widzi je kamera, ale nie odbijają się w wodzie. */
const OVERLAY = 1;
// ulica Żółcińska: oś istniejącej jezdni [x, północ, wysokość]
const road = (scene.road as [number, number, number][]).map(([x, north, y]) => [x, y + 1.5, -north] as [number, number, number]);
const ROAD_COLOR = "#ffc24a";
const WAVE_FRAME = 1000 / 30;
const colors = Object.fromEntries(zoning.map(({ id, color }) => [id, color])) as Record<ZoneId, string>;

function zoneAt(x: number, north: number): ZoneId | null {
  const inside = (poly: [number, number][]) => {
    let result = false;
    for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
      const [xi, yi] = poly[i];
      const [xj, yj] = poly[j];
      if (yi > north !== yj > north && x < ((xj - xi) * (north - yi)) / (yj - yi) + xi) result = !result;
    }
    return result;
  };
  return zones.find(({ poly }) => inside(poly))?.id ?? null;
}

function Trees({ data }: { data: number[] }) {
  const ref = useRef<THREE.InstancedMesh>(null);
  const invalidate = useThree((state) => state.invalidate);
  const count = data.length / 4;

  useLayoutEffect(() => {
    const mesh = ref.current;
    if (!mesh) return;
    const matrix = new THREE.Matrix4();
    const color = new THREE.Color();

    for (let i = 0; i < count; i++) {
      const [x, north, ground, height] = data.slice(i * 4, i * 4 + 4);
      matrix.makeScale(height * 0.33, height * 0.48, height * 0.33);
      matrix.setPosition(x, ground + height * 0.52, -north);
      mesh.setMatrixAt(i, matrix);
      // lekka zmienność zieleni, zawsze taka sama dla danego drzewa
      mesh.setColorAt(i, color.setHSL(0.25 + (i % 7) * 0.006, 0.34, 0.2 + (i % 5) * 0.018));
    }
    mesh.instanceMatrix.needsUpdate = true;
    if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
    mesh.computeBoundingSphere();
    invalidate();
  }, [count, data, invalidate]);

  return (
    <instancedMesh ref={ref} args={[undefined, undefined, count]} castShadow raycast={() => null}>
      <icosahedronGeometry args={[1, 1]} />
      <meshStandardMaterial roughness={1} />
    </instancedMesh>
  );
}

/** Szpalery wzdłuż ulic: równe, uformowane korony na pniach. */
function StreetTrees({ data }: { data: number[] }) {
  const crowns = useRef<THREE.InstancedMesh>(null);
  const trunks = useRef<THREE.InstancedMesh>(null);
  const invalidate = useThree((state) => state.invalidate);
  const count = data.length / 4;

  useLayoutEffect(() => {
    if (!crowns.current || !trunks.current) return;
    const matrix = new THREE.Matrix4();
    const color = new THREE.Color();
    for (let i = 0; i < count; i++) {
      const [x, north, ground, height] = data.slice(i * 4, i * 4 + 4);
      matrix.makeScale(height * 0.25, height * 0.36, height * 0.25).setPosition(x, ground + height * 0.64, -north);
      crowns.current.setMatrixAt(i, matrix);
      crowns.current.setColorAt(i, color.setHSL(0.235 + (i % 3) * 0.004, 0.42, 0.25 + (i % 4) * 0.01));
      matrix.makeScale(height * 0.02, height * 0.36, height * 0.02).setPosition(x, ground + height * 0.18, -north);
      trunks.current.setMatrixAt(i, matrix);
    }
    for (const mesh of [crowns.current, trunks.current]) {
      mesh.instanceMatrix.needsUpdate = true;
      mesh.computeBoundingSphere();
    }
    if (crowns.current.instanceColor) crowns.current.instanceColor.needsUpdate = true;
    invalidate();
  }, [count, data, invalidate]);

  return (
    <>
      <instancedMesh ref={crowns} args={[undefined, undefined, count]} castShadow raycast={() => null}>
        <icosahedronGeometry args={[1, 1]} />
        <meshStandardMaterial roughness={1} />
      </instancedMesh>
      <instancedMesh ref={trunks} args={[undefined, undefined, count]} raycast={() => null}>
        <cylinderGeometry args={[1, 1, 1, 5]} />
        <meshStandardMaterial color="#6d5a48" roughness={1} />
      </instancedMesh>
    </>
  );
}

type Boat = [type: string, x: number, north: number, heading: number, scale: number, color: string];

const fleet = scene.boats as Boat[];
const boats = [...new Set(fleet.map(([type]) => type))].map((type) => [type, fleet.filter((boat) => boat[0] === type)] as const);

/** Łodzie jednego typu: kadłub w kolorze danej łodzi, reszta (pokład, kabina, żagle) w kolorach z modelu. */
function BoatType({ type, list, nodes }: { type: string; list: Boat[]; nodes: Record<string, THREE.Mesh> }) {
  const hull = useRef<THREE.InstancedMesh>(null);
  const rest = useRef<THREE.InstancedMesh>(null);
  const invalidate = useThree((state) => state.invalidate);

  useLayoutEffect(() => {
    if (!hull.current || !rest.current) return;
    const place = new THREE.Object3D();
    place.rotation.order = "YXZ";
    const color = new THREE.Color();
    for (const [i, [, x, north, heading, scale, paint]] of list.entries()) {
      place.position.set(x, 0, -north);
      // płynące pod żaglami są lekko przechylone od wiatru
      place.rotation.set(type === "zagle" || type === "mala" ? 0.14 : 0, heading, 0);
      place.scale.setScalar(scale);
      place.updateMatrix();
      hull.current.setMatrixAt(i, place.matrix);
      hull.current.setColorAt(i, color.set(paint));
      rest.current.setMatrixAt(i, place.matrix);
    }
    for (const mesh of [hull.current, rest.current]) {
      mesh.instanceMatrix.needsUpdate = true;
      mesh.computeBoundingSphere();
    }
    if (hull.current.instanceColor) hull.current.instanceColor.needsUpdate = true;
    invalidate();
  }, [invalidate, list, type]);

  return (
    <>
      <instancedMesh
        ref={hull}
        args={[nodes[`lodz_${type}_kadlub`].geometry, undefined, list.length]}
        castShadow
        raycast={() => null}
      >
        <meshStandardMaterial roughness={0.45} flatShading side={THREE.DoubleSide} />
      </instancedMesh>
      <instancedMesh
        ref={rest}
        args={[nodes[`lodz_${type}_reszta`].geometry, undefined, list.length]}
        castShadow
        raycast={() => null}
      >
        <meshStandardMaterial vertexColors roughness={0.7} flatShading side={THREE.DoubleSide} />
      </instancedMesh>
    </>
  );
}

function Limit({ limit, active, dimmed }: { limit: (typeof limits)[number]; active: boolean; dimmed: boolean }) {
  const [geometry, edges] = useMemo(() => {
    const shape = new THREE.Shape(limit.poly.map(([x, north]) => new THREE.Vector2(x, north)));
    const solid = new THREE.ExtrudeGeometry(shape, { depth: limit.h, bevelEnabled: false });
    solid.rotateX(-Math.PI / 2);
    return [solid, new THREE.EdgesGeometry(solid, 25)];
  }, [limit]);

  return (
    <group position-y={limit.base}>
      <mesh geometry={geometry} layers={OVERLAY} raycast={() => null} renderOrder={2}>
        <meshBasicMaterial
          color={colors[limit.id]}
          transparent
          opacity={active ? 0.5 : dimmed ? 0.24 : 0.34}
          depthWrite={false}
          toneMapped={false}
        />
      </mesh>
      <lineSegments geometry={edges} layers={OVERLAY} raycast={() => null} renderOrder={3}>
        <lineBasicMaterial color="#102a32" transparent opacity={dimmed ? 0.35 : 0.7} />
      </lineSegments>
    </group>
  );
}

/** Nawierzchnie z podziału działek. `tile` to bok powtarzalnej faktury w metrach. */
type Surface = { id: string; color: string; texture?: "asphalt" | "pavers"; tile?: number };

/** Istniejąca jezdnia ulicy Żółcińskiej, widoczna także w stanie obecnym. */
const existingRoad: Surface[] = [{ id: "zolcinska", color: "#8b8984", texture: "asphalt", tile: 5 }];

const surfaces: Surface[] = [
  { id: "lacznik", color: "#74777a", texture: "asphalt", tile: 5 },
  { id: "jezdnia", color: "#74777a", texture: "asphalt", tile: 5 },
  { id: "znaki", color: "#f4f3ee" },
  { id: "kraweznik", color: "#dedcd4" },
  { id: "chodnik", color: "#d3c9b8", texture: "pavers", tile: 1.6 },
  { id: "opaska", color: "#d9d6cd", texture: "pavers", tile: 1.6 },
  { id: "podworze", color: "#c3b49c", texture: "pavers", tile: 1.6 },
  // mini ronda: przejezdna wyspa środkowa z kostki i wyspy dzielące na wlotach
  { id: "pierscien", color: "#b5745a", texture: "pavers", tile: 1.6 },
  { id: "wyspa", color: "#cfcabd", texture: "pavers", tile: 1.6 },
  { id: "faktura", color: "#e2b93b" },
  { id: "rabata", color: "#7d9c4c" },
  { id: "obrzeze", color: "#c2bdaf" },
];

function Surfaces({ nodes, list }: { nodes: Record<string, THREE.Mesh>; list: Surface[] }) {
  const [asphalt, pavers] = useLoader(THREE.TextureLoader, [asphaltTexture, paverTexture]);

  const items = useMemo(() => {
    const textures = { asphalt, pavers };
    return list.map(({ id, color, texture, tile = 1 }) => {
      const geometry = nodes[`droga_${id}`].geometry.clone();
      const position = geometry.getAttribute("position");
      const uv = new Float32Array(position.count * 2);
      for (let i = 0; i < position.count; i++) {
        uv[i * 2] = position.getX(i) / tile;
        uv[i * 2 + 1] = position.getZ(i) / tile;
      }
      geometry.setAttribute("uv", new THREE.BufferAttribute(uv, 2));

      let map: THREE.Texture | null = null;
      if (texture) {
        map = textures[texture].clone();
        map.wrapS = map.wrapT = THREE.RepeatWrapping;
        map.colorSpace = THREE.SRGBColorSpace;
        map.anisotropy = 8;
      }
      return { id, color, geometry, map };
    });
  }, [asphalt, list, nodes, pavers]);

  return items.map(({ id, color, geometry, map }) => (
    <mesh key={id} geometry={geometry} receiveShadow>
      <meshStandardMaterial
        color={color}
        map={map}
        roughness={0.95}
        flatShading
        polygonOffset={id === "znaki"}
        polygonOffsetFactor={-2}
        polygonOffsetUnits={-2}
      />
    </mesh>
  ));
}

/** Tafla zalewu. Fale ruszają się tylko, gdy model widać na ekranie i system nie prosi o ograniczenie ruchu. */
function LagoonSurface({ mode }: { mode: ModelMode }) {
  const [waves, shore] = useLoader(THREE.TextureLoader, [waterWaves, waterShore]);
  const canvas = useThree((state) => state.gl.domElement);
  const invalidate = useThree((state) => state.invalidate);
  const changed = useRef(true);
  const water = useMemo(() => createWater(waves, shore, SUN, window.innerWidth < 700 ? 512 : 1024), [waves, shore]);

  useEffect(() => () => water.dispose(), [water]);

  useEffect(() => {
    changed.current = true;
    invalidate();
  }, [mode, invalidate]);

  useEffect(() => {
    const still = window.matchMedia("(prefers-reduced-motion: reduce)");
    let timer = 0;
    let visible = false;
    const update = () => {
      window.clearInterval(timer);
      timer = visible && !still.matches ? window.setInterval(() => invalidate(), WAVE_FRAME) : 0;
    };
    const observer = new IntersectionObserver(([entry]) => {
      visible = entry.isIntersecting;
      update();
    });
    observer.observe(canvas);
    still.addEventListener("change", update);
    return () => {
      window.clearInterval(timer);
      observer.disconnect();
      still.removeEventListener("change", update);
    };
  }, [canvas, invalidate]);

  useFrame(({ gl, clock }) => {
    // cienie i odbicie liczymy od nowa tylko po zmianie widoku, nie w każdej klatce fal
    if (changed.current) {
      gl.shadowMap.needsUpdate = true;
      water.refresh();
      changed.current = false;
    }
    water.setTime(clock.elapsedTime);
  });

  return <primitive object={water.mesh} />;
}

function Scene({ mode, selected, onSelect, onReady }: SiteModelProps) {
  const { nodes } = useLoader(GLTFLoader, modelUrl) as unknown as { nodes: Record<string, THREE.Mesh> };
  const [textureNow, texturePlan] = useLoader(THREE.TextureLoader, [groundNow, groundPlan]);
  const invalidate = useThree((state) => state.invalidate);

  const [mapNow, mapPlan] = useMemo(
    () =>
      [textureNow, texturePlan].map((source) => {
        const map = source.clone();
        map.flipY = false; // tak są zapisane współrzędne w glTF
        map.colorSpace = THREE.SRGBColorSpace;
        map.anisotropy = 8;
        return map;
      }),
    [textureNow, texturePlan],
  );

  // plik nie zawiera normalnych (jest o połowę lżejszy), więc gładkie cieniowanie terenu liczymy tutaj
  const ground = useMemo(() => {
    const smooth = (name: string) => {
      const geometry = nodes[name].geometry.clone();
      geometry.computeVertexNormals();
      return geometry;
    };
    return { around: smooth("teren"), now: smooth("teren_srodek"),
      nowLinks: smooth("teren_lacznik"), plan: smooth("trawnik") };
  }, [nodes]);

  const buildings = useMemo(
    () =>
      zones.flatMap(({ id }) => {
        const object = nodes[`zabudowa_${id}`] as THREE.Object3D | undefined;
        if (!object) return [];
        object.traverse((child) => {
          child.castShadow = true;
          child.receiveShadow = true;
        });
        return [{ id, object }];
      }),
    [nodes],
  );

  const footbridge = useMemo(() => {
    const object = nodes.kladka as THREE.Object3D;
    object.traverse((child) => {
      child.castShadow = true;
      child.receiveShadow = true;
    });
    return object;
  }, [nodes]);

  useEffect(() => {
    invalidate();
  }, [mode, selected, invalidate]);

  useEffect(onReady, [onReady]);

  // kliknięcie to nie przeciągnięcie kamery
  const isClick = (event: ThreeEvent<MouseEvent>) => event.delta < 6;
  const outline = zones.find(({ id }) => id === selected)?.poly;

  return (
    <>
      <group
        onClick={(event) => {
          if (!isClick(event)) return;
          event.stopPropagation();
          onSelect(zoneAt(event.point.x, -event.point.z));
        }}
      >
        <mesh geometry={ground.around} receiveShadow>
          <meshStandardMaterial map={mode === "now" ? mapNow : mapPlan} roughness={1} />
        </mesh>
        {mode === "now" ? (
          [ground.now, ground.nowLinks].map((geometry) => (
            <mesh key={geometry.uuid} geometry={geometry} receiveShadow>
              <meshStandardMaterial map={mapNow} roughness={1} />
            </mesh>
          ))
        ) : (
          <>
            <mesh geometry={ground.plan} receiveShadow>
              <meshStandardMaterial map={mapPlan} roughness={1} />
            </mesh>
            <Surfaces nodes={nodes} list={surfaces} />
            {/* boiska, place zabaw, park i ścieżki: kolory zapisane w modelu */}
            <mesh geometry={nodes.rekreacja_teren.geometry} receiveShadow>
              <meshStandardMaterial vertexColors roughness={0.95} flatShading />
            </mesh>
          </>
        )}
        <Surfaces nodes={nodes} list={existingRoad} />
      </group>
      <mesh geometry={nodes.cokol.geometry} raycast={() => null}>
        <meshStandardMaterial color="#d9d6cc" roughness={1} side={THREE.DoubleSide} />
      </mesh>
      <LagoonSurface mode={mode} />

      {/* istniejąca kładka do Kamienia Pomorskiego, widoczna we wszystkich widokach */}
      <primitive object={footbridge} />

      <group visible={mode !== "now"}>
        <mesh geometry={nodes.molo.geometry} material={nodes.molo.material} castShadow raycast={() => null} />
        {/* ogrodzenia działek z domami, żywopłoty, znaki i latarnie przy ulicach, wyposażenie terenów rekreacyjnych */}
        {["detale_ogrodzenia", "detale_ulica", "rekreacja"].map((name) => (
          <mesh key={name} geometry={nodes[name].geometry} castShadow raycast={() => null}>
            <meshStandardMaterial vertexColors roughness={0.85} flatShading side={THREE.DoubleSide} />
          </mesh>
        ))}
        <StreetTrees data={scene.treesStreet} />
        {boats.map(([type, list]) => (
          <BoatType key={type} type={type} list={list} nodes={nodes} />
        ))}
        {buildings.map(({ id, object }) => (
          <primitive
            key={id}
            object={object}
            onClick={(event: ThreeEvent<MouseEvent>) => {
              if (mode === "now" || !isClick(event)) return;
              event.stopPropagation();
              onSelect(id);
            }}
          />
        ))}
      </group>

      <Trees key={mode === "now" ? "now" : "plan"} data={mode === "now" ? scene.treesNow : scene.treesPlan} />

      {mode === "limits" &&
        limits.map((limit, index) => (
          <Limit
            key={index}
            limit={limit}
            active={selected === limit.id}
            dimmed={selected !== null && selected !== limit.id}
          />
        ))}

      <Line
        layers={OVERLAY}
        points={[...scene.site, scene.site[0]].map(([x, north]) => [x, 3, -north] as [number, number, number])}
        color="#ffffff"
        lineWidth={1.5}
        transparent
        opacity={0.8}
        raycast={() => null}
      />
      {/* wyróżniona ulica Żółcińska */}
      <Line
        layers={OVERLAY}
        points={road}
        color={ROAD_COLOR}
        lineWidth={3}
        depthTest={false}
        renderOrder={3}
        raycast={() => null}
      />
      {outline && (
        <Line
          layers={OVERLAY}
          points={[...outline, outline[0]].map(([x, north]) => [x, 3, -north] as [number, number, number])}
          color={selected ? colors[selected] : "#ffffff"}
          lineWidth={5}
          depthTest={false}
          renderOrder={4}
          raycast={() => null}
        />
      )}
    </>
  );
}

/** Kółko przybliża dopiero po kliknięciu modelu, a pionowy ruch palca przewija stronę (touch-action w CSS). */
function Controls() {
  const gl = useThree((state) => state.gl);
  const ref = useRef<React.ComponentRef<typeof OrbitControls>>(null);

  useEffect(() => {
    const canvas = gl.domElement;
    const controls = ref.current;
    if (!controls) return;
    const setZoom = (enabled: boolean) => () => {
      controls.enableZoom = enabled;
    };
    const enable = setZoom(true);
    const disable = setZoom(false);
    canvas.addEventListener("pointerdown", enable, { capture: true });
    canvas.addEventListener("pointerleave", disable);
    return () => {
      canvas.removeEventListener("pointerdown", enable, { capture: true });
      canvas.removeEventListener("pointerleave", disable);
    };
  }, [gl]);

  return (
    <OrbitControls
      ref={ref}
      target={[-40, 0, 110]}
      enableZoom={false}
      zoomToCursor
      screenSpacePanning={false}
      enableDamping
      minDistance={70}
      maxDistance={1500}
      maxPolarAngle={1.45}
    />
  );
}

export default function SiteModel(props: SiteModelProps) {
  // w wąskiej, pionowej ramce kamera musi stać dalej, żeby objąć cały teren
  const distance = window.innerWidth < 700 ? 1.8 : 1.15;

  return (
    <Canvas
      shadows="percentage"
      frameloop="demand"
      dpr={[1, 2]}
      camera={{ position: [-40 - 410 * distance, 370 * distance, 110 + 620 * distance], fov: 36, near: 5, far: 5000 }}
      gl={{ antialias: true }}
      onCreated={({ gl, camera }) => {
        gl.shadowMap.autoUpdate = false;
        camera.layers.enable(OVERLAY);
      }}
    >
      <color attach="background" args={["#dde5e7"]} />
      <hemisphereLight args={["#eaf3ff", "#8b8f78", 1.5]} />
      <directionalLight
        position={SUN}
        intensity={2.6}
        color="#fff1dc"
        castShadow
        shadow-mapSize={[4096, 4096]}
        shadow-camera-left={-620}
        shadow-camera-right={620}
        shadow-camera-top={620}
        shadow-camera-bottom={-620}
        shadow-camera-near={10}
        shadow-camera-far={1700}
        shadow-bias={-0.0006}
        shadow-normalBias={0.6}
      />
      <Suspense fallback={null}>
        <Scene {...props} />
      </Suspense>
      <Controls />
    </Canvas>
  );
}
