import { useState } from "react";
import LiquidDrag from "./LiquidDrag";
import { useLanguage } from "../lib/language";
import "./3_Gallery.css";

// focus: część zdjęcia, która zostaje w kadrze na telefonie
const photos = [
  { file: "falowiec-z-gory.webp", focus: 0.62 },
  { file: "promenada.webp", focus: 0.42 },
  { file: "marina.webp", focus: 0.55 },
  { file: "dziedziniec.webp", focus: 0.52 },
  { file: "kostki.webp", focus: 0.5 },
  { file: "osiedle-zachod.webp", focus: 0.56 },
  { file: "loggie.webp", focus: 0.4 },
  { file: "ogrod.webp", focus: 0.5 },
  { file: "wiezowiec.webp", focus: 0.5 },
  { file: "lot.webp", focus: 0.56 },
  { file: "marina-zachod.webp", focus: 0.62 },
];

const content = {
  pl: {
    eyebrow: "02 — Galeria",
    title: "POTENCJAŁ INWESTYCYJNY",
    description: [
      "Żółcino Peninsula to rzadko spotykana możliwość realizacji projektu od podstaw na obszarze o tak dużej powierzchni i tak atrakcyjnym położeniu.",
      "W czasach, gdy dostępność dużych terenów nad wodą staje się coraz bardziej ograniczona, nieruchomość stanowi unikalny zasób o znaczącym potencjale wzrostu wartości.",
    ],
    alts: [
      "Falowiec z zielonymi dachami i wieżowce nad zalewem, widok z lotu ptaka",
      "Promenada z kawiarniami przy falowcu o zachodzie słońca",
      "Drewniany pomost i żaglówki w marinie, za trzcinami falowiec i wieżowce",
      "Dziedziniec z trawnikiem i małą sceną, w tle wieżowiec",
      "Niskie budynki na zielonym wzniesieniu, pod którym jest wspólny garaż",
      "Osiedle o zachodzie słońca z lotu ptaka: wieżowce, park, boiska i zalew",
      "Elewacja falowca z loggiami i kawiarniami w parterze",
      "Ogród i ścieżka między niskimi budynkami",
      "Wieżowiec z usługami w parterze przy ulicy",
      "Osiedle nad zalewem z lotu ptaka: marina, falowiec, wieżowce i domy",
      "Marina o zachodzie słońca, falowiec i wieżowce odbijają się w wodzie",
    ],
    carousel: "Galeria inwestycji",
    visualisation: "Wizualizacja",
    previous: "Poprzednie zdjęcie",
    next: "Następne zdjęcie",
  },
  en: {
    eyebrow: "02 — Gallery",
    title: "INVESTMENT POTENTIAL",
    description: [
      "Żółcino Peninsula is a rare opportunity to develop a project from the ground up on a site of this size in such an attractive location.",
      "At a time when large waterfront sites are becoming increasingly scarce, the property is a unique asset with significant potential for growth in value.",
    ],
    alts: [
      "Curved residential building with green roofs and towers by the lagoon, aerial view",
      "Promenade with cafés along the curved building at sunset",
      "Timber pier and sailing boats in the marina, the curved building and towers behind the reeds",
      "Courtyard with a lawn and a small stage, a tower behind",
      "Low-rise buildings on a green mound with a shared garage underneath",
      "Aerial view at sunset: towers, park, sports courts and the lagoon",
      "Facade of the curved building with loggias and ground-floor cafés",
      "Garden and path between the low-rise buildings",
      "Residential tower with shops and cafés on the ground floor",
      "Aerial view of the development with the marina, curved building, towers and houses",
      "Marina at sunset with the curved building and towers reflected in the water",
    ],
    carousel: "Project gallery",
    visualisation: "Visualisation",
    previous: "Previous image",
    next: "Next image",
  },
  de: {
    eyebrow: "02 — Galerie",
    title: "INVESTITIONS\u00ADPOTENZIAL",
    description: [
      "Żółcino Peninsula bietet die seltene Möglichkeit, ein Projekt auf einer so großen Fläche in so attraktiver Lage von Grund auf zu entwickeln.",
      "In einer Zeit, in der große Grundstücke am Wasser immer knapper werden, ist die Immobilie ein einzigartiges Gut mit erheblichem Wertsteigerungspotenzial.",
    ],
    alts: [
      "Geschwungenes Wohngebäude mit Gründächern und Hochhäuser am Haff aus der Luft",
      "Promenade mit Cafés am geschwungenen Gebäude bei Sonnenuntergang",
      "Holzsteg und Segelboote in der Marina, hinter dem Schilf das geschwungene Gebäude und Hochhäuser",
      "Innenhof mit Rasen und kleiner Bühne, dahinter ein Hochhaus",
      "Niedrige Wohnhäuser auf einem begrünten Hügel mit gemeinsamer Garage darunter",
      "Quartier bei Sonnenuntergang aus der Luft: Hochhäuser, Park, Sportplätze und Haff",
      "Fassade des geschwungenen Gebäudes mit Loggien und Cafés im Erdgeschoss",
      "Garten und Weg zwischen den niedrigen Wohnhäusern",
      "Wohnhochhaus mit Läden und Cafés im Erdgeschoss",
      "Quartier aus der Luft mit Marina, geschwungenem Gebäude, Hochhäusern und Häusern",
      "Marina bei Sonnenuntergang, Gebäude und Hochhäuser spiegeln sich im Wasser",
    ],
    carousel: "Projektgalerie",
    visualisation: "Visualisierung",
    previous: "Vorheriges Bild",
    next: "Nächstes Bild",
  },
};

export default function Gallery() {
  const { language } = useLanguage();
  const t = content[language];
  const [index, setIndex] = useState(0);

  return (
    <section id="gallery" className="gallery section">
      <div className="gallery__container container">
        <header className="gallery__header">
          <p className="gallery__eyebrow">{t.eyebrow}</p>
        </header>

        <div className="gallery__content">
          <div className="gallery__intro">
            <h2>{t.title}</h2>

            <p className="gallery__description">
              {t.description[0]}
              <br />
              {t.description[1]}
            </p>
          </div>

          <div>
            <LiquidDrag
              className="gallery__drag"
              items={photos.map(({ file, focus }, i) => ({
                image: `${import.meta.env.BASE_URL}images/galeria/${file}`,
                alt: t.alts[i],
                focus,
              }))}
              duration={1}
              onIndexChange={setIndex}
              ariaLabel={t.carousel}
              previousLabel={t.previous}
              nextLabel={t.next}
            />

            <p className="gallery__note">
              <span>{t.visualisation}</span>
              <span>
                {index + 1} / {photos.length}
              </span>
            </p>
          </div>
        </div>
      </div>
    </section>
  );
}
