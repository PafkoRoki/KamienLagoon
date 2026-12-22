import { useEffect, useState, type ReactNode } from "react";
import { LanguageContext, languages, type Language } from "../lib/language";

const STORAGE_KEY = "lagoon-language";

const titles: Record<Language, string> = {
  pl: "Żółcino Peninsula | Tereny inwestycyjne, Kamień Pomorski",
  en: "Żółcino Peninsula | Investment land, Kamień Pomorski",
  de: "Żółcino Peninsula | Investitionsflächen, Kamień Pomorski",
};

const isLanguage = (value: string | null): value is Language =>
  languages.includes(value as Language);

// Kolejność: wcześniejszy wybór, język przeglądarki, a dla pozostałych angielski.
function getInitialLanguage(): Language {
  try {
    const saved = localStorage.getItem(STORAGE_KEY);
    if (isLanguage(saved)) return saved;
  } catch {
    // localStorage bywa zablokowany w trybie prywatnym
  }
  const browser = navigator.language.slice(0, 2).toLowerCase();
  return isLanguage(browser) ? browser : "en";
}

export default function LanguageProvider({ children }: { children: ReactNode }) {
  const [language, setLanguageState] = useState<Language>(getInitialLanguage);

  useEffect(() => {
    document.documentElement.lang = language;
    document.title = titles[language];
  }, [language]);

  const setLanguage = (next: Language) => {
    setLanguageState(next);
    try {
      localStorage.setItem(STORAGE_KEY, next);
    } catch {
      // bez zapisu wybór obowiązuje do odświeżenia strony
    }
  };

  return (
    <LanguageContext.Provider value={{ language, setLanguage }}>
      {children}
    </LanguageContext.Provider>
  );
}
