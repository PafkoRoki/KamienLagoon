import { Component, lazy, Suspense, useCallback, useState, type ReactNode } from "react";
import "./2_Model.css";

import preview from "../assets/model/podglad.webp";
import { useLanguage } from "../lib/language";
import { formatArea } from "../lib/parcels";
import { PLAN_URL, zoning, type ZoneId } from "../lib/zoning";
import type { ModelMode } from "./SiteModel";

// Silnik 3D pobiera się dopiero po uruchomieniu modelu.
const SiteModel = lazy(() => import("./SiteModel"));

function hasWebGL() {
  const context = document.createElement("canvas").getContext("webgl2");
  context?.getExtension("WEBGL_lose_context")?.loseContext();
  return context !== null;
}

/** Błąd pobierania modelu nie może wyłączyć całej strony. */
class ModelBoundary extends Component<{ onError: () => void; children: ReactNode }, { failed: boolean }> {
  state = { failed: false };

  static getDerivedStateFromError() {
    return { failed: true };
  }

  componentDidCatch() {
    this.props.onError();
  }

  render() {
    return this.state.failed ? null : this.props.children;
  }
}

const modes: ModelMode[] = ["now", "plan", "limits"];

const content = {
  pl: {
    eyebrow: "04 — Model 3D",
    title: "CO TU MOŻNA ZBUDOWAĆ",
    description:
      "Teren w prawdziwej skali, koncepcja zabudowy i ustalenia planu miejscowego. Wybierz strefę, aby zobaczyć jej parametry.",
    start: "Uruchom model 3D",
    loading: "Wczytywanie modelu…",
    failed: "Nie udało się uruchomić modelu 3D w tej przeglądarce",
    alt: "Model terenu z koncepcją zabudowy, widok z lotu ptaka",
    view: "Widok modelu",
    now: "Stan obecny",
    plan: "Koncepcja zabudowy",
    limits: "Dopuszczalna wysokość",
    zones: "Strefy planu miejscowego",
    stage: "Etap",
    use: "Przeznaczenie",
    area: "Powierzchnia strefy",
    height: "Wysokość",
    coverage: "Zabudowa",
    green: "Zieleń",
    upTo: (value: string) => `do ${value}`,
    min: (value: string) => `min. ${value}`,
    floors: (count: number) => `${count} kond.`,
    approx: "ok.",
    hintMouse: "Przeciągnij, aby obrócić. Kliknij model, aby przybliżać go kółkiem myszy.",
    hintTouch: "Przesuń palcem w bok, aby obrócić. Przybliżaj dwoma palcami.",
    limitsNote: "Kolorowe bryły pokazują największą wysokość w strefie, a nie dopuszczalną kubaturę.",
    disclaimer:
      "Budynki pokazują koncepcję, a nie projekt budowlany, i mogą różnić się od parametrów planu. Podane wartości są orientacyjne, wiążący jest wypis z planu.",
    source: "Uchwała nr LIII/422/10 (PDF)",
    data: "Rzeźba terenu i ortofotomapa: GUGiK. Przebieg ul. Żółcińskiej: © OpenStreetMap.",
  },
  en: {
    eyebrow: "04 — 3D model",
    title: "WHAT CAN BE BUILT HERE",
    description:
      "The site at true scale, the development concept and the rules of the local zoning plan. Choose a zone to see its parameters.",
    start: "Start the 3D model",
    loading: "Loading the model…",
    failed: "The 3D model could not start in this browser",
    alt: "Terrain model with the development concept, aerial view",
    view: "Model view",
    now: "Current state",
    plan: "Development concept",
    limits: "Permitted height",
    zones: "Zones of the local plan",
    stage: "Stage",
    use: "Land use",
    area: "Zone area",
    height: "Height",
    coverage: "Site coverage",
    green: "Green area",
    upTo: (value: string) => `up to ${value}`,
    min: (value: string) => `min. ${value}`,
    floors: (count: number) => `${count} storeys`,
    approx: "approx.",
    hintMouse: "Drag to rotate. Click the model to zoom with the mouse wheel.",
    hintTouch: "Swipe sideways to rotate. Zoom with two fingers.",
    limitsNote: "Coloured volumes show the maximum height in each zone, not the permitted building volume.",
    disclaimer:
      "The buildings show a concept, not a building design, and may differ from the parameters of the plan. Figures are indicative; the official extract from the plan is binding.",
    source: "Resolution no. LIII/422/10 (PDF, in Polish)",
    data: "Terrain and aerial imagery: GUGiK. Course of ul. Żółcińska: © OpenStreetMap.",
  },
  de: {
    eyebrow: "04 — 3D-Modell",
    title: "WAS HIER GEBAUT WERDEN KANN",
    description:
      "Das Gelände im echten Maßstab, das Bebauungskonzept und die Vorgaben des Bebauungsplans. Wählen Sie eine Zone, um ihre Parameter zu sehen.",
    start: "3D-Modell starten",
    loading: "Modell wird geladen…",
    failed: "Das 3D-Modell konnte in diesem Browser nicht gestartet werden",
    alt: "Geländemodell mit Bebauungskonzept aus der Luft",
    view: "Modellansicht",
    now: "Heutiger Zustand",
    plan: "Bebauungskonzept",
    limits: "Zulässige Höhe",
    zones: "Zonen des Bebauungsplans",
    stage: "Phase",
    use: "Nutzung",
    area: "Fläche der Zone",
    height: "Höhe",
    coverage: "Bebauung",
    green: "Grünfläche",
    upTo: (value: string) => `bis ${value}`,
    min: (value: string) => `mind. ${value}`,
    floors: (count: number) => `${count} Geschosse`,
    approx: "ca.",
    hintMouse: "Ziehen zum Drehen. Klicken Sie auf das Modell, um mit dem Mausrad zu zoomen.",
    hintTouch: "Seitlich wischen zum Drehen. Mit zwei Fingern zoomen.",
    limitsNote: "Die farbigen Körper zeigen die maximale Höhe je Zone, nicht das zulässige Bauvolumen.",
    disclaimer:
      "Die Gebäude zeigen ein Konzept, keinen Bauentwurf, und können von den Vorgaben des Plans abweichen. Die Werte sind Richtwerte, verbindlich ist der amtliche Planauszug.",
    source: "Beschluss Nr. LIII/422/10 (PDF, polnisch)",
    data: "Gelände und Luftbild: GUGiK. Verlauf der ul. Żółcińska: © OpenStreetMap.",
  },
};

