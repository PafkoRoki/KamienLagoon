import "./5_ETAP.css";

import KDW from "../data/KDW";
import KS7 from "../data/KS7";
import MN5 from "../data/MN5";
import MR6 from "../data/MR6";
import MW2 from "../data/MW2";
import UMW4 from "../data/UMW4";
import ZL8 from "../data/ZL8";

import PlotPrice from "./PlotPrice";
import { useLanguage, type Language } from "../lib/language";
import {
  categoryColors,
  categoryNames,
  formatArea,
  formatPlotCount,
  isInfrastructure,
  parseArea,
  plotRowId,
  translateStatus,
  type CategoryId,
} from "../lib/parcels";

type Plot = {
  numer: string;
  area?: string;
  status?: string;
  price?: string;
};

type PlotGroup = {
  id: CategoryId | "OTHER";
  color: string;
  plots: Plot[];
  total: number;
};

const readPlots = (data: unknown): Plot[] =>
  (data as { features: { properties: Plot }[] }).features.map(({ properties }) => properties);

const makeGroup = (id: PlotGroup["id"], color: string, plots: Plot[]): PlotGroup => ({
  id,
  color,
  plots,
  total: plots.reduce((sum, { area }) => sum + parseArea(area), 0),
});

const allPlots: [CategoryId, Plot[]][] = [
  ["UMW4", readPlots(UMW4)],
  ["MW2", readPlots(MW2)],
  ["MR6", readPlots(MR6)],
  ["MN5", readPlots(MN5)],
  ["KS7", readPlots(KS7)],
  ["KDW", readPlots(KDW)],
  ["ZL8", readPlots(ZL8)],
];

// Działki pod zabudowę od największej grupy.
const buildingGroups = allPlots
  .map(([id, plots]) =>
    makeGroup(id, categoryColors[id], plots.filter(({ status }) => !isInfrastructure(status))),
  )
  .filter(({ plots }) => plots.length > 0)
  .sort((a, b) => b.total - a.total);

// Drogi (także te wewnątrz grup), parking i las w jednej grupie na końcu.
const otherGroup = makeGroup(
  "OTHER",
  categoryColors.KDW,
  allPlots.flatMap(([, plots]) => plots.filter(({ status }) => isInfrastructure(status))),
);

const buildingCount = buildingGroups.reduce((sum, { plots }) => sum + plots.length, 0);
const buildingArea = buildingGroups.reduce((sum, { total }) => sum + total, 0);

const translations = {
  pl: {
    eyebrow: "04 — Etapy inwestycji",
    title: "ETAP I",
    description: (plots: string, hectares: string) =>
      `${plots} pod zabudowę, razem ok. ${hectares} ha. Rozwiń grupę, aby zobaczyć pojedyncze działki.`,
    other: "Drogi, parking i las",
    items: (count: number) => `${count} poz.`,
    from: "od",
    to: "do",
    number: "Numer",
    area: "Powierzchnia",
    status: "Przeznaczenie",
    price: "Cena",
    map: "Mapa",
    plan: "zasięg na planie inwestycji",
    available: "Dostępna",
  },
  en: {
    eyebrow: "04 — Investment Stages",
    title: "STAGE I",
    description: (plots: string, hectares: string) =>
      `${plots} for development, approx. ${hectares} ha in total. Expand a group to see individual plots.`,
    other: "Roads, car park and woodland",
    items: (count: number) => `${count} items`,
    from: "from",
    to: "to",
    number: "Number",
    area: "Area",
    status: "Land use",
    price: "Price",
    map: "Map",
    plan: "extent on the site plan",
    available: "Available",
  },
  de: {
    eyebrow: "04 — Investitionsphasen",
    title: "PHASE I",
    description: (plots: string, hectares: string) =>
      `${plots} für die Bebauung, insgesamt ca. ${hectares} ha. Öffnen Sie eine Gruppe, um einzelne Grundstücke zu sehen.`,
    other: "Straßen, Parkplatz und Wald",
    items: (count: number) => `${count} Flächen`,
    from: "von",
    to: "bis",
    number: "Nummer",
    area: "Fläche",
    status: "Nutzung",
    price: "Preis",
    map: "Karte",
    plan: "Umfang im Lageplan",
    available: "Verfügbar",
  },
} satisfies Record<Language, unknown>;

type Etap1Props = {
  selectedPlot: string | null;
  onShowOnMap: (numer: string) => void;
};

export default function Etap1({ selectedPlot, onShowOnMap }: Etap1Props) {
  const { language } = useLanguage();
  const t = translations[language];
  const hectares = (buildingArea / 10_000).toLocaleString(language, { maximumFractionDigits: 1 });

  return (
    <section id="Etap_1" className="spis section">
      <div className="spis__container container">
        <header className="spis__header">
          <p className="spis__eyebrow">{t.eyebrow}</p>
        </header>

        <div className="spis__content">
          <div className="spis__intro">
            <h2>{t.title}</h2>
            <p className="spis__description">
              {t.description(formatPlotCount(buildingCount, language), hectares)}
            </p>
          </div>

          <img
            src={`${import.meta.env.BASE_URL}icons/Etap_1.png`}
            alt={`${t.title}: ${t.plan}`}
            className="spis__image"
          />

          <div className="plot-groups">
            {[...buildingGroups, otherGroup].map(({ id, color, plots, total }) => {
              const isOther = id === "OTHER";
              const areas = plots.map(({ area }) => parseArea(area));

              return (
                <details className="plot-group" key={id}>
                  <summary>
                    <span className="plot-group__color" style={{ backgroundColor: color }} />
                    <span className="plot-group__name">
                      <strong>{isOther ? t.other : categoryNames[language][id]}</strong>
                      {!isOther && <span>{id}</span>}
                    </span>
                    <span className="plot-group__count">
                      {isOther ? t.items(plots.length) : formatPlotCount(plots.length, language)}
                    </span>
                    <span className="plot-group__range">
                      {!isOther &&
                        `${t.from} ${formatArea(Math.min(...areas))} ${t.to} ${formatArea(Math.max(...areas))} m²`}
                    </span>
                    <strong className="plot-group__total">{formatArea(total)} m²</strong>
                    <span className="plot-group__toggle" aria-hidden="true" />
                  </summary>

                  <div className="spis__table-wrapper">
                    <table className={`parcel-table ${isOther ? "" : "parcel-table--group"}`}>
                      <thead>
                        <tr>
                          <th>{t.number}</th>
                          <th>{t.area}</th>
                          <th>{t.status}</th>
                          <th>{isOther ? t.map : t.price}</th>
                        </tr>
                      </thead>

                      <tbody>
                        {plots.map((plot) => (
                          <tr
                            key={plot.numer}
                            id={plotRowId(plot.numer)}
                            className={selectedPlot === plot.numer ? "is-selected" : ""}
                            onClick={() => onShowOnMap(plot.numer)}
                          >
                            <td>{plot.numer}</td>
                            <td>{plot.area ? `${plot.area} m²` : "-"}</td>
                            <td>
                              <span className="parcel-status">
                                {plot.status ? translateStatus(plot.status, language) : t.available}
                              </span>
                            </td>
                            <td>
                              <PlotPrice {...plot} onShowOnMap={() => onShowOnMap(plot.numer)} />
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </details>
              );
            })}
          </div>
        </div>
      </div>
    </section>
  );
}
