# Padlizsán Studio v3.0 ALPHA 3 – Görgetésvédelem és haladási színek

2026. december 24. · A v3.0 ALPHA 2 kiadás javítása.

- Az aktuális sorozat haladási sávja és felirata világoskék (#55baf7), az összesített haladás lila (#bf91fa).
- Az összes zárt ttk legördülő választó (nyelv, párhuzamos szál, sebességprofil, igazítás, gondolkodás, saját API-kulcs profil, Typeset, Sorozatkezelő stb.) egérgörgős értékváltoztatása le van tiltva.
- A görgő az oldalt görgeti, ha a zárt mező egy görgethető oldalon van. A megnyitott választólistában továbbra is lehet görgetni és kattintással választani. A modellek és fontok saját vizuális választója nem változott.
- Nincs új függőség, API-hívás vagy változtatás a fordítási motorban. Az ALPHA 2 összes funkciója megmaradt.

Teszt: Python 3.11 szintaktikai ellenőrzés, Python 3.13/Tk 8.6 Linux virtuális képernyőn GUI-próba; szimulált MouseWheel és Button-4/5 eseményeknél a magyar célnyelv nem változott, a főoldal görgetése működött. A megnyitott lista görgetése és explicit kiválasztása is működött. A két sáv színét ténylegesen ellenőriztem. Éles Windows és Torii API teszt nem történt.

A korábbi konfiguráció megmarad. Ha az előző verzióban véletlenül más nyelvre állt át a célnyelv, ellenőrizd a Célnyelv értékét az első indítás után.
