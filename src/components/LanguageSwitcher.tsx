import { languages, useLanguage } from "../lib/language";
import "./LanguageSwitcher.css";

const groupLabel = { pl: "Wybór języka", en: "Language", de: "Sprache" };
const names = { pl: "Polski", en: "English", de: "Deutsch" };

export default function LanguageSwitcher() {
  const { language, setLanguage } = useLanguage();

  return (
    <div className="language-switcher" role="group" aria-label={groupLabel[language]}>
      {languages.map((item) => (
        <button
          key={item}
          type="button"
          lang={item}
          aria-label={names[item]}
          aria-pressed={language === item}
          onClick={() => setLanguage(item)}
        >
          {item.toUpperCase()}
        </button>
      ))}
    </div>
  );
}
