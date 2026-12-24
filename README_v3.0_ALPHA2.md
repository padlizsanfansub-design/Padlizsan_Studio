# Padlizsán Studio v3.0 ALPHA 2 – Kreditkijelzés és tömeges fejezetátnevezés

2026. december 24. · A v3.0 ALPHA 1 kiadásra épül.

## Változások
- A Benchmark után a rögzített felső eszköztárban látható a kreditfigyelő (zöld) és a munkamenet fogyasztása (lila). Keskeny ablaknál a számlálók a gombsor alá kerülnek. A nagy kártyák és a kis kijelzők ugyanazokat az értékeket mutatják. Nincs új képenkénti API-lekérdezés.
- A nagy kreditkártyák, a kreditfrissítés, az aktuális sorozat és az összesített haladási sáv, az ETA közvetlenül a Fordítási napló fölé kerültek. Az Állapot gyorslink oda ugrik.
- A naplóban a Projekt X/Y: név sor világoskék, félkövér. A meglévő log-színek változatlanok.
- Sorozatkezelő: egy sorozat / Output mappa – összes sorozat mód. Utóbbiban az Output közvetlen manhwa almappáiban formázza a felismert fejezetmappákat.
- Átnevezési előnézet, jóváhagyás, névütközés-védelem és műveletenkénti jelentés. Nem követ mappalinket vagy junctiont, nem renumbereli a képeket, nem nevezi át a manhwák mappáit. A nem felismerhető fejezetneveket kihagyja és listázza. Fordítás közben az átnevezés tiltott.
- Az eredeti modelllista, fontlista, motor, API végpontok és Benchmark (szálajánlás) változatlanok. Nincs új függőség.

## Tömeges átnevezés használata
1. Sorozatkezelő → Output mappa – összes sorozat, majd Tallózás. Vagy kattints a Fordítás Output mappája gombra, amely automatikusan átveszi a Fordítás célkönyvtárát és kiválasztja a tömeges módot.
2. Válaszd az előtagot, a formátumot (0001, 001, 01, 1) és az előtag utáni szóközt.
3. Átnevezési előnézet: a még változatlan mappák listája.
4. Fejezetmappák átnevezése → jóváhagyás.

Példa: Semmi előtag + 001 formátum: Output/Manhwa1/chapter1 → Output/Manhwa1/001; Output/Manhwa2/chapter11 → Output/Manhwa2/011. Az eredeti fejezetszámot megtartja; nem számozza át egymás után a sorozatokat.
A közvetlen, számozott vagy Chapter/CH/Fejezet jelölésű fejezetmappákat kezeli. Például Chapter 12.5 → 012.5. Egy sorozat módban elérhető maradt a fejezetellenőrzés és a képfájlok külön újraszámozása.

## Teszt és indítás
Külön mappába csomagold ki; a korábbi verziót őrizd meg. Indítsd a Padlizsan_Studio_inditas.bat fájllal. A régi konfiguráció helye változatlan.
A GUI teszt Linux virtuális képernyőn és 1440×920/1100×720 ablakokon sikerült. A három sorozatot tartalmazó 7 fejezetes próbán a képek bájtjai és a manhwamappa nevek megmaradtak. A névütközések, lemondás, linkek, kis/nagybetűs névváltás, fordítás közbeni védelem és beállítás-visszatöltés helyi próbája sikeres. A korábbi működő UI-funkciók regressziós próbája sikerült. Python 3.11 szintaktikai ellenőrzés sikerült. Éles Windows és Torii API fordítás nem történt.
