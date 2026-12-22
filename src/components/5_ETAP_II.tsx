"use client";

import { useState } from "react";
import "./5_ETAP.css";


import PlotPrice from "./PlotPrice";
import { useLanguage, type Language } from "../lib/language";
import { translateStatus } from "../lib/parcels";

type ParcelProperties = {
  id?: string;
  numer?: string;
  area?: string | number;
  status?: string;
  price?: string | number;
};

type Feature = {
  properties?: ParcelProperties;
};

type Category = {
  name: string;
  color: string;
  data: {
    features: Feature[];
  };
};

// Etap II to teren inwestycji poza Etapem I. Powierzchnia wyliczona z granic EGiB, w przybliżeniu.
const categories: Category[] = [
  {
    name: "ETAP II",
    color: "#2d2d2d",
    data: {
      features: [
        {
          properties: {
            id: "ETAP II",
            area: "162 500",
            status: "W trakcie przygotowania",
          },
        },
      ],
    },
  },
];

const translations = {
  pl: {
    eyebrow: "04 — Etapy inwestycji",
    title: "ETAP II",
    approx: "ok.",
    site: "Teren Etapu II",
    description:
      "Sprawdź dostępne działki, ich powierzchnię, status oraz cenę.",
    number: "Numer",
    area: "Powierzchnia",
    status: "Status",
    price: "Cena",
    plan: "zasięg na planie inwestycji",
    available: "Dostępna",
    unavailable: "Niedostępna",
    stage2: "ETAP II",
    soon: "Wkrótce więcej działek",
  },
  en: {
    eyebrow: "04 — Investment Stages",
    title: "STAGE II",
    approx: "approx.",
    site: "Stage II site",
    description:
      "Check the available plots, their area, status and price.",
    number: "Number",
    area: "Area",
    status: "Status",
    price: "Price",
    plan: "extent on the site plan",
    available: "Available",
    unavailable: "Unavailable",
    stage2: "STAGE II",
    soon: "More plots coming soon",
  },
  de: {
    eyebrow: "04 — Investitionsphasen",
    title: "PHASE II",
    approx: "ca.",
    site: "Gelände der Phase II",
    description:
      "Prüfe verfügbare Grundstücke, ihre Fläche, den Status und den Preis.",
    number: "Nummer",
    area: "Fläche",
    status: "Status",
    price: "Preis",
    plan: "Umfang im Lageplan",
    available: "Verfügbar",
    unavailable: "Nicht verfügbar",
    stage2: "PHASE II",
    soon: "Weitere Grundstücke folgen bald",
  },
} satisfies Record<Language, Record<string, string>>;

export default function Spis() {
  const { language } = useLanguage();
  const [selectedFeature, setSelectedFeature] =
    useState<Feature | null>(null);

  const t = translations[language];

  return (
    <section id="Etap_2" className="spis section">
      <div className="spis__container container">
        <header className="spis__header">
          <p className="spis__eyebrow">{t.eyebrow}</p>
        </header>

        <div className="spis__content">
          <div className="spis__intro">
            <h2>{t.title}</h2>
            <p className="spis__description">{t.description}</p>
          </div>

           <img
              src={`${import.meta.env.BASE_URL}icons/Etap_2.png`}
              alt={`${t.title}: ${t.plan}`}
              className="spis__image"
            />

          <div className="spis__tables">
            {categories.map((category) => (
              <div className="spis__category" key={category.name}>
                <div className="spis__category-header">
                  <h3>{t.site}</h3>
                </div>

                <div className="spis__table-wrapper">
                  <table className="parcel-table">
                    <thead>
                      <tr>
                        <th>{t.number}</th>
                        <th>{t.area}</th>
                        <th>{t.status}</th>
                        <th>{t.price}</th>
                      </tr>
                    </thead>

                    <tbody>
                      {category.data.features.map((feature, index) => {
                        const properties = feature.properties ?? {};
                        const key = properties.id ?? `${category.name}-${index}`;

                        return (
                          <tr
                            key={key}
                            className={
                              selectedFeature === feature ? "is-selected" : ""
                            }
                            onClick={() => setSelectedFeature(feature)}
                          >
                            <td>{properties.numer ?? t.title}</td>
                            <td>
                              {properties.area
                                ? `${t.approx} ${properties.area} m²`
                                : "-"}
                            </td>
                            <td>
                              <span className="parcel-status">
                                {properties.status
                                  ? translateStatus(properties.status, language)
                                  : t.available}
                              </span>
                            </td>
                            <td>
                              <PlotPrice {...properties} isStage />
                            </td>
                          </tr>
                        );
                      })}
                    </tbody>
                  </table>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </section>
  );
}