import CardNav, { type CardNavItem } from './CardNav'
import LanguageSwitcher from './LanguageSwitcher'
import { useLanguage, type Language } from '../lib/language'
import { EMAIL, PHONE, PHONE_HREF } from '../lib/contact'
import logo from '../assets/logo.svg'
import './0_Header.css'

const base = import.meta.env.BASE_URL

const labels = {
  pl: {
    about: 'O inwestycji', project: 'Projekt', contact: 'Kontakt',
    location: 'LOKALIZACJA', stage1: 'ETAP I', stage2: 'ETAP II', developers: 'DLA DEWELOPERÓW',
    ask: 'ZAPYTAJ O OFERTĘ', map: 'MAPA DZIAŁEK', plan: 'PLAN MIEJSCOWY', model: 'MODEL 3D', call: 'Zadzwoń', write: 'Napisz',
    open: 'Otwórz menu', close: 'Zamknij menu',
  },
  en: {
    about: 'About', project: 'Project', contact: 'Contact',
    location: 'LOCATION', stage1: 'STAGE I', stage2: 'STAGE II', developers: 'FOR DEVELOPERS',
    ask: 'GET IN TOUCH', map: 'PLOT MAP', plan: 'ZONING PLAN', model: '3D MODEL', call: 'Call', write: 'Email',
    open: 'Open menu', close: 'Close menu',
  },
  de: {
    about: 'Über das Projekt', project: 'Projekt', contact: 'Kontakt',
    location: 'LAGE', stage1: 'PHASE I', stage2: 'PHASE II', developers: 'FÜR BAUTRÄGER',
    ask: 'ANFRAGE STELLEN', map: 'GRUNDSTÜCKSKARTE', plan: 'BEBAUUNGSPLAN', model: '3D-MODELL', call: 'Anrufen', write: 'E-Mail an',
    open: 'Menü öffnen', close: 'Menü schließen',
  },
}

function createItems(language: Language): CardNavItem[] {
  const t = labels[language]
  const colors = { bgColor: 'var(--navy)', textColor: 'var(--white)' }
  const section = (label: string, id: string) => ({ label, href: `${base}#${id}`, ariaLabel: label })

  return [
    {
      label: t.about,
      ...colors,
      links: [
        section(t.location, 'location'),
        section(t.stage1, 'Etap_1'),
        section(t.stage2, 'Etap_2'),
        section(t.developers, 'dev'),
      ],
    },
    {
      label: t.project,
      ...colors,
      links: [section(t.map, 'map'), section(t.plan, 'plan-miejscowy'), section(t.model, 'model')],
    },
    {
      label: t.contact,
      ...colors,
      links: [
        section(t.ask, 'contact'),
        { label: PHONE, href: PHONE_HREF, ariaLabel: `${t.call}: ${PHONE}` },
        { label: 'E-MAIL ✉', href: `mailto:${EMAIL}`, ariaLabel: `${t.write}: ${EMAIL}` },
      ],
    },
  ]
}

// Stałe tablice, żeby animacja menu nie była tworzona od nowa przy każdym renderze.
const items = { pl: createItems('pl'), en: createItems('en'), de: createItems('de') }

function Header() {
  const { language } = useLanguage()

  return (
    <header>
      <CardNav
        logo={logo}
        logoAlt="Żółcino Peninsula"
        items={items[language]}
        openLabel={labels[language].open}
        closeLabel={labels[language].close}
        actions={<LanguageSwitcher />}
        baseColor="var(--navy)"
        menuColor="var(--white)"
        ease="power3.out"
      />
    </header>
  )
}

export default Header
