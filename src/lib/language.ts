import { createContext, useContext } from "react";

export type Language = "pl" | "en" | "de";

export const languages: Language[] = ["pl", "en", "de"];

export const LanguageContext = createContext<{
  language: Language;
  setLanguage: (language: Language) => void;
} | null>(null);

/** Język wybrany w menu, wspólny dla całej strony. */
export function useLanguage() {
  const value = useContext(LanguageContext);
  if (!value) throw new Error("useLanguage wymaga LanguageProvider");
  return value;
}
