import "./FullscreenButton.css";
import { useLanguage } from "../lib/language";

const labels = {
  pl: { open: "Pełny ekran", close: "Zamknij pełny ekran" },
  en: { open: "Full screen", close: "Exit full screen" },
  de: { open: "Vollbild", close: "Vollbild beenden" },
};

export default function FullscreenButton({ open, onClick }: { open: boolean; onClick: () => void }) {
  const { language } = useLanguage();
  const label = labels[language][open ? "close" : "open"];

  return (
    <button type="button" className="fullscreen-button" aria-label={label} title={label} onClick={onClick}>
      <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" strokeWidth="2" aria-hidden="true">
        <path d={open ? "M9 3v6H3M15 3v6h6M9 21v-6H3M15 21v-6h6" : "M3 9V3h6M21 9V3h-6M3 15v6h6M21 15v6h-6"} />
      </svg>
    </button>
  );
}
