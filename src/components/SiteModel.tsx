import { Suspense, useCallback, useEffect, useLayoutEffect, useMemo, useRef, useState } from "react";
import { Canvas, useFrame, useLoader, useThree, type ThreeEvent } from "@react-three/fiber";
import { Line, OrbitControls } from "@react-three/drei";
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/examples/jsm/libs/meshopt_decoder.module.js";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";

import modelUrl from "../assets/model/lagoon.glb?url";
import aroundUrl from "../assets/model/okolica.glb?url";
import groundAround from "../assets/model/teren-okolica.webp";
import around from "../assets/model/okolica.json";
import panelsUrl from "../assets/model/panele.bin?url";
import asphaltTexture from "../assets/model/faktura-asfalt.webp";
import paverTexture from "../assets/model/faktura-kostka.webp";
import groundNow from "../assets/model/teren-obecny.webp";
import groundPlan from "../assets/model/teren-projekt.webp";
import waterShore from "../assets/model/woda-glebia.webp";
import waterShoreNow from "../assets/model/woda-glebia-obecna.webp";
import waterWaves from "../assets/model/woda-fale.webp";
import scene from "../assets/model/scena.json";
import { buildings, type Building } from "../lib/buildings";
import { grass, planted, shrub, wild } from "../lib/plants";
import { createWater } from "../lib/water";
import { zoning, type ZoneId } from "../lib/zoning";

export type ModelMode = "now" | "plan" | "limits";

type SiteModelProps = {
  mode: ModelMode;
  fullscreen: boolean;
  selected: ZoneId | null;
  building: Building | null;
  /** Kliknięcie budynku albo terenu strefy (wtedy bez budynku). */
  onSelect: (zone: ZoneId | null, building: Building | null) => void;
  onReady: () => void;
};

// Układ: 1 jednostka = 1 m, x = wschód, z = południe, y = wysokość n.p.m.
const zones = scene.zones as { id: ZoneId; poly: [number, number][] }[];
const limits = scene.limits as { id: ZoneId; h: number; base: number; poly: [number, number][] }[];
const SUN: [number, number, number] = [-420, 520, 330];
/** Punkt, na który patrzy kamera: brzeg inwestycji, żeby w kadrze zmieściło się nabrzeże Kamienia Pomorskiego. */
const TARGET: [number, number, number] = [-40, 0, 270];
/** Obrysy i bryły limitów: widzi je kamera, ale nie odbijają się w wodzie. */
const OVERLAY = 1;
// ulica Żółcińska: oś istniejącej jezdni [x, północ, wysokość]
const road = (scene.road as [number, number, number][]).map(([x, north, y]) => [x, y + 1.5, -north] as [number, number, number]);
const ROAD_COLOR = "#ffc24a";
/** Wspólny kolor ścian i paneli, taki jak w pliku modelu. */
const FACADE = new THREE.Color(0.87, 0.845, 0.79);
const WAVE_FRAME = 1000 / 30;
const colors = Object.fromEntries(zoning.map(({ id, color }) => [id, color])) as Record<ZoneId, string>;

/** Ruch wskaźnika w pikselach, od którego kliknięcie jest już obracaniem modelu. */
const CLICK_LIMIT = 6;
/** Siła koloru pod kursorem; po kliknięciu kolor jest pełny. */
const HOVER = 0.45;
const buildingName = (id: number) => `budynek_${String(id).padStart(3, "0")}`;
const tint = ({ zone }: Building, light = 1) => new THREE.Color(colors[zone]).multiplyScalar(light);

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

/** Jeden gatunek jako instancje: `rows` to [x, północ, wysokość gruntu, rozmiar], `tint` barwa kolejnej rośliny. */
type Plant = readonly [x: number, north: number, ground: number, size: number];

