# Padlizsán Studio v3.0 ALPHA 5 – Grafikonok és vizuális statisztika

2026. december 24. · A v3.0 ALPHA 4 kiadásra épül.

## Előzmények
- Lila oszlopdiagram a mentett, ismert Torii kreditfogyasztásról, az oszlopok fölött az összeggel.
- Heti: hétfőtől vasárnapig 7 nap. Havi: a naptári hónap minden napja. Éves: januártól decemberig 12 hónap.
- Nyilakkal korábbi/későbbi időszakokra lehet lépni, a Ma gomb visszatér a jelenlegi időszakra.
- A kijelölt időszak teljes ismert kreditje, sikeres képei, bejegyzései és hiányos kreditadatú bejegyzései. Kisebb ablakban vagy hosszú kreditértékek esetén vízszintes görgetés.
- A teljes mentett előzményfájlt összesíti, nem csak a táblázat utolsó 200 sorát. ? = hiányzó adat, + ? = részleges adat. A régi rekordok hiányzó kreditadata nem becsülhető meg. Az ALPHA 4 előzményfájlja kompatibilis.

## Fordítási statisztika
- Sötét, színes műszerfal: képválaszok, ismert kredit, ismert token és modellváltások.
- Motoronként külön kék képszám- és lila kreditdiagram, külön skálával. Táblázat: motor, képek, kredit, átlagos kredit/kép (ismert kreditű képekből), tokenek, modellváltások.
- Ha a Torii tényleges modellt közöl a tartalékmodell vagy sikeres kísérlet mezőjében, azt használja; egyébként a kért modellhez sorolja és ezt feltünteti.
- A kredit a teljes válasz metadata.credits_used adata; nem a modell becsült ára és nem az egyes próbálkozások külön költsége.
- Az összesítő a programindítástól érkező Torii képválaszokat gyűjti, több mint 1000 képes párhuzamos munkákban is. A képenkénti részletek az utolsó 1000 válasz, továbbra is időkkel, fallback-kel és kísérletekkel. A helyben kihagyott/gyorsítótárazott képek nem API-válaszok.
- Frissítés gomb. A statisztika memóriában marad; újraindításkor nullázódik. Az előzménygrafikon ezzel szemben a mentett projektadatokból épül.

## Sorozatkezelő
- Színes napló: sikeres = zöld, előnézet és információ = világoskék, kihagyás = sárga, hiba = piros.
- Saját sötét megerősítő ablak a fejezetmappák átnevezése előtt; jóváhagyás vagy Mégse.
- Befejező ablak színes összesítőkkel és görgethető sikeres/kihagyott/hibás fejezetlistával. A képek újraszámozásának sikeres lezárásához is összesítő ablak társul.
- A meglévő fájlrendszer-műveletek, ütközésvédelem és a fordítás közbeni átnevezési tiltás változatlanok.

## Teszt és korlátok
- Python 3.11 szintaktikai ellenőrzés és Linux virtuális kijelzőn futó Tkinter GUI-tesztek: heti/havi/éves időszak, szökőév, hiányzó/részleges/0 kredit, 1250 párhuzamos válasz, modellváltás, átnevezés jóváhagyása és lemondása, kötegelt átnevezés ütközésekkel, képfájlok megmaradása.
- Az ALPHA 4 szimulált párhuzamos fordítási, kézi újrapróbálási, kredit- és előzménytörlési regressziós tesztje is sikeres.
- Éles Windows és fizetős Torii API próba nem történt.
- Nincs új függőség, extra API-hívás, és nincs külön TXT/clean fájlmentés. A működő fordítómotor, API-paraméterek, beállítások, modellek és betűtípusok megmaradtak.
