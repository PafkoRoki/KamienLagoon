import AccordionGallery from "./AccordionGallery";
import { useLanguage } from "../lib/language";
import "./3_Gallery.css";

const images = ["Wiz1.jpg", "Wiz2.jpg", "Wiz3.jpg", "Wiz4.jpg"];

const content = {
  pl: {
    eyebrow: "02 — Galeria",
    title: "POTENCJAŁ INWESTYCYJNY",
    description: [
      "Żółcino Peninsula to rzadko spotykana możliwość realizacji projektu od podstaw na obszarze o tak dużej powierzchni i tak atrakcyjnym położeniu.",
      "W czasach, gdy dostępność dużych terenów nad wodą staje się coraz bardziej ograniczona, nieruchomość stanowi unikalny zasób o znaczącym potencjale wzrostu wartości.",
    ],
    labels: ["Żółcino Peninsula", "Potencjał inwestycji", "Kładka dla pieszych", "Kładka dla pieszych"],
  },
  en: {
    eyebrow: "02 — Gallery",
    title: "INVESTMENT POTENTIAL",
    description: [
      "Żółcino Peninsula is a rare opportunity to develop a project from the ground up on a site of this size in such an attractive location.",
      "At a time when large waterfront sites are becoming increasingly scarce, the property is a unique asset with significant potential for growth in value.",
    ],
    labels: ["Żółcino Peninsula", "Investment potential", "Footbridge", "Footbridge"],
  },
  de: {
    eyebrow: "02 — Galerie",
    title: "INVESTITIONS\u00ADPOTENZIAL",
    description: [
      "Żółcino Peninsula bietet die seltene Möglichkeit, ein Projekt auf einer so großen Fläche in so attraktiver Lage von Grund auf zu entwickeln.",
      "In einer Zeit, in der große Grundstücke am Wasser immer knapper werden, ist die Immobilie ein einzigartiges Gut mit erheblichem Wertsteigerungspotenzial.",
    ],
    labels: ["Żółcino Peninsula", "Investitionspotenzial", "Fußgängerbrücke", "Fußgängerbrücke"],
  },
};

export default function Gallery() {
  const { language } = useLanguage();
  const t = content[language];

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

          <div className="gallery__accordion">
            <AccordionGallery
              radius={14}
              items={images.map((image, index) => ({
                image: `${import.meta.env.BASE_URL}images/${image}`,
                label: t.labels[index],
              }))}
            />
          </div>
        </div>
      </div>
    </section>
  );
}
