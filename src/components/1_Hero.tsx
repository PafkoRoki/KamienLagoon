import heroLarge from "../assets/hero-large.webp";
import heroSmall from "../assets/hero-small.webp";
import { useLanguage } from "../lib/language";
import "./1_Hero.css";

const content = {
  pl: {
    title: ["28 ha nad wodą,", "230 km od Berlina"],
    description: "Tereny inwestycyjne pod zabudowę mieszkaniową i usługi w Kamieniu Pomorskim.",
    plots: "Zobacz działki",
    ask: "Zapytaj o ofertę",
    alt: "Wizualizacja osiedla nad zalewem: czerwona kładka prowadzi przez trzciny do falowca i wieżowców",
    caption: "Wizualizacja",
  },
  en: {
    title: ["28 ha by the water,", "230 km from Berlin"],
    description: "Development land for housing and commercial use in Kamień Pomorski, Poland.",
    plots: "View the plots",
    ask: "Request an offer",
    alt: "Visualisation of the waterfront development: a red footbridge leads through the reeds to the curved building and towers",
    caption: "Visualisation",
  },
  de: {
    title: ["28 ha am Wasser,", "230 km bis Berlin"],
    description: "Bauland für Wohnen und Gewerbe in Kamień Pomorski, Polen.",
    plots: "Grundstücke ansehen",
    ask: "Angebot anfragen",
    alt: "Visualisierung des Quartiers am Wasser: ein roter Steg führt durch das Schilf zum geschwungenen Gebäude und den Hochhäusern",
    caption: "Visualisierung",
  },
};

export default function Hero() {
  const { language } = useLanguage();
  const t = content[language];

  return (
    <section id="top" className="hero">
      <div className="hero__frame">
        <img
          className="hero__image"
          src={heroLarge}
          srcSet={`${heroSmall} 1100w, ${heroLarge} 1536w`}
          // na telefonie zdjęcie jest kadrowane do wysokości, więc potrzebuje więcej pikseli niż szerokość ekranu
          sizes="(max-width: 700px) 150vh, 100vw"
          alt={t.alt}
          fetchPriority="high"
        />

        <div className="hero__copy">
          <p className="hero__name">Żółcino Peninsula</p>
          <h1>
            {t.title[0]} <br />
            {t.title[1]}
          </h1>
          <p className="hero__description">{t.description}</p>
          <div className="hero__actions">
            <a className="hero__button" href="#Etap_1">
              {t.plots}
            </a>
            <a className="hero__button hero__button--outline" href="#contact">
              {t.ask}
            </a>
          </div>
          <p className="hero__company">Lagoon Developments Poland Sp. z o.o.</p>
        </div>

        <p className="hero__caption">{t.caption}</p>
      </div>
    </section>
  );
}
