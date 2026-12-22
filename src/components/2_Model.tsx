import { useLanguage } from "../lib/language";
import "./2_Model.css";

// ID modelu to końcówka jego adresu na sketchfab.com.
const SKETCHFAB_MODEL_ID = "8094652e793c45db96141dde3e75734a";

const content = {
  pl: {
    eyebrow: "04 — Model inwestycji",
    title: "INTERAKTYWNY MODEL 3D",
    description:
      "Zobacz przestrzenny model inwestycji i poznaj układ terenu, zabudowy oraz najbliższego otoczenia.",
  },
  en: {
    eyebrow: "04 — Development model",
    title: "INTERACTIVE 3D MODEL",
    description:
      "Explore the development in three dimensions: the site layout, the buildings and the immediate surroundings.",
  },
  de: {
    eyebrow: "04 — Projektmodell",
    title: "INTERAKTIVES 3D-MODELL",
    description:
      "Entdecken Sie das räumliche Modell des Projekts: Gelände, Bebauung und nähere Umgebung.",
  },
};

export default function Model() {
  const { language } = useLanguage();
  const t = content[language];

  return (
    <section id="model" className="model section">
      <div className="model__container container">
        <header className="model__header">
          <p className="model__eyebrow">{t.eyebrow}</p>
        </header>

        <div className="model__content">
          <div className="model__intro">
            <h2>{t.title}</h2>

            <p className="model__description">
              {t.description}
            </p>
          </div>

          <div className="sketchfab-embed-wrapper">
            <iframe
              title="Lagoon Peninsula — model 3D"
              allow="fullscreen; xr-spatial-tracking"
              src={`https://sketchfab.com/models/${SKETCHFAB_MODEL_ID}/embed?transparent=1`}
            />
          </div>
        </div>
      </div>
    </section>
  );
}