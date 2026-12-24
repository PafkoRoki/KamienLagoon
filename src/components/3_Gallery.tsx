import { useState } from "react";
import LiquidDrag from "./LiquidDrag";
import { useLanguage } from "../lib/language";
import "./3_Gallery.css";

// focus: część zdjęcia, która zostaje w kadrze na telefonie
const photos = [
  { file: "marina.webp", focus: 0.6 },
  { file: "ulica.webp", focus: 0.45 },
  { file: "kladka-wejscie.webp", focus: 0.6 },
  { file: "zachod.webp", focus: 0.5 },
  { file: "lot.webp", focus: 0.58 },
  { file: "falowiec.webp", focus: 0.62 },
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
      "Marina z żaglówkami przy drewnianym pomoście, w tle falowiec i wieżowce",
      "Główna ulica osiedla z chodnikiem, drzewami, kawiarniami i sklepami w parterach",
      "Czerwona kładka prowadząca przez trzciny do falowca",
      "Osiedle o zachodzie słońca z lotu ptaka: wieżowce, park, boiska i marina",
      "Osiedle nad zalewem z lotu ptaka: marina, falowiec, wieżowce i domy",
      "Falowiec z zielonymi dachami i wieżowce nad zalewem, widok z lotu ptaka",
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
      "Marina with sailing boats along a timber pier, the curved building and towers behind",
      "Main street with a tree-lined pavement, cafés and shops on the ground floors",
      "Red footbridge leading through the reeds to the curved building",
      "Aerial view at sunset: towers, park, sports courts and marina",
      "Aerial view of the development with the marina, curved building, towers and houses",
      "Curved residential building with green roofs and towers by the lagoon, aerial view",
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
      "Marina mit Segelbooten am Holzsteg, dahinter das geschwungene Gebäude und Hochhäuser",
      "Hauptstraße mit Gehweg, Bäumen, Cafés und Läden in den Erdgeschossen",
      "Roter Steg durch das Schilf zum geschwungenen Gebäude",
      "Quartier bei Sonnenuntergang aus der Luft: Hochhäuser, Park, Sportplätze und Marina",
      "Quartier aus der Luft mit Marina, geschwungenem Gebäude, Hochhäusern und Häusern",
      "Geschwungenes Wohngebäude mit Gründächern und Hochhäuser am Haff aus der Luft",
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