function Plants({ geometry, rows, tint, shadow = true }: {
  geometry: THREE.BufferGeometry;
  rows: Plant[];
  tint: (color: THREE.Color, index: number) => THREE.Color;
  shadow?: boolean;
}) {
  const ref = useRef<THREE.InstancedMesh>(null);
  const invalidate = useThree((state) => state.invalidate);

  useLayoutEffect(() => {
    const mesh = ref.current;
    if (!mesh) return;
    const place = new THREE.Object3D();
    const color = new THREE.Color();
    for (const [i, [x, north, ground, size]] of rows.entries()) {
      // obrót i proporcje zmienne, ale zawsze takie same dla danej rośliny
      const wide = size * (0.92 + (i % 5) * 0.04);
      place.position.set(x, ground, -north);
      place.rotation.y = i * 2.4;
      place.scale.set(wide, size, wide);
      place.updateMatrix();
      mesh.setMatrixAt(i, place.matrix);
      mesh.setColorAt(i, tint(color, i));
    }
    mesh.instanceMatrix.needsUpdate = true;
    if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
    mesh.computeBoundingSphere();
    invalidate();
  }, [invalidate, rows, tint]);

  return (
    <instancedMesh ref={ref} args={[geometry, undefined, rows.length]} castShadow={shadow} raycast={() => null}>
      <meshStandardMaterial vertexColors roughness={1} />
    </instancedMesh>
  );
}

/** Zamienia płaską listę liczb na rośliny pogrupowane według rodzaju. */
function group(data: number[], width: number, kinds: number, kind: (row: number[], index: number) => number) {
  const groups = Array.from({ length: kinds }, () => [] as Plant[]);
  for (let i = 0; i < data.length / width; i++) {
    const row = data.slice(i * width, (i + 1) * width);
    groups[kind(row, i)].push([row[0], row[1], row[2], row[3]]);
  }
  return groups;
}

type Tint = (color: THREE.Color, index: number) => THREE.Color;
const hsl = (h: number, s: number, l: number, dh = 0.006, dl = 0.015): Tint => (color, i) =>
  color.setHSL(h + (i % 7) * dh, s, l + (i % 5) * dl);

// istniejące drzewa: przygaszona, ciemna zieleń; co piąte to sosna (zależnie od położenia, więc tak samo w obu widokach)
const pine = ([x, north]: number[]) => (Math.abs(Math.round(x * 3 + north * 7)) % 5 === 0 ? 1 : 0);
const wildNow = group(scene.treesNow, 4, 2, pine);
const wildPlan = group(scene.treesPlan, 4, 2, pine);
const wildTints = [hsl(0.285, 0.34, 0.13, 0.008, 0.015), hsl(0.34, 0.26, 0.14)];
// projektowane: świeża, jasna zieleń w kilku odcieniach
const newTrees = group(scene.treesNew, 5, 4, (row) => row[4]);
const newTints = [hsl(0.245, 0.55, 0.3), hsl(0.29, 0.45, 0.24), hsl(0.265, 0.5, 0.35), hsl(0.245, 0.52, 0.36)];
const streetTrees = group(scene.treesStreet, 4, 1, () => 0);
const shrubs = group(scene.shrubs, 5, 6, (row) => row[4]);
const shrubTints = [
  hsl(0.28, 0.45, 0.24),
  hsl(0.24, 0.45, 0.34),
  hsl(0.32, 0.42, 0.18),
  hsl(0.3, 0.34, 0.36),
  hsl(0.23, 0.42, 0.42),
  hsl(0.26, 0.48, 0.46),
];
const undergrowth = group(scene.undergrowth, 5, 1, () => 0);
const undergrowthTint = hsl(0.26, 0.34, 0.17, 0.01);
const reeds = group(scene.reeds, 4, 1, () => 0);
const reedTint = hsl(0.25, 0.34, 0.27, 0.008, 0.025);

/** Zieleń, która już rośnie: drzewa, podszyt lasu i trzciny nad zalewem. */
function ExistingGreenery({ mode }: { mode: ModelMode }) {
  return (
    <>
      {(mode === "now" ? wildNow : wildPlan).map((rows, kind) => (
        <Plants key={`${mode === "now"}-${kind}`} geometry={wild[kind]} rows={rows} tint={wildTints[kind]} />
      ))}
      <Plants geometry={shrub} rows={undergrowth[0]} tint={undergrowthTint} />
      <Plants geometry={grass} rows={reeds[0]} tint={reedTint} shadow={false} />
    </>
  );
}

