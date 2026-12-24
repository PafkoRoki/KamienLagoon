import type { Language } from "./language";

export type ZoneId = "4UMW" | "2MW" | "3MW" | "1MW" | "5MN" | "6MR" | "7KS";

type Zone = {
  id: ZoneId;
  /** Symbol z rysunku planu. */
  symbol: string;
  color: string;
  stages: string;
  /** Hektary. Dla 3 MW,U pomiar z rysunku planu (uchwała podaje 6,0 ha). */
  hectares: number;
  height: number;
  floors: number;
  coverage: number;
  green: number;
  /** Największa powierzchnia zabudowy w m², zaokrąglona w dół. */
  footprint: number;
  use: Record<Language, string>;
  note?: Record<Language, string>;
};

export const PLAN_URL = "https://mpzp.igeomap.pl/doc/kamienpomorski/kamienpom/15.pdf";

// Ustalenia z uchwały nr LIII/422/10 Rady Miejskiej w Kamieniu Pomorskim (§ 9).
export const zoning: Zone[] = [
  {
    id: "4UMW", symbol: "4 U,MW", color: "#3b7f8c", stages: "I",
    hectares: 3.69, height: 24, floors: 6, coverage: 45, green: 40, footprint: 16500,
    use: {
      pl: "Usługi, hotele, mieszkania",
      en: "Commercial, hotels, apartments",
      de: "Gewerbe, Hotels, Wohnungen",
    },
    note: {
      pl: "Mieszkania powyżej parteru, do 20 m i 5 kondygnacji.",
      en: "Apartments above the ground floor, up to 20 m and 5 storeys.",
      de: "Wohnungen oberhalb des Erdgeschosses, bis 20 m und 5 Geschosse.",
    },
  },
  {
    id: "2MW", symbol: "2 MW,U", color: "#a27350", stages: "I + II",
    hectares: 5.77, height: 20, floors: 5, coverage: 45, green: 45, footprint: 25900,
    use: {
      pl: "Zabudowa wielorodzinna z usługami",
      en: "Multi-family housing with services",
      de: "Mehrfamilienhäuser mit Dienstleistungen",
    },
    note: {
      pl: "Budynki od 3 do 5 kondygnacji mogą zająć do 60% powierzchni zabudowy.",
      en: "Buildings of 3 to 5 storeys may take up to 60% of the built-up area.",
      de: "Gebäude mit 3 bis 5 Geschossen dürfen bis zu 60 % der bebauten Fläche einnehmen.",
    },
  },
  {
    id: "3MW", symbol: "3 MW,U", color: "#7f7aa3", stages: "II",
    hectares: 5.2, height: 40, floors: 10, coverage: 45, green: 40, footprint: 23500,
    use: {
      pl: "Zabudowa wielorodzinna, hotele, usługi zdrowia",
      en: "Multi-family housing, hotels, health services",
      de: "Mehrfamilienhäuser, Hotels, Gesundheitsdienste",
    },
    note: {
      pl: "Budynki do 40 m mogą zająć do 20% powierzchni zabudowy, a do 20 m kolejne 60%.",
      en: "Buildings up to 40 m may take up to 20% of the built-up area, those up to 20 m another 60%.",
      de: "Gebäude bis 40 m dürfen bis zu 20 % der bebauten Fläche einnehmen, bis 20 m weitere 60 %.",
    },
  },
  {
    id: "1MW", symbol: "1 MW,U", color: "#d6b99a", stages: "II",
    hectares: 1.52, height: 20, floors: 5, coverage: 45, green: 45, footprint: 6800,
    use: {
      pl: "Zabudowa wielorodzinna z usługami",
      en: "Multi-family housing with services",
      de: "Mehrfamilienhäuser mit Dienstleistungen",
    },
    note: {
      pl: "Budynki od 3 do 5 kondygnacji mogą zająć do 60% powierzchni zabudowy.",
      en: "Buildings of 3 to 5 storeys may take up to 60% of the built-up area.",
      de: "Gebäude mit 3 bis 5 Geschossen dürfen bis zu 60 % der bebauten Fläche einnehmen.",
    },
  },
  {
    id: "5MN", symbol: "5 MN", color: "#ecce78", stages: "I",
    hectares: 1.4, height: 12, floors: 3, coverage: 20, green: 50, footprint: 2800,
    use: {
      pl: "Zabudowa jednorodzinna wolnostojąca",
      en: "Detached single-family houses",
      de: "Freistehende Einfamilienhäuser",
    },
    note: {
      pl: "Trzecia kondygnacja tylko w poddaszu, dachy spadziste.",
      en: "Third storey only in the attic, pitched roofs.",
      de: "Drittes Geschoss nur im Dachgeschoss, geneigte Dächer.",
    },
  },
  {
    id: "6MR", symbol: "6 MR", color: "#d9a052", stages: "I",
    hectares: 1.66, height: 12, floors: 3, coverage: 20, green: 60, footprint: 3300,
    use: {
      pl: "Zabudowa zagrodowa, do 5 pokoi dla turystów",
      en: "Farmstead housing, up to 5 guest rooms",
      de: "Hofstellen, bis zu 5 Gästezimmer",
    },
    note: {
      pl: "Południowa część działek zostaje niezabudowana, dachy spadziste.",
      en: "The southern part of the plots stays undeveloped, pitched roofs.",
      de: "Der südliche Teil der Grundstücke bleibt unbebaut, geneigte Dächer.",
    },
  },
  {
    id: "7KS", symbol: "7 KS", color: "#8b9aa3", stages: "I",
    hectares: 0.77, height: 10, floors: 3, coverage: 70, green: 40, footprint: 5300,
    use: {
      pl: "Parking, także wielopoziomowy",
      en: "Car park, multi-storey allowed",
      de: "Parkplatz, auch als Parkhaus",
    },
  },
];