export default function Model() {
  const { language } = useLanguage();
  const t = content[language];
  const [started, setStarted] = useState(false);
  const [ready, setReady] = useState(false);
  const [failed, setFailed] = useState(false);
  const [mode, setMode] = useState<ModelMode>("plan");
  const [selected, setSelected] = useState<ZoneId | null>("4UMW");
  const handleReady = useCallback(() => setReady(true), []);
  const handleError = useCallback(() => {
    setReady(false);
    setFailed(true);
  }, []);

  const start = () => {
    if (hasWebGL()) setStarted(true);
    else setFailed(true);
  };

  const zone = zoning.find(({ id }) => id === selected);
  const rows = zone && [
    [t.use, zone.use[language]],
    [t.area, `${t.approx} ${zone.hectares.toLocaleString(language)} ha`],
    [t.height, `${t.upTo(`${zone.height} m`)}, ${t.floors(zone.floors)}`],
    [t.coverage, `${t.upTo(`${zone.coverage}%`)} (${t.approx} ${formatArea(zone.footprint)} m²)`],
    [t.green, t.min(`${zone.green}%`)],
  ];

  return (
    <section id="model" className="model section">
      <div className="model__container container">
        <header className="model__header">
          <p className="model__eyebrow">{t.eyebrow}</p>
        </header>

        <div className="model__content">
          <div className="model__intro">
            <h2>{t.title}</h2>
            <p className="model__description">{t.description}</p>
          </div>

          <div>
            <div className="model__frame">
              {started && (
                <ModelBoundary onError={handleError}>
                  <Suspense fallback={null}>
                    <SiteModel mode={mode} selected={selected} onSelect={setSelected} onReady={handleReady} />
                  </Suspense>
                </ModelBoundary>
              )}

              {!ready && (
                <div className="model__preview">
                  <img src={preview} alt={t.alt} loading="lazy" />
                  <button type="button" onClick={start} disabled={started || failed}>
                    {failed ? t.failed : started ? t.loading : t.start}
                  </button>
                </div>
              )}

              {ready && (
                <div className="model__modes" role="group" aria-label={t.view}>
                  {modes.map((item) => (
                    <button key={item} type="button" aria-pressed={mode === item} onClick={() => setMode(item)}>
                      {t[item]}
                    </button>
                  ))}
                </div>
              )}
            </div>

            <p className="model__hint">
              <span className="model__hint-mouse">{t.hintMouse}</span>
              <span className="model__hint-touch">{t.hintTouch}</span>
              {mode === "limits" && <> {t.limitsNote}</>}
            </p>

            <div className="model__details">
              <div className="model__zones" role="group" aria-label={t.zones}>
                {zoning.map(({ id, symbol, color, stages }) => (
                  <button
                    key={id}
                    type="button"
                    aria-pressed={selected === id}
                    onClick={() => setSelected(selected === id ? null : id)}
                  >
                    <span className="model__zone-color" style={{ backgroundColor: color }} />
                    <strong>{symbol}</strong>
                    <span>
                      {t.stage} {stages}
                    </span>
                  </button>
                ))}
              </div>

              {zone && rows && (
                <div className="model__card" aria-live="polite">
                  <h3>{zone.symbol}</h3>
                  <dl>
                    {rows.map(([label, value]) => (
                      <div key={label}>
                        <dt>{label}</dt>
                        <dd>{value}</dd>
                      </div>
                    ))}
                  </dl>
                  {zone.note && <p>{zone.note[language]}</p>}
                </div>
              )}
            </div>

            <p className="model__source">
              {t.disclaimer}{" "}
              <a href={PLAN_URL} target="_blank" rel="noreferrer">
                {t.source}
              </a>
              . {t.data}
            </p>
          </div>
        </div>
      </div>
    </section>
  );
}
