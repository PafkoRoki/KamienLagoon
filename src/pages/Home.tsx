import { useState } from 'react';
import Header from '../components/0_Header';
import Hero from '../components/1_Hero';
import Footer from '../components/Footer';
import Gallery from '../components/3_Gallery';
import Location from "../components/2_Location";
import Map from "../components/4_Map";
import Model from "../components/2_Model";
import Etap1 from "../components/5_ETAP_I";
import Etap2 from "../components/5_ETAP_II";
import Contact from "../components/6_Contact";
import { plotRowId } from "../lib/parcels";

export default function Home() {
  const [selectedPlot, setSelectedPlot] = useState<string | null>(null);
  const [mapFocus, setMapFocus] = useState<{ numer: string } | null>(null);

  const showOnMap = (numer: string) => {
    setSelectedPlot(numer);
    setMapFocus({ numer });
    document.querySelector(".map__frame")?.scrollIntoView({ block: "center" });
  };

  const showInTable = (numer: string) => {
    const row = document.getElementById(plotRowId(numer));
    const group = row?.closest("details");
    if (group) group.open = true;
    setSelectedPlot(numer);
    row?.scrollIntoView({ block: "center" });
  };

  return (
    <>
      <Header />
      <main>

        <Hero />

        <Location />

        <Gallery />

        <Map focus={mapFocus} onShowInTable={showInTable} />

        <Model />

        <Etap1 selectedPlot={selectedPlot} onShowOnMap={showOnMap} />
        <Etap2 />

        <Contact />

      </main>
      <Footer />
    </>
  )
}
