import { useEffect, useRef, useState } from "react";
import L from "leaflet";
import "leaflet/dist/leaflet.css";
import "./4_Map.css";

import {
  GeoJSON,
  ImageOverlay,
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
import planImage from "../assets/map/plan-miejscowy.webp";
import plan from "../data/planZones.json";
import egib from "../data/egib.json";
import { PLAN_URL, zoning, type ZoneId } from "../lib/zoning";
import { plotMailto, stageMailto } from "../lib/contact";
import FullscreenButton from "./FullscreenButton";
import { useFullscreen } from "../lib/fullscreen";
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
// Rysunek planu miejscowego wpasowany w mapę i strefy, które można kliknąć.
const planBounds = L.latLngBounds(plan.bounds as [number, number][]);
const planZones = plan.zones as GeoJsonObject;
/** Adres, który otwiera mapę od razu z planem miejscowym (link w menu). */
const PLAN_HASH = "#plan-miejscowy";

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
    planTab: "Plan miejscowy",
    zones: "Strefy planu miejscowego",
    zoneArea: "Powierzchnia strefy",
    height: "Wysokość",
    coverage: "Zabudowa",
    green: "Zieleń",
    upTo: "do",
    min: "min.",
    floors: "kond.",
    planHint: "Kliknij strefę, aby zobaczyć, co można na niej zbudować.",
    cadastrePlan: "Morskie linie to granice działek z ewidencji gruntów (EGiB, GUGiK). Numery widać po przybliżeniu.",
    cadastre: "Cienkie linie to granice działek z ewidencji gruntów (EGiB, GUGiK). Numery widać po przybliżeniu.",
    planSource:
      "Rysunek planu: załącznik nr 1 do uchwały nr LIII/422/10 Rady Miejskiej w Kamieniu Pomorskim z 26 marca 2010 r. Podgląd ma charakter informacyjny, wiążący jest wypis i wyrys z planu.",
    planLink: "Pełny tekst planu (PDF)",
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
    planTab: "Zoning plan",
    zones: "Zones of the local plan",
    zoneArea: "Zone area",
    height: "Height",
    coverage: "Site coverage",
    green: "Green area",
    upTo: "up to",
    min: "min.",
    floors: "storeys",
    planHint: "Click a zone to see what can be built there.",
    cadastrePlan: "Teal lines are parcel boundaries from the land register (EGiB, GUGiK). Zoom in to see the parcel numbers.",
    cadastre: "Thin lines are parcel boundaries from the land register (EGiB, GUGiK). Zoom in to see the parcel numbers.",
    planSource:
      "Plan drawing: appendix 1 to resolution no. LIII/422/10 of the Kamień Pomorski Town Council of 26 March 2010. This preview is for information only; the official extract from the plan is binding.",
    planLink: "Full text of the plan (PDF, in Polish)",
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
    planTab: "Bebauungsplan",
    zones: "Zonen des Bebauungsplans",
    zoneArea: "Fläche der Zone",
    height: "Höhe",
    coverage: "Bebauung",
    green: "Grünfläche",
    upTo: "bis",
    min: "mind.",
    floors: "Geschosse",
    planHint: "Klicken Sie auf eine Zone, um zu sehen, was dort gebaut werden darf.",
    cadastrePlan: "Blaugrüne Linien sind Flurstücksgrenzen aus dem Kataster (EGiB, GUGiK). Die Nummern erscheinen beim Vergrößern.",
    cadastre: "Dünne Linien sind Flurstücksgrenzen aus dem Kataster (EGiB, GUGiK). Die Nummern erscheinen beim Vergrößern.",
    planSource:
      "Planzeichnung: Anlage 1 zum Beschluss Nr. LIII/422/10 des Stadtrats von Kamień Pomorski vom 26. März 2010. Die Ansicht dient nur zur Information, verbindlich ist der amtliche Auszug aus dem Plan.",
    planLink: "Vollständiger Plantext (PDF, auf Polnisch)",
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

// Czerwień kładki (--bridge) z białą obwódką jest widoczna na satelicie i na jasnej mapie.
const selectionLines: L.PathOptions[] = [
  { color: "#ffffff", weight: 8, fill: false },
  { color: "#b5392b", weight: 4, fill: false },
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

function describeZone(id: ZoneId, language: Language) {
  const t = content[language];
  const zone = zoning.find((item) => item.id === id)!;
  const number = (value: number) => value.toLocaleString(language);
  const rows = [
    [t.use, zone.use[language]],
    [t.zoneArea, `${number(zone.hectares)} ha`],
    [t.height, `${t.upTo} ${zone.height} m, ${zone.floors} ${t.floors}`],
    [t.coverage, `${t.upTo} ${zone.coverage}%`],
    [t.green, `${t.min} ${zone.green}%`],
  ]
    .map(([label, value]) => `<div><dt>${label}</dt><dd>${value}</dd></div>`)
    .join("");

  return {
    tooltip: `${zone.symbol}, ${zone.use[language]}`,
    popup: `<h3>${zone.symbol}</h3><dl>${rows}</dl>${zone.note ? `<p>${zone.note[language]}</p>` : ""}`,
  };
}

/** Rysunek planu miejscowego na białym tle, pod nim kolorowe strefy z parametrami. */
function PlanLayers({ language, active }: { language: Language; active: ZoneId | null }) {
  return (
    <>
      <GeoJSON
        key={`${language}-${active}`}
        data={planZones}
        style={(feature) => {
          const id = feature?.properties.id as ZoneId;
          return {
            stroke: active === id,
            color: "#102a32",
            weight: 4,
            fillColor: zoning.find((zone) => zone.id === id)?.color,
            fillOpacity: active === null ? 0.5 : active === id ? 0.75 : 0.15,
          };
        }}
        onEachFeature={(feature: Feature, layer) => {
          const { tooltip, popup } = describeZone(feature.properties?.id, language);
          if (!L.Browser.mobile) layer.bindTooltip(tooltip, { sticky: true });
          layer.bindPopup(popup, {
            className: "map__popup",
            minWidth: 220,
            maxWidth: 260,
            autoPanPaddingTopLeft: [12, 76],
            autoPanPaddingBottomRight: [12, 12],
          });
        }}
      />
      <Pane name="plan" style={{ zIndex: 440, pointerEvents: "none" }}>
        <ImageOverlay url={planImage} bounds={planBounds} alt={content[language].planTab} />
      </Pane>
    </>
  );
}

/** Podział ewidencyjny (EGiB) w kole o średnicy modelu 3D: cienkie linie nad kolorami, a po przybliżeniu numery działek, które mieszczą się w granicach. */
function CadastralLayer({ background }: { background: Background }) {
  const map = useMap();
  const light = background === "satellite";
  // na planie miejscowym odróżnia działki od czarnych linii rysunku
  const onPlan = background === "plan";

  useEffect(() => {
    const labels = L.layerGroup().addTo(map);
    const update = () => {
      labels.clearLayers();
      const zoom = map.getZoom();
      if (zoom < 16.5) return;
      const view = map.getBounds().pad(0.1);
      const pixels = 2 ** (zoom + 8) / (40075017 * Math.cos((view.getCenter().lat * Math.PI) / 180));
      for (const [numer, lat, lng, radius] of egib.labels as [string, number, number, number][]) {
        if (radius * pixels < 9 || !view.contains([lat, lng])) continue;
        L.marker([lat, lng], {
          interactive: false,
          keyboard: false,
          pane: "cadastre",
          icon: L.divIcon({
            className: `map__parcel${light ? " is-light" : onPlan ? " is-plan" : ""}`,
            html: `<span>${numer}</span>`,
            iconSize: [0, 0],
          }),
        }).addTo(labels);
      }
    };
    update();
    map.on("moveend zoomend", update);
    return () => {
      map.off("moveend zoomend", update);
      labels.remove();
    };
  }, [map, light, onPlan]);

  return (
    <GeoJSON
      key={background}
      data={egib.lines as GeoJsonObject}
      interactive={false}
      pane="cadastre"
      style={(feature) => ({
        color: light ? "#ffffff" : onPlan ? "#0a7f97" : "#102a32",
        weight: onPlan ? 1 : 0.75,
        // na skraju koła linie stopniowo znikają
        opacity: (light ? 0.55 : onPlan ? 0.75 : 0.4) * (feature?.properties.fade ?? 1),
        fill: false,
      })}
    />
  );
}

/** Na pełnym ekranie mapa pokazuje ten sam obszar w większej skali, a gesty działają od razu. */
function FullscreenView({ open }: { open: boolean }) {
  const map = useMap();
  const wasOpen = useRef(false);
  const gain = useRef(0);

  useEffect(() => {
    if (open === wasOpen.current) return;
    wasOpen.current = open;

    const area = map.getBounds();
    const zoom = map.getZoom();
    const center = map.getCenter();
    // połówki poziomów, bo pełny ekran rzadko mieści cały kolejny poziom powiększenia
    L.setOptions(map, { zoomSnap: open ? 0.5 : 1 });
    const adjust = () => {
      map.invalidateSize({ animate: false });
      if (open) {
        map.fitBounds(area, { animate: false });
        gain.current = map.getZoom() - zoom;
      } else map.setView(center, zoom - gain.current, { animate: false });
    };
    // przeglądarka zmienia rozmiar ramki w kilku krokach
    const observer = new ResizeObserver(adjust);
    observer.observe(map.getContainer());
    const timer = window.setTimeout(() => observer.disconnect(), 1000);

    if (L.Browser.mobile) map.dragging[open ? "enable" : "disable"]();
    return () => {
      window.clearTimeout(timer);
      observer.disconnect();
    };
  }, [map, open]);

  // obrót telefonu lub zmiana okna w trakcie oglądania
  useEffect(() => {
    const observer = new ResizeObserver(() => map.invalidateSize({ animate: false }));
    observer.observe(map.getContainer());
    return () => observer.disconnect();
  }, [map]);

  return null;
}

/** Kółko myszy przybliża dopiero po kliknięciu mapy, żeby nie blokować przewijania strony. */
function WheelZoomOnClick({ always }: { always: boolean }) {
  const map = useMap();

  useEffect(() => {
    if (always) {
      map.scrollWheelZoom.enable();
      return () => {
        map.scrollWheelZoom.disable();
      };
    }
    const container = map.getContainer();
    const enable = () => map.scrollWheelZoom.enable();
    const disable = () => map.scrollWheelZoom.disable();

    container.addEventListener("pointerdown", enable);
    container.addEventListener("pointerleave", disable);
    return () => {
      container.removeEventListener("pointerdown", enable);
      container.removeEventListener("pointerleave", disable);
    };
  }, [always, map]);

  return null;
}

type Background = "streets" | "satellite" | "plan";

type MapProps = {
  /** Działka wybrana w tabeli. Nowy obiekt = nowe żądanie, także dla tej samej działki. */
  focus: { numer: string } | null;
  onShowInTable: (numer: string) => void;
};

export default function Map({ focus, onShowInTable }: MapProps) {
  const { language } = useLanguage();
  const t = content[language];
  const [map, setMap] = useState<L.Map | null>(null);
  const [background, setBackground] = useState<Background>(() =>
    window.location.hash === PLAN_HASH ? "plan" : "streets",
  );
  const { ref: frame, open: fullscreen, toggle: toggleFullscreen, close: closeFullscreen } = useFullscreen();
  const [activeZone, setActiveZone] = useState<ZoneId | null>(null);
  const [lastFocus, setLastFocus] = useState(focus);
  const [active, setActive] = useState<CategoryId | null>(null);
  const [hovered, setHovered] = useState<Feature | null>(null);
  const [selected, setSelected] = useState<Feature | null>(null);

  // działka wybrana w tabeli jest na mapie działek, a nie na planie
  if (focus !== lastFocus) {
    setLastFocus(focus);
    if (background === "plan") setBackground("streets");
  }

  const showPlan = background === "plan";
  const bounds = showPlan ? planBounds : siteBounds;

  const changeBackground = (next: Background) => {
    setBackground(next);
    map?.closePopup();
    if (next === "plan") map?.fitBounds(planBounds, boundsOptions);
    // bez tego ponowne kliknięcie linku w menu nie otworzyłoby planu
    else if (window.location.hash === PLAN_HASH) window.history.replaceState(null, "", "#map");
  };

  useEffect(() => {
    if (!map) return;
    const openPlan = () => {
      if (window.location.hash !== PLAN_HASH) return;
      setBackground("plan");
      map.closePopup();
      map.fitBounds(planBounds, boundsOptions);
    };
    window.addEventListener("hashchange", openPlan);
    return () => window.removeEventListener("hashchange", openPlan);
  }, [map]);

  useEffect(() => {
    if (!map || !focus) return;

    // po przejściu z planu miejscowego działki muszą najpierw wrócić na mapę
    const timer = window.setTimeout(() => {
      map.eachLayer((layer) => {
        const plot = layer as L.Polygon & { feature?: Feature };
        // warstwa zaznaczenia ma te same działki, ale bez opisu
        if (plot.feature?.properties?.numer !== focus.numer || !plot.getPopup()) return;
        map.fitBounds(plot.getBounds(), { maxZoom: 17, animate: false });
        plot.openPopup();
      });
    });
    return () => window.clearTimeout(timer);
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
            <div className="map__slot">
            <div
              ref={frame}
              id={PLAN_HASH.slice(1)}
              className={fullscreen ? "map__frame is-fullscreen" : "map__frame"}
              role="region"
              aria-label={t.mapLabel}
            >
              <MapContainer
                ref={setMap}
                bounds={bounds}
                boundsOptions={boundsOptions}
                zoomSnap={0.25}
                maxZoom={19}
                scrollWheelZoom={false}
                dragging={!L.Browser.mobile}
                zoomControl={false}
                className="map__leaflet"
              >
                <WheelZoomOnClick always={fullscreen} />
                <FullscreenView open={fullscreen} />
                <ZoomControl
                  key={language}
                  position="topleft"
                  zoomInTitle={t.zoomIn}
                  zoomOutTitle={t.zoomOut}
                />

                {background === "satellite" && (
                  <TileLayer
                    key="satellite"
                    url="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"
                    attribution="Tiles &copy; Esri"
                    maxZoom={19}
                  />
                )}

                {background === "streets" && (
                  <TileLayer
                    key="streets"
                    url="https://tile.openstreetmap.org/{z}/{x}/{y}.png"
                    attribution="&copy; OpenStreetMap contributors"
                    maxZoom={19}
                  />
                )}

                {showPlan && <PlanLayers language={language} active={activeZone} />}

                <Pane name="cadastre" style={{ zIndex: 445, pointerEvents: "none" }}>
                  <CadastralLayer background={background} />
                </Pane>
                {!showPlan && layers.map(({ id, data }) => (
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
                        ?.addEventListener("click", () => {
                          void closeFullscreen().then(() => onShowInTable(properties.numer ?? ""));
                        });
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

                {!showPlan && <GeoJSON
                  key={`site-${language}-${active}-${background}`}
                  data={site}
                  interactive={false}
                  style={{
                    color: background === "satellite" ? "#ffffff" : "#102a32",
                    weight: 3,
                    fill: false,
                  }}
                />}

                {/* Zaznaczenie ma własną warstwę nad działkami i obrysem inwestycji. */}
                <Pane name="selection" style={{ zIndex: 450 }}>
                  {!showPlan &&
                    outlined.length > 0 &&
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
                  {(["streets", "satellite", "plan"] as const).map((item) => (
                    <button
                      key={item}
                      type="button"
                      aria-pressed={background === item}
                      onClick={() => changeBackground(item)}
                    >
                      {item === "plan" ? t.planTab : t[item]}
                    </button>
                  ))}
                </div>
                <button
                  type="button"
                  className="map__reset"
                  onClick={() => map?.fitBounds(bounds, boundsOptions)}
                >
                  {t.reset}
                </button>
                <FullscreenButton open={fullscreen} onClick={toggleFullscreen} />
              </div>
            </div>
            </div>

            <p className="map__hint">
              <span className="map__hint-mouse">{t.hintMouse}</span>
              <span className="map__hint-touch">{t.hintTouch}</span>
              {showPlan && <> {t.planHint}</>} {showPlan ? t.cadastrePlan : t.cadastre}
            </p>

            {showPlan && (
              <>
                <div className="map__legend" role="group" aria-label={t.zones}>
                  {zoning.map(({ id, symbol, color, use }) => (
                    <button
                      key={id}
                      type="button"
                      aria-pressed={activeZone === id}
                      onClick={() => setActiveZone(activeZone === id ? null : id)}
                    >
                      <span className="map__legend-color" style={{ backgroundColor: color }} />
                      <span>
                        <strong>{symbol}</strong>
                        {use[language]}
                      </span>
                    </button>
                  ))}
                </div>
                <p className="map__source">
                  {t.planSource}{" "}
                  <a href={PLAN_URL} target="_blank" rel="noreferrer">
                    {t.planLink}
                  </a>
                </p>
              </>
            )}

            {!showPlan && (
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
            )}
          </div>
        </div>
      </div>
    </section>
  );
}
