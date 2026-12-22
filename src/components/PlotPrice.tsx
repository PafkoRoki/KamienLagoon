import { plotMailto, stageMailto } from "../lib/contact";
import { useLanguage } from "../lib/language";
import { formatPrice, isInfrastructure } from "../lib/parcels";

type PlotPriceProps = {
  numer?: string;
  area?: string | number;
  status?: string;
  price?: string | number;
  /** Wpis dotyczy całego Etapu II, a nie jednej działki. */
  isStage?: boolean;
  onShowOnMap?: () => void;
};

const labels = {
  pl: { onRequest: "Cena na zapytanie", ask: "Zapytaj o działkę", askStage: "Zapytaj o Etap II", onMap: "Pokaż na mapie" },
  en: { onRequest: "Price on request", ask: "Ask about this plot", askStage: "Ask about Stage II", onMap: "Show on map" },
  de: { onRequest: "Preis auf Anfrage", ask: "Grundstück anfragen", askStage: "Phase II anfragen", onMap: "Auf Karte zeigen" },
};

/** Cena działki i link do gotowego zapytania. Drogi, parking i las linku nie mają. */
export default function PlotPrice({ numer, area, status, price, isStage, onShowOnMap }: PlotPriceProps) {
  const { language } = useLanguage();
  const t = labels[language];
  const href = isStage
    ? stageMailto(language)
    : numer && !isInfrastructure(status) && plotMailto(language, numer, area);

  return (
    <>
      {(isStage || !isInfrastructure(status)) && (
        <span className="parcel-price">{formatPrice(price, t.onRequest)}</span>
      )}
      {href && (
        <a
          className="parcel-ask"
          href={href}
          aria-label={isStage ? t.askStage : `${t.ask}: ${numer}`}
          onClick={(event) => event.stopPropagation()}
        >
          {isStage ? t.askStage : t.ask}
        </a>
      )}
      {onShowOnMap && (
        <button
          type="button"
          className="parcel-ask"
          aria-label={`${t.onMap}: ${numer}`}
          onClick={(event) => {
            event.stopPropagation();
            onShowOnMap();
          }}
        >
          {t.onMap}
        </button>
      )}
    </>
  );
}
