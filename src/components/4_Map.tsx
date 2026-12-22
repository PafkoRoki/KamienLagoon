import { useEffect, useState } from "react";
import L from "leaflet";
import "leaflet/dist/leaflet.css";
import "./4_Map.css";

import {
  GeoJSON,
  MapContainer,
  Pane,
  TileLayer,
  ZoomControl,
  useMap,
} from "react-leaflet";
import type { Feature, FeatureCollection, GeoJsonObject } from "geojson";

import parcels from "../data/parcels";
import Etap2 from "../data/Etap2";
import KDW from "../data/KDW";
import KS7 from "../data/KS7";
import MN5 from "../data/MN5";
import MR6 from "../data/MR6";
import MW2 from "../data/MW2";
import UMW4 from "../data/UMW4";
import ZL8 from "../data/ZL8";
import { plotMailto, stageMailto } from "../lib/contact";
import { useLanguage, type Language } from "../lib/language";
import {
  categoryColors,
  categoryNames,
  formatPrice,
  isInfrastructure,
  translateStatus,
  type CategoryId,
} from "../lib/parcels";

type PlotProperties = {
  numer?: string;
  area?: string;
  status?: string;
  price?: string;
};

// Kolejność w legendzie.
const legend: CategoryId[] = ["MN5", "MR6", "MW2", "UMW4", "KS7", "KDW", "ZL8", "ETAP2"];

// Kolejność rysowania: duże obszary i drogi pod spodem, działki na wierzchu.
const layers: { id: CategoryId; data: GeoJsonObject }[] = [
  { id: "ETAP2", data: Etap2 as GeoJsonObject },
  { id: "KDW", data: KDW as GeoJsonObject },
  { id: "KS7", data: KS7 as GeoJsonObject },
  { id: "ZL8", data: ZL8 as GeoJsonObject },
  { id: "MN5", data: MN5 as GeoJsonObject },
  { id: "MR6", data: MR6 as GeoJsonObject },
  { id: "MW2", data: MW2 as GeoJsonObject },
  { id: "UMW4", data: UMW4 as GeoJsonObject },
];

const site = parcels as GeoJsonObject;
const siteBounds = L.geoJSON(site).getBounds();
const boundsOptions: L.FitBoundsOptions = { padding: [24, 24] };

const content = {
  pl: {
    eyebrow: "03 — Lokalizacja na mapie",
    title: "POZNAJ OTOCZENIE",
    description:
      "Kliknij działkę, aby zobaczyć jej powierzchnię i przeznaczenie. Wybierz pozycję w legendzie, aby wyróżnić ją na mapie.",
    mapLabel: "Mapa działek Żółcino Peninsula",
    legend: "Legenda",
    satellite: "Satelita",
    streets: "Mapa",
    background: "Podkład mapy",
    reset: "Cała inwestycja",
    hintMouse: "Kliknij mapę, aby przybliżać ją kółkiem myszy.",
    hintTouch: "Przesuwaj i przybliżaj mapę dwoma palcami.",
    zoomIn: "Przybliż",
    zoomOut: "Oddal",
    plot: "Działka",
    stage: "Etap II",
    area: "Powierzchnia",
    use: "Przeznaczenie",
    status: "Status",
    price: "Cena",
    approx: "ok.",
    onRequest: "Cena na zapytanie",
    ask: "Zapytaj o działkę",
    askStage: "Zapytaj o Etap II",
    inTable: "Zobacz w tabeli",
  },
  en: {
    eyebrow: "03 — Location on the map",
    title: "EXPLORE THE AREA",
    description:
      "Click a plot to see its area and permitted use. Choose an item in the legend to highlight it on the map.",
    mapLabel: "Map of plots at Żółcino Peninsula",
    legend: "Legend",
    satellite: "Satellite",
    streets: "Map",
    background: "Map background",
    reset: "Whole site",
    hintMouse: "Click the map to zoom with the mouse wheel.",
    hintTouch: "Use two fingers to move and zoom the map.",
    zoomIn: "Zoom in",
    zoomOut: "Zoom out",
    plot: "Plot",
    stage: "Stage II",
    area: "Area",
    use: "Land use",
    status: "Status",
    price: "Price",
    approx: "approx.",
    onRequest: "Price on request",
    ask: "Ask about this plot",
    askStage: "Ask about Stage II",
    inTable: "View in table",
  },
  de: {
    eyebrow: "03 — Lage auf der Karte",
    title: "DIE UMGEBUNG ENTDECKEN",
    description:
      "Klicken Sie auf ein Grundstück, um Fläche und Nutzung zu sehen. Wählen Sie einen Eintrag in der Legende, um ihn auf der Karte hervorzuheben.",
    mapLabel: "Karte der Grundstücke von Żółcino Peninsula",
    legend: "Legende",
    satellite: "Satellit",
    streets: "Karte",
    background: "Kartenhintergrund",
    reset: "Gesamtes Gelände",
    hintMouse: "Klicken Sie auf die Karte, um mit dem Mausrad zu zoomen.",
    hintTouch: "Karte mit zwei Fingern verschieben und zoomen.",
    zoomIn: "Vergrößern",
    zoomOut: "Verkleinern",
    plot: "Grundstück",
    stage: "Phase II",
    area: "Fläche",
    use: "Nutzung",
    status: "Status",
    price: "Preis",
    approx: "ca.",
    onRequest: "Preis auf Anfrage",
    ask: "Grundstück anfragen",
    askStage: "Phase II anfragen",
    inTable: "In der Tabelle ansehen",
  },
};

