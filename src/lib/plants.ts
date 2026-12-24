import * as THREE from "three";
import { mergeGeometries, mergeVertices } from "three/examples/jsm/utils/BufferGeometryUtils.js";

/**
 * Rośliny low poly. Każda bryła ma wysokość 1 i stoi na poziomie 0; skaluje ją dopiero scena.
 * Kolor wierzchołka to jasność (góra jaśniejsza niż spód), a barwę nadaje kolor instancji.
 */
type Part = { width: number; height: number; y: number; x?: number; z?: number; lumps?: number; detail?: number };

function crown({ width, height, y, x = 0, z = 0, lumps = 0, detail = 1 }: Part) {
  const geometry = mergeVertices(new THREE.IcosahedronGeometry(1, detail).deleteAttribute("normal").deleteAttribute("uv"));
  const position = geometry.getAttribute("position");
  const shade = new Float32Array(position.count * 3);
  for (let i = 0; i < position.count; i++) {
    const [px, py, pz] = [position.getX(i), position.getY(i), position.getZ(i)];
    const bump = 1 + lumps * Math.sin(px * 4.1 + y * 9) * Math.cos(pz * 3.7 + x * 7) + lumps * 0.6 * Math.sin(py * 5.3 + pz * 2);
    position.setXYZ(i, px * bump * width + x, py * bump * height + y, pz * bump * width + z);
    shade.fill(0.95 + py * 0.32, i * 3, i * 3 + 3);
  }
  geometry.setAttribute("color", new THREE.BufferAttribute(shade, 3));
  geometry.computeVertexNormals();
  return geometry;
}

/** Barwa instancji mnoży też pień, dlatego jego kolor jest tu odpowiednio przesunięty ku czerwieni. */
function trunk(height: number, radius: number, color: [number, number, number]) {
  const geometry = new THREE.CylinderGeometry(radius * 0.8, radius, height, 5, 1, true).translate(0, height / 2, 0);
  geometry.deleteAttribute("uv");
  const count = geometry.getAttribute("position").count;
  const shade = new Float32Array(count * 3);
  for (let i = 0; i < count; i++) shade.set(color, i * 3);
  geometry.setAttribute("color", new THREE.BufferAttribute(shade, 3));
  return geometry;
}

const BARK: [number, number, number] = [0.7, 0.32, 0.6];

const tuft = () => {
  const blades = [0, 1, 2].map((i) => {
    const blade = new THREE.ConeGeometry(0.2, 1, 3, 1, true).translate(0, 0.5, 0);
    blade.rotateZ(0.28).rotateY((i * Math.PI * 2) / 3 + 0.4);
    blade.deleteAttribute("uv");
    const position = blade.getAttribute("position");
    const shade = new Float32Array(position.count * 3);
    for (let j = 0; j < position.count; j++) shade.fill(0.55 + position.getY(j) * 0.7, j * 3, j * 3 + 3);
    blade.setAttribute("color", new THREE.BufferAttribute(shade, 3));
    return blade;
  });
  return mergeGeometries(blades);
};

/** Zieleń istniejąca: nieregularne korony bez widocznych pni i sosny nad koronami. */
export const wild = [
  mergeGeometries([
    crown({ width: 0.31, height: 0.4, y: 0.42, lumps: 0.13 }),
    crown({ width: 0.25, height: 0.3, y: 0.66, x: 0.07, z: -0.05, lumps: 0.13 }),
    crown({ width: 0.2, height: 0.25, y: 0.56, x: -0.15, z: 0.08, lumps: 0.12, detail: 0 }),
    crown({ width: 0.2, height: 0.25, y: 0.46, x: 0.13, z: 0.16, lumps: 0.12, detail: 0 }),
  ]),
  mergeGeometries([
    trunk(0.7, 0.022, [1.5, 0.75, 0.9]),
    crown({ width: 0.24, height: 0.13, y: 0.68, x: 0.05, lumps: 0.14 }),
    crown({ width: 0.17, height: 0.12, y: 0.87, x: -0.04, lumps: 0.14 }),
  ]),
];

/** Zieleń projektowana: regularne korony na pniach. Kolejność jak w zielen.py: kulista, kolumnowa, rozłożysta, brzoza. */
export const planted = [
  mergeGeometries([trunk(0.4, 0.024, BARK), crown({ width: 0.29, height: 0.35, y: 0.65 })]),
  mergeGeometries([trunk(0.2, 0.022, BARK), crown({ width: 0.14, height: 0.43, y: 0.57 })]),
  mergeGeometries([
    trunk(0.45, 0.024, BARK),
    crown({ width: 0.22, height: 0.23, y: 0.68, x: 0.1, lumps: 0.08 }),
    crown({ width: 0.2, height: 0.21, y: 0.6, x: -0.13, z: 0.06, lumps: 0.08 }),
  ]),
  mergeGeometries([trunk(0.5, 0.018, [2.4, 1.7, 6]), crown({ width: 0.21, height: 0.36, y: 0.64, lumps: 0.1 })]),
];

export const shrub = crown({ width: 0.5, height: 0.44, y: 0.34, lumps: 0.12, detail: 0 });
export const grass = tuft();
