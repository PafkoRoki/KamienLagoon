import data from "../assets/model/budynki.json";
import type { Language } from "./language";
import type { ZoneId } from "./zoning";

type BuildingType =
  | "wieza" | "luk" | "tarasy" | "rzad" | "blok" | "L" | "garaz" | "podium" | "parking" | "dom" | "zagroda";

/** Budynek z koncepcji. Plik budynki.json zapisuje skrypt blender/budynki.py razem z modelem. */
export type Building = {
  /** Numer obiektu w modelu (budynek_000…). */
  id: number;
  /** Numer na stronie: pierwsza cyfra to strefa planu. */
  number: string;
  zone: ZoneId;
  type: BuildingType;
  floors?: number;
  /** Metry nad terenem. */
  height: number;
  /** Powierzchnia zabudowy i suma powierzchni kondygnacji w m². */
  area: number;
  total?: number;
  /** Na czym stoi budynek. */
  over?: "garaz" | "podium";
  /** Zakres paneli elewacyjnych w panele.bin. */
  panels?: [number, number];
  /** Uproszczone bryły: obrys [x, północ] oraz spód i wierzch. */
  solids?: { poly: [number, number][]; z: [number, number] }[];
};

export const buildings = data as unknown as Building[];

export const buildingTypes: Record<Language, Record<BuildingType, string>> = {
  pl: {
    wieza: "Wieżowiec",
    luk: "Falowiec",
    tarasy: "Budynek tarasowy",
    rzad: "Budynek podłużny",
    blok: "Budynek punktowy",
    L: "Budynek narożny",
    garaz: "Garaż pod budynkami",
    podium: "Wspólny parter",
    parking: "Parking wielopoziomowy",
    dom: "Dom jednorodzinny",
    zagroda: "Dom w zabudowie zagrodowej",
  },
  en: {
    wieza: "High-rise",
    luk: "Wave building",
    tarasy: "Terraced building",
    rzad: "Long block",
    blok: "Point block",
    L: "Corner building",
    garaz: "Garage below the buildings",
    podium: "Shared ground floor",
    parking: "Multi-storey car park",
    dom: "Single-family house",
    zagroda: "Farmstead house",
  },
  de: {
    wieza: "Hochhaus",
    luk: "Wellengebäude",
    tarasy: "Terrassenhaus",
    rzad: "Zeilenbau",
    blok: "Punkthaus",
    L: "Eckgebäude",
    garaz: "Garage unter den Gebäuden",
    podium: "Gemeinsames Erdgeschoss",
    parking: "Parkhaus",
    dom: "Einfamilienhaus",
    zagroda: "Haus einer Hofstelle",
  },
};