const isRoad = (status = "") => status.startsWith("Drog");

// Drogi wewnątrz grup działek wyglądają jak drogi i reagują na ich legendę.
const groupOf = (id: CategoryId, properties: PlotProperties): CategoryId =>
  isRoad(properties.status) ? "KDW" : id;

const groupFeatures = (group: CategoryId): Feature[] =>
  layers.flatMap(({ id, data }) =>
    (data as FeatureCollection).features.filter(
      (feature) => groupOf(id, (feature.properties ?? {}) as PlotProperties) === group,
    ),
  );

// Biała linia z ciemną obwódką jest widoczna na satelicie i na jasnej mapie.
const selectionLines: L.PathOptions[] = [
  { color: "#102a32", weight: 7, fill: false },
  { color: "#ffffff", weight: 3, fill: false },
];

function plotStyle(
  id: CategoryId,
  properties: PlotProperties,
  active: CategoryId | null,
): L.PathOptions {
  const group = groupOf(id, properties);
  const dimmed = active !== null && active !== group;

  return {
    color: "#102a32",
    weight: 1,
    opacity: dimmed ? 0.4 : 1,
    fillColor: categoryColors[group],
    fillOpacity: dimmed ? 0.1 : id === "ETAP2" ? 0.45 : 0.75,
  };
}

function describePlot(id: CategoryId, properties: PlotProperties, language: Language) {
  const t = content[language];
  const { numer = "", area, status = "", price } = properties;
  const isStage = id === "ETAP2";
  const title = isStage
    ? t.stage
    : isInfrastructure(status)
      ? categoryNames[language][isRoad(status) ? "KDW" : id]
      : `${t.plot} ${numer}`;
  const size = area && `${isStage ? `${t.approx} ` : ""}${area} m²`;
  const canAsk = isStage || !isInfrastructure(status);

  const rows = [
    [t.area, size],
    [isStage ? t.status : t.use, translateStatus(status, language)],
    [t.price, canAsk ? formatPrice(price, t.onRequest) : ""],
  ]
    .filter(([, value]) => value)
    .map(([label, value]) => `<div><dt>${label}</dt><dd>${value}</dd></div>`)
    .join("");

  const href = isStage ? stageMailto(language) : plotMailto(language, numer, area);
  const link = canAsk
    ? `<a class="map__ask" href="${href.replace(/&/g, "&amp;")}">${isStage ? t.askStage : t.ask}</a>`
    : "";

  return {
    tooltip: size ? `${title}, ${size}` : title,
    popup: `<h3>${title}</h3><dl>${rows}</dl>${link}${
      isStage ? "" : `<button type="button" class="map__in-table">${t.inTable}</button>`
    }`,
  };
}

/** Kółko myszy przybliża dopiero po kliknięciu mapy, żeby nie blokować przewijania strony. */
function WheelZoomOnClick() {
  const map = useMap();

  useEffect(() => {
    const container = map.getContainer();
    const enable = () => map.scrollWheelZoom.enable();
    const disable = () => map.scrollWheelZoom.disable();

    container.addEventListener("pointerdown", enable);
    container.addEventListener("pointerleave", disable);
    return () => {
      container.removeEventListener("pointerdown", enable);
      container.removeEventListener("pointerleave", disable);
    };
  }, [map]);

  return null;
}

type MapProps = {
  /** Działka wybrana w tabeli. Nowy obiekt = nowe żądanie, także dla tej samej działki. */
  focus: { numer: string } | null;
  onShowInTable: (numer: string) => void;
};