/** Zieleń z koncepcji: drzewa ozdobne, szpalery przy ulicach oraz krzewy na rabatach i dachach. */
function PlannedGreenery() {
  return (
    <>
      <Plants geometry={planted[0]} rows={streetTrees[0]} tint={newTints[0]} />
      {newTrees.map((rows, kind) => (
        <Plants key={`drzewo-${kind}`} geometry={planted[kind]} rows={rows} tint={newTints[kind]} />
      ))}
      {shrubs.map((rows, kind) => (
        <Plants key={`krzew-${kind}`} geometry={kind === 4 ? grass : shrub} rows={rows} tint={shrubTints[kind]} />
      ))}
    </>
  );
}

type Boat = [type: string, x: number, north: number, heading: number, scale: number, color: string];

const byType = (list: Boat[]) => [...new Set(list.map(([type]) => type))].map((type) => [type, list.filter((boat) => boat[0] === type)] as const);
const boats = byType(scene.boats as Boat[]);
const townBoats = byType(around.boats as Boat[]);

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

/** Jasne ściany przyjmują kolor strefy, a szkło i dachy ciemnieją, żeby bryła pozostała czytelna. */
const WALLS = ["sciana", "dach"];

const meshesOf = (object: THREE.Object3D) => {
  const list: THREE.Mesh[] = [];
  object.traverse((child) => {
    if ((child as THREE.Mesh).isMesh) list.push(child as THREE.Mesh);
  });
  return list;
};

/** Wszystkie budynki sklejone według materiału: kilka siatek zamiast kilkuset. */
function BuildingMeshes({ nodes }: { nodes: Record<string, THREE.Object3D> }) {
  const merged = useMemo(() => {
    const groups = new Map<THREE.Material, THREE.BufferGeometry[]>();
    for (const { id } of buildings) {
      for (const { geometry, material } of meshesOf(nodes[buildingName(id)])) {
        const list = groups.get(material as THREE.Material) ?? [];
        list.push(geometry);
        groups.set(material as THREE.Material, list);
      }
    }
    return [...groups].map(([material, list]) => ({ material, geometry: mergeGeometries(list) }));
  }, [nodes]);

  return merged.map(({ material, geometry }) => (
    <mesh
      key={material.uuid}
      geometry={geometry}
      material={material}
      // szklane balustrady przepuszczają światło
      castShadow={!material.transparent}
      receiveShadow
      raycast={() => null}
    />
  ));
}

/** Zaznaczony budynek: ta sama siatka narysowana drugi raz, w kolorze strefy. */
function BuildingHighlight({ building, nodes, strength }: {
  building: Building;
  nodes: Record<string, THREE.Object3D>;
  strength: number;
}) {
  const meshes = useMemo(() => meshesOf(nodes[buildingName(building.id)]), [building, nodes]);

  return meshes.map(({ uuid, geometry, material }) => {
    const source = material as THREE.MeshStandardMaterial;
    if (source.transparent) return null;
    const wall = WALLS.includes(source.name);
    return (
      <mesh key={uuid} geometry={geometry} layers={OVERLAY} receiveShadow renderOrder={1} raycast={() => null}>
        <meshStandardMaterial
          color={source.color.clone().lerp(tint(building, wall ? 1 : 0.35), strength * (wall ? 1 : 0.8))}
          roughness={0.9}
          flatShading
          side={source.side}
        />
      </mesh>
    );
  });
}

/** Niewidoczne, proste bryły do trafiania kursorem i palcem. Domy są tak proste, że wystarcza ich własna siatka. */
function BuildingTargets({ nodes, onHover, onPick }: {
  nodes: Record<string, THREE.Object3D>;
  onHover: (building: Building | null) => void;
  onPick: (building: Building) => void;
}) {
  const gl = useThree((state) => state.gl);
  const targets = useMemo(
    () =>
      buildings.flatMap((building) => {
        if (!building.solids) {
          return meshesOf(nodes[buildingName(building.id)]).map(({ geometry }) => ({ building, geometry }));
        }
        return building.solids.map(({ poly, z: [bottom, top] }) => {
          const shape = new THREE.Shape(poly.map(([x, north]) => new THREE.Vector2(x, north)));
          const geometry = new THREE.ExtrudeGeometry(shape, { depth: top - bottom, bevelEnabled: false });
          geometry.rotateX(-Math.PI / 2);
          geometry.translate(0, bottom, 0);
          return { building, geometry };
        });
      }),
    [nodes],
  );

  useEffect(() => {
    const canvas = gl.domElement;
    return () => {
      canvas.style.cursor = "";
    };
  }, [gl]);

  return targets.map(({ building, geometry }, index) => (
    <mesh
      key={index}
      geometry={geometry}
      visible={false}
      onClick={(event) => {
        if (event.delta >= CLICK_LIMIT) return;
        event.stopPropagation();
        onPick(building);
      }}
      onPointerOver={(event) => {
        event.stopPropagation();
        if (event.pointerType !== "mouse" || event.buttons) return;
        gl.domElement.style.cursor = "pointer";
        onHover(building);
      }}
      onPointerOut={() => {
        gl.domElement.style.cursor = "";
        onHover(null);
      }}
    />
  ));
}

