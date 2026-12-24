import { useState } from "react";
import { EMAIL, PHONE, PHONE_HREF, generalMailto } from "../lib/contact";
import { useLanguage } from "../lib/language";
import "./6_Contact.css";

const content = {
  pl: {
    eyebrow: "06 — Kontakt",
    title: "POROZMAWIAJMY",
    description:
      "Zadzwoń lub napisz, a odpowiemy na pytania o działki, ceny i kolejne etapy. O konkretną działkę zapytasz też wprost z tabeli.",
    phone: "Telefon",
    email: "E-mail",
    call: "Zadzwoń",
    write: "Napisz wiadomość",
    copy: "Kopiuj adres",
    copied: "Skopiowano",
  },
  en: {
    eyebrow: "06 — Contact",
    title: "LET’S TALK",
    description:
      "Call or write to us with any questions about plots, prices and upcoming stages. You can also ask about a specific plot directly from the table.",
    phone: "Phone",
    email: "Email",
    call: "Call",
    write: "Write a message",
    copy: "Copy address",
    copied: "Copied",
  },
  de: {
    eyebrow: "06 — Kontakt",
    title: "SPRECHEN WIR DARÜBER",
    description:
      "Rufen Sie an oder schreiben Sie uns bei Fragen zu Grundstücken, Preisen und weiteren Phasen. Ein bestimmtes Grundstück können Sie auch direkt in der Tabelle anfragen.",
    phone: "Telefon",
    email: "E-Mail",
    call: "Anrufen",
    write: "Nachricht schreiben",
    copy: "Adresse kopieren",
    copied: "Kopiert",
  },
};

export default function Contact() {
  const { language } = useLanguage();
  const t = content[language];
  const [copied, setCopied] = useState(false);

  const copyEmail = async () => {
    try {
      await navigator.clipboard.writeText(EMAIL);
      setCopied(true);
      window.setTimeout(() => setCopied(false), 2000);
    } catch {
      // bez dostępu do schowka adres nadal można zaznaczyć ręcznie
    }
  };

  return (
    <section id="contact" className="contact section">
      <div className="contact__container container">
        <header className="contact__header">
          <p className="contact__eyebrow">{t.eyebrow}</p>
        </header>

        <div className="contact__content">
          <div className="contact__intro">
            <h2>{t.title}</h2>
            <p className="contact__description">{t.description}</p>
          </div>

          <div className="contact__channels">
            <div className="contact__channel">
              <h3>{t.phone}</h3>
              <p className="contact__value">{PHONE}</p>
              <div className="contact__actions">
                <a className="contact__button contact__button--accent" href={PHONE_HREF}>
                  {t.call}
                </a>
              </div>
            </div>

            <div className="contact__channel">
              <h3>{t.email}</h3>
              <p className="contact__value">{EMAIL}</p>
              <div className="contact__actions">
                <a className="contact__button" href={generalMailto(language)}>
                  {t.write}
                </a>
                <button
                  type="button"
                  className="contact__button contact__button--secondary"
                  onClick={copyEmail}
                >
                  <span aria-live="polite">{copied ? t.copied : t.copy}</span>
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