export default function Map({ focus, onShowInTable }: MapProps) {
  const { language } = useLanguage();
  const t = content[language];
  const [map, setMap] = useState<L.Map | null>(null);
  const [background, setBackground] = useState<"satellite" | "streets">("streets");
  const [active, setActive] = useState<CategoryId | null>(null);
  const [hovered, setHovered] = useState<Feature | null>(null);
  const [selected, setSelected] = useState<Feature | null>(null);

  useEffect(() => {
    if (!map || !focus) return;

    map.eachLayer((layer) => {
      const plot = layer as L.Polygon & { feature?: Feature };
      // warstwa zaznaczenia ma te same działki, ale bez opisu
      if (plot.feature?.properties?.numer !== focus.numer || !plot.getPopup()) return;
      map.fitBounds(plot.getBounds(), { maxZoom: 17, animate: false });
      plot.openPopup();
    });
  }, [map, focus]);

  const outlined = [
    ...(active ? groupFeatures(active) : []),
    ...(selected ? [selected] : []),
    ...(hovered ? [hovered] : []),
  ];
  const outlinedKey = outlined
    .map(({ properties }) => properties?.numer ?? properties?.id)
    .join();

  return (
    <section id="map" className="map section">
      <div className="map__container container">
        <header className="map__header">
          <p className="map__eyebrow">{t.eyebrow}</p>
        </header>

        <div className="map__content">
          <div className="map__intro">
            <h2>{t.title}</h2>
            <p className="map__description">{t.description}</p>
          </div>

          <div>
            <div className="map__frame" role="region" aria-label={t.mapLabel}>
              <MapContainer
                ref={setMap}
                bounds={siteBounds}
                boundsOptions={boundsOptions}
                zoomSnap={0.25}
                maxZoom={19}
                scrollWheelZoom={false}
                dragging={!L.Browser.mobile}
                zoomControl={false}
                className="map__leaflet"
              >
                <WheelZoomOnClick />
                <ZoomControl
                  key={language}
                  position="topleft"
                  zoomInTitle={t.zoomIn}
                  zoomOutTitle={t.zoomOut}
                />

                {background === "satellite" ? (
                  <TileLayer
                    key="satellite"
                    url="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"
                    attribution="Tiles &copy; Esri"
                    maxZoom={19}
                  />
                ) : (
                  <TileLayer
                    key="streets"
                    url="https://tile.openstreetmap.org/{z}/{x}/{y}.png"
                    attribution="&copy; OpenStreetMap contributors"
                    maxZoom={19}
                  />
                )}

                {layers.map(({ id, data }) => (
                  <GeoJSON
                    // nowy klucz odświeża opisy i style po zmianie języka lub wyboru w legendzie
                    key={`${id}-${language}-${active}`}
                    data={data}
                    style={(feature) => plotStyle(id, feature?.properties ?? {}, active)}
                    onEachFeature={(feature: Feature, layer) => {
                      const properties = (feature.properties ?? {}) as PlotProperties;
                      const path = layer as L.Path;
                      const { tooltip, popup } = describePlot(id, properties, language);

                      if (!L.Browser.mobile) path.bindTooltip(tooltip, { sticky: true });
                      const popupContent = document.createElement("div");
                      popupContent.innerHTML = popup;
                      popupContent
                        .querySelector(".map__in-table")
                        ?.addEventListener("click", () => onShowInTable(properties.numer ?? ""));
                      path.bindPopup(popupContent, {
                        className: "map__popup",
                        minWidth: 220,
                        // miejsce na przyciski u góry mapy
                        autoPanPaddingTopLeft: [12, 76],
                        autoPanPaddingBottomRight: [12, 12],
                      });
                      path.on({
                        mouseover: () => setHovered(feature),
                        mouseout: () => setHovered(null),
                        popupopen: () => setSelected(feature),
                        popupclose: () =>
                          setSelected((current) => (current === feature ? null : current)),
                      });
                    }}
                  />
                ))}

                <GeoJSON
                  key={`site-${language}-${active}-${background}`}
                  data={site}
                  interactive={false}
                  style={{
                    color: background === "satellite" ? "#ffffff" : "#102a32",
                    weight: 3,
                    fill: false,
                  }}
                />

                {/* Zaznaczenie ma własną warstwę nad działkami i obrysem inwestycji. */}
                <Pane name="selection" style={{ zIndex: 450 }}>
                  {outlined.length > 0 &&
                    selectionLines.map((style) => (
                      <GeoJSON
                        key={`${style.color}-${outlinedKey}`}
                        data={{ type: "FeatureCollection", features: outlined } as GeoJsonObject}
                        interactive={false}
                        style={style}
                      />
                    ))}
                </Pane>
              </MapContainer>

              <div className="map__controls">
                <div className="map__backgrounds" role="group" aria-label={t.background}>
                  {(["streets", "satellite"] as const).map((item) => (
                    <button
                      key={item}
                      type="button"
                      aria-pressed={background === item}
                      onClick={() => setBackground(item)}
                    >
                      {t[item]}
                    </button>
                  ))}
                </div>
                <button
                  type="button"
                  className="map__reset"
                  onClick={() => map?.fitBounds(siteBounds, boundsOptions)}
                >
                  {t.reset}
                </button>
              </div>
            </div>

            <p className="map__hint">
              <span className="map__hint-mouse">{t.hintMouse}</span>
              <span className="map__hint-touch">{t.hintTouch}</span>
            </p>

            <div className="map__legend" role="group" aria-label={t.legend}>
              {legend.map((id) => (
                <button
                  key={id}
                  type="button"
                  aria-pressed={active === id}
                  onClick={() => setActive(active === id ? null : id)}
                >
                  <span className="map__legend-color" style={{ backgroundColor: categoryColors[id] }} />
                  <span>
                    <strong>{id === "ETAP2" ? t.stage : id}</strong>
                    {categoryNames[language][id]}
                  </span>
                </button>
              ))}
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