/** Panele elewacyjne: tym gęściej, im dłużej na ścianę świeci słońce. Zapis: 6 liczb int16 na panel. */
function Panels({ building, hovered }: { building: Building | null; hovered: Building | null }) {
  const data = useLoader(THREE.FileLoader, panelsUrl, (loader) => loader.setResponseType("arraybuffer")) as ArrayBuffer;
  const invalidate = useThree((state) => state.invalidate);
  const ref = useRef<THREE.InstancedMesh>(null);
  const rows = useMemo(() => new Int16Array(data), [data]);
  const count = rows.length / 6;

  useLayoutEffect(() => {
    const mesh = ref.current;
    if (!mesh) return;
    const place = new THREE.Object3D();
    for (let i = 0; i < count; i++) {
      const [x, north, bottom, height, depth, angle] = rows.subarray(i * 6, i * 6 + 6);
      place.position.set(x / 50, (bottom + height / 2) / 50, -north / 50);
      place.rotation.y = angle / 1000;
      place.scale.set(depth / 100, height / 50, 0.07);
      place.updateMatrix();
      mesh.setMatrixAt(i, place.matrix);
    }
    mesh.instanceMatrix.needsUpdate = true;
    mesh.computeBoundingSphere();
    invalidate();
  }, [count, invalidate, rows]);

  // panele zaznaczonego budynku mają ten sam kolor co jego ściany
  useLayoutEffect(() => {
    const mesh = ref.current;
    if (!mesh) return;
    for (let i = 0; i < count; i++) mesh.setColorAt(i, FACADE);
    for (const [item, strength] of [[hovered, HOVER], [building, 1]] as const) {
      if (!item?.panels) continue;
      const color = FACADE.clone().lerp(tint(item), strength);
      for (let i = item.panels[0]; i < item.panels[1]; i++) mesh.setColorAt(i, color);
    }
    if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
    invalidate();
  }, [building, count, hovered, invalidate]);

  return (
    <instancedMesh ref={ref} args={[undefined, undefined, count]} castShadow receiveShadow raycast={() => null}>
      <boxGeometry />
      <meshStandardMaterial roughness={0.9} />
    </instancedMesh>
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
  // wjazdy do parkingów wielopoziomowych
  { id: "zjazd", color: "#7e8184", texture: "asphalt", tile: 5 },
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
function LagoonSurface({ mode, complete }: { mode: ModelMode; complete: boolean }) {
  const [waves, shorePlan, shoreNow] = useLoader(THREE.TextureLoader, [waterWaves, waterShore, waterShoreNow]);
  // zatoczka z plażą istnieje tylko w koncepcji
  const shore = mode === "now" ? shoreNow : shorePlan;
  const canvas = useThree((state) => state.gl.domElement);
  const invalidate = useThree((state) => state.invalidate);
  const changed = useRef(true);
  const water = useMemo(() => createWater(waves, shore, SUN, window.innerWidth < 700 ? 512 : 1024), [waves, shore]);

  useEffect(() => () => water.dispose(), [water]);

  useEffect(() => {
    changed.current = true;
    invalidate();
  }, [mode, complete, invalidate]);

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

const aroundTrees = group(around.trees, 4, 2, pine);

/** Teren składa się z dwóch siatek. Na ich styku obie dostają te same normalne, więc cieniowanie jest ciągłe. */
function joinSeam(geometry: THREE.BufferGeometry) {
  const position = geometry.getAttribute("position");
  const normal = geometry.getAttribute("normal");
  const seam = around.seam;
  for (let i = 0; i < position.count; i++) {
    const [x, north] = [position.getX(i), -position.getZ(i)];
    if (Math.abs(Math.abs(x) - 700) > 0.05 && Math.abs(Math.abs(north) - 675) > 0.05) continue;
    for (let j = 0; j < seam.length; j += 5) {
      if (Math.abs(seam[j] - x) > 0.05 || Math.abs(seam[j + 1] - north) > 0.05) continue;
      normal.setXYZ(i, seam[j + 2], seam[j + 4], -seam[j + 3]);
      break;
    }
  }
  return geometry;
}

/** Okrąg makiety poza terenem opracowanym szczegółowo: pola, osiedle, nabrzeże i stare miasto w Kamieniu Pomorskim. */
function Surroundings({ nodes, onReady }: { nodes: Record<string, THREE.Mesh>; onReady: () => void }) {
  const { nodes: parts } = useLoader(GLTFLoader, aroundUrl, (loader) => loader.setMeshoptDecoder(MeshoptDecoder)) as unknown as { nodes: Record<string, THREE.Mesh> };
  const source = useLoader(THREE.TextureLoader, groundAround);

  const map = useMemo(() => {
    const texture = source.clone();
    texture.flipY = false;
    texture.colorSpace = THREE.SRGBColorSpace;
    texture.anisotropy = 8;
    return texture;
  }, [source]);

  const ground = useMemo(() => {
    const geometry = parts.okolica_teren.geometry.clone();
    geometry.computeVertexNormals();
    return joinSeam(geometry);
  }, [parts]);

  useEffect(onReady, [onReady]);

  return (
    <>
      <mesh geometry={ground} receiveShadow raycast={() => null}>
        <meshStandardMaterial map={map} roughness={1} />
      </mesh>
      <mesh geometry={parts.okolica_cokol.geometry} raycast={() => null}>
        <meshStandardMaterial color="#d9d6cc" roughness={1} side={THREE.DoubleSide} />
      </mesh>
      {["okolica_miasto", "okolica_katedra", "okolica_pomosty"].map((name) => (
        <mesh key={name} geometry={parts[name].geometry} castShadow receiveShadow raycast={() => null}>
          <meshStandardMaterial vertexColors roughness={0.9} flatShading side={THREE.DoubleSide} />
        </mesh>
      ))}
      {aroundTrees.map((rows, kind) => (
        <Plants key={kind} geometry={wild[kind]} rows={rows} tint={wildTints[kind]} />
      ))}
      {townBoats.map(([type, list]) => (
        <BoatType key={type} type={type} list={list} nodes={nodes} />
      ))}
    </>
  );
}

function Scene({ mode, selected, building, onSelect, onReady }: SiteModelProps) {
  const { nodes } = useLoader(GLTFLoader, modelUrl, (loader) => loader.setMeshoptDecoder(MeshoptDecoder)) as unknown as { nodes: Record<string, THREE.Mesh> };
  const [textureNow, texturePlan] = useLoader(THREE.TextureLoader, [groundNow, groundPlan]);
  const invalidate = useThree((state) => state.invalidate);
  const [hovered, setHovered] = useState<Building | null>(null);
  const [complete, setComplete] = useState(false);
  const showAround = useCallback(() => setComplete(true), []);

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
    return { around: joinSeam(smooth("teren")), now: smooth("teren_srodek"),
      nowLinks: smooth("teren_lacznik"), plan: smooth("trawnik") };
  }, [nodes]);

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
  }, [mode, selected, building, hovered, invalidate]);

  useEffect(onReady, [onReady]);

  // kliknięcie to nie przeciągnięcie kamery
  const isClick = (event: ThreeEvent<MouseEvent>) => event.delta < CLICK_LIMIT;
  // przy zaznaczonym budynku obrys strefy tylko by go zasłaniał
  const outline = building ? undefined : zones.find(({ id }) => id === selected)?.poly;

  return (
    <>
      <group
        onClick={(event) => {
          if (!isClick(event)) return;
          event.stopPropagation();
          onSelect(zoneAt(event.point.x, -event.point.z), null);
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
      <LagoonSurface mode={mode} complete={complete} />

      {/* istniejąca kładka do Kamienia Pomorskiego, widoczna we wszystkich widokach */}
      <primitive object={footbridge} />

      <group visible={mode !== "now"}>
        <mesh geometry={nodes.molo.geometry} material={nodes.molo.material} castShadow raycast={() => null} />
        {/* dachy zielone, rabaty i żywopłoty działek z domami */}
        <mesh geometry={nodes.zielen.geometry} castShadow receiveShadow raycast={() => null}>
          <meshStandardMaterial vertexColors roughness={0.95} flatShading side={THREE.DoubleSide} />
        </mesh>
        {/* ogrodzenia działek z domami, żywopłoty przyuliczne, znaki i latarnie przy ulicach, wyposażenie terenów rekreacyjnych */}
        {["detale_ogrodzenia", "detale_ulica", "rekreacja"].map((name) => (
          <mesh key={name} geometry={nodes[name].geometry} castShadow raycast={() => null}>
            <meshStandardMaterial vertexColors roughness={0.85} flatShading side={THREE.DoubleSide} />
          </mesh>
        ))}
        <PlannedGreenery />
        <Panels building={building} hovered={hovered} />
        {boats.map(([type, list]) => (
          <BoatType key={type} type={type} list={list} nodes={nodes} />
        ))}
        <BuildingMeshes nodes={nodes} />
      </group>

      {mode !== "now" && (
        <>
          {hovered && hovered !== building && (
            <BuildingHighlight building={hovered} nodes={nodes} strength={HOVER} />
          )}
          {building && <BuildingHighlight building={building} nodes={nodes} strength={1} />}
          <BuildingTargets
            nodes={nodes}
            onHover={setHovered}
            // drugie kliknięcie tego samego budynku wraca do całej strefy
            onPick={(item) => onSelect(item.zone, item === building ? null : item)}
          />
        </>
      )}

      <ExistingGreenery mode={mode} />

      {/* dalsze otoczenie wczytuje się po modelu inwestycji i nie opóźnia jego pokazania */}
      <Suspense fallback={null}>
        <Surroundings nodes={nodes} onReady={showAround} />
      </Suspense>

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

/** Poza pełnym ekranem kółko przybliża dopiero po kliknięciu modelu, a pionowy ruch palca przewija stronę (touch-action w CSS). */
function Controls({ fullscreen }: { fullscreen: boolean }) {
  const gl = useThree((state) => state.gl);
  const ref = useRef<React.ComponentRef<typeof OrbitControls>>(null);

  useEffect(() => {
    const canvas = gl.domElement;
    const controls = ref.current;
    if (!controls) return;
    const setZoom = (enabled: boolean) => () => {
      controls.enableZoom = enabled;
    };
    if (fullscreen) {
      controls.enableZoom = true;
      return setZoom(false);
    }
    const enable = setZoom(true);
    const disable = setZoom(false);
    canvas.addEventListener("pointerdown", enable, { capture: true });
    canvas.addEventListener("pointerleave", disable);
    return () => {
      canvas.removeEventListener("pointerdown", enable, { capture: true });
      canvas.removeEventListener("pointerleave", disable);
    };
  }, [fullscreen, gl]);

  return (
    <OrbitControls
      ref={ref}
      target={TARGET}
      enableZoom={false}
      zoomToCursor
      screenSpacePanning={false}
      enableDamping
      minDistance={70}
      maxDistance={2300}
      maxPolarAngle={1.45}
    />
  );
}

export default function SiteModel(props: SiteModelProps) {
  // w wąskiej, pionowej ramce kamera musi stać dalej, żeby objąć cały teren
  const distance = window.innerWidth < 700 ? 2.2 : 1.58;

  return (
    <Canvas
      shadows="percentage"
      frameloop="demand"
      dpr={[1, 2]}
      camera={{ position: [TARGET[0] - 330 * distance, 400 * distance, TARGET[2] + 660 * distance], fov: 36, near: 5, far: 6000 }}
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
        shadow-camera-left={-1010}
        shadow-camera-right={1010}
        shadow-camera-top={1010}
        shadow-camera-bottom={-1010}
        shadow-camera-near={-500}
        shadow-camera-far={1700}
        shadow-bias={-0.0006}
        shadow-normalBias={0.6}
      />
      <Suspense fallback={null}>
        <Scene {...props} />
      </Suspense>
      <Controls fullscreen={props.fullscreen} />
    </Canvas>
  );
}
