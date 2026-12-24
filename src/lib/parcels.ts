import type { Language } from "./language";

/** Zwraca cenę w PLN albo tekst zastępczy, gdy w danych nie ma jeszcze kwoty ("___ ___ ___"). */
export function formatPrice(
  price: string | number | undefined,
  onRequest: string,
): string {
  return /\d/.test(String(price ?? "")) ? `${price} PLN` : onRequest;
}

/** Drogi, parking i las: pozycje, o których zakup się nie pyta. */
export const isInfrastructure = (status = ""): boolean =>
  /^(Drog|Obsługa komunikacji|Tereny leśne)/.test(status);

const plotForms = {
  pl: { one: "działka", few: "działki", many: "działek", other: "działek" },
  en: { one: "plot", other: "plots" },
  de: { one: "Grundstück", other: "Grundstücke" },
};

/** Liczba działek z poprawną odmianą, np. "1 działka", "6 działek". */
export function formatPlotCount(
  count: number,
  language: Language,
): string {
  const forms: Partial<Record<Intl.LDMLPluralRule, string>> & { other: string } =
    plotForms[language];
  const rule = new Intl.PluralRules(language).select(count);
  return `${count} ${forms[rule] ?? forms.other}`;
}

const statusTranslations: Record<string, { en: string; de: string }> = {
  "Droga wewnętrzna": { en: "Internal road", de: "Interne Straße" },
  "Drogi wewnętrzne": { en: "Internal roads", de: "Interne Straßen" },
  "Obsługa komunikacji - Parking": {
    en: "Transport services - car park",
    de: "Verkehrsinfrastruktur - Parkplatz",
  },
  "Tereny leśne": { en: "Woodland", de: "Waldfläche" },
  "W trakcie przygotowania": { en: "In preparation", de: "In Vorbereitung" },
  "Zabudowa Usługowa/ mieszkaniowa wielorodzinna": {
    en: "Commercial / multi-family residential",
    de: "Gewerbe / Mehrfamilienhäuser",
  },
  "Zabudowa mieszkaniowa zagrodowa": {
    en: "Farmstead residential",
    de: "Wohnbebauung mit Hofstelle",
  },
  "Zabudowa mieszkaniowa jednorodzinna": {
    en: "Single-family residential",
    de: "Einfamilienhäuser",
  },
  "Zabudowa mieszkaniowa wielorodzinna/ Usługowa": {
    en: "Multi-family residential / commercial",
    de: "Mehrfamilienhäuser / Gewerbe",
  },
};

/** Tłumaczy opis z danych działek. Nieznany opis zostaje po polsku. */
export function translateStatus(status: string, language: Language): string {
  const key = status.replace(/\s+/g, " ").trim();
  return language === "pl" ? key : (statusTranslations[key]?.[language] ?? key);
}

export type CategoryId = "MN5" | "MR6" | "MW2" | "UMW4" | "KS7" | "KDW" | "ZL8" | "ETAP2";

// Kolory nawiązują do oznaczeń z planów miejscowych: żółcie i brązy to
// mieszkaniówka, zieleń las, szarości komunikacja. Usługi mają morski kolor marki,
// bo czerwień jest zarezerwowana dla akcentu (--bridge).
export const categoryColors: Record<CategoryId, string> = {
  MN5: "#ecce78",
  MR6: "#d9a052",
  MW2: "#a27350",
  UMW4: "#3b7f8c",
  KS7: "#8b9aa3",
  KDW: "#d5dadb",
  ZL8: "#6fa463",
  ETAP2: "#8fd0da",
};

export const categoryNames: Record<Language, Record<CategoryId, string>> = {
  pl: {
    MN5: "Zabudowa jednorodzinna",
    MR6: "Zabudowa zagrodowa",
    MW2: "Zabudowa wielorodzinna, usługi",
    UMW4: "Usługi, zabudowa wielorodzinna",
    KS7: "Parking",
    KDW: "Drogi wewnętrzne",
    ZL8: "Las",
    ETAP2: "W przygotowaniu",
  },
  en: {
    MN5: "Single-family residential",
    MR6: "Farmstead residential",
    MW2: "Multi-family, commercial",
    UMW4: "Commercial, multi-family",
    KS7: "Car park",
    KDW: "Internal roads",
    ZL8: "Woodland",
    ETAP2: "In preparation",
  },
  de: {
    MN5: "Einfamilienhäuser",
    MR6: "Wohnbebauung mit Hofstelle",
    MW2: "Mehrfamilienhäuser, Gewerbe",
    UMW4: "Gewerbe, Mehrfamilienhäuser",
    KS7: "Parkplatz",
    KDW: "Interne Straßen",
    ZL8: "Wald",
    ETAP2: "In Vorbereitung",
  },
};

/** "2 924" -> 2924 */
export const parseArea = (area: string | number = 0): number =>
  Number(String(area).replace(/\s/g, "").replace(",", ".")) || 0;

/** 17748 -> "17 748" (twarda spacja) */
export const formatArea = (area: number): string =>
  String(Math.round(area)).replace(/\B(?=(\d{3})+$)/g, "\u00a0");

/** Id wiersza tabeli, do którego prowadzi link z mapy. */
export const plotRowId = (numer: string): string => `plot-${numer}`;
