import type { Language } from "./language";

export const PHONE = "+48 790 820 114";
export const PHONE_HREF = "tel:+48790820114";
export const EMAIL = "eranpro@wp.pl";

const mail = {
  pl: {
    subject: "Zapytanie: Żółcino Peninsula",
    plotSubject: (plot: string) => `Zapytanie o działkę ${plot}, Żółcino Peninsula`,
    body: "Dzień dobry,\n\nproszę o więcej informacji o inwestycji Żółcino Peninsula.\n\n",
    plotBody: (plot: string, area: string) =>
      `Dzień dobry,\n\nproszę o informację o cenie i dostępności działki ${plot}${area}.\n\n`,
  },
  en: {
    subject: "Enquiry: Żółcino Peninsula",
    plotSubject: (plot: string) => `Enquiry about plot ${plot}, Żółcino Peninsula`,
    body: "Hello,\n\nI would like more information about the Żółcino Peninsula development.\n\n",
    plotBody: (plot: string, area: string) =>
      `Hello,\n\nplease send me the price and availability of plot ${plot}${area}.\n\n`,
  },
  de: {
    subject: "Anfrage: Żółcino Peninsula",
    plotSubject: (plot: string) => `Anfrage zum Grundstück ${plot}, Żółcino Peninsula`,
    body: "Guten Tag,\n\nich bitte um weitere Informationen zum Projekt Żółcino Peninsula.\n\n",
    plotBody: (plot: string, area: string) =>
      `Guten Tag,\n\nbitte teilen Sie mir Preis und Verfügbarkeit des Grundstücks ${plot}${area} mit.\n\n`,
  },
};

const mailto = (subject: string, body: string) =>
  `mailto:${EMAIL}?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(
    body.replace(/\n/g, "\r\n"),
  )}`;

/** Link otwierający gotową wiadomość z ogólnym zapytaniem. */
export const generalMailto = (language: Language) =>
  mailto(mail[language].subject, mail[language].body);

const stageMail = {
  pl: {
    subject: "Zapytanie o Etap II, Żółcino Peninsula",
    body: "Dzień dobry,\n\nproszę o więcej informacji o Etapie II.\n\n",
  },
  en: {
    subject: "Enquiry about Stage II, Żółcino Peninsula",
    body: "Hello,\n\nI would like more information about Stage II.\n\n",
  },
  de: {
    subject: "Anfrage zu Phase II, Żółcino Peninsula",
    body: "Guten Tag,\n\nich bitte um weitere Informationen zu Phase II.\n\n",
  },
};

/** Link otwierający gotową wiadomość o drugim etapie. */
export const stageMailto = (language: Language) =>
  mailto(stageMail[language].subject, stageMail[language].body);

/** Link otwierający gotową wiadomość o konkretnej działce. */
export const plotMailto = (
  language: Language,
  plot: string,
  area?: string | number,
) =>
  mailto(
    mail[language].plotSubject(plot),
    mail[language].plotBody(plot, area ? ` (${area} m²)` : ""),
  );
