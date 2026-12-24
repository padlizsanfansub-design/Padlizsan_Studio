# Padlizsán Studio v3.0 ALPHA 8 – Torii kredit- és költségfigyelő

2026. december 24. · Az ALPHA 7 kiadásra épül.

## Újdonságok

- Fordítási statisztika: Torii kredit / becsült Ft az összesítőn, a motoronkénti táblázatban és a képenkénti részletekben. A grafikon a kreditértékeket mutatja.
- Előzmények: projektenként és a heti, havi, éves kiválasztott időszakban Torii kredit / Ft. A diagram kreditben marad, az időszak összesítője forintot is mutat.
- Munkamenet fogyasztása: kredit / Ft a felső sávban és a nagy állapotkártyán is.
- Haladó beállítások: módosítható kreditcsomag-méret és ár, opcionális, ténylegesen fizetett forintösszeg. A Beállítások mentése gomb tárolja ezeket a korábbi beállításfájlban.

## Számítás

A Torii árlistáján 2026.12.24-én szereplő 6000 kredites (12,99 USD) csomag az alapérték. Az USD/HUF beállítás a meglévő GPT költségbecslésnél állítható; alapértéke 343,45 (MNB, 2026.12.23.). Így 12 kredit ≈ 8,92 Ft, 36 kredit ≈ 26,77 Ft.
Ha ténylegesen kifizetett Ft összeget adsz meg, a program azt osztja a kreditcsomag méretével; egyébként a csomag USD árát szorozza az árfolyammal, és osztja a kreditszámmal. A kijelzés két tizedesre kerekített, a számítás nem kerekíti előre az egységárat.
A forintérték becslés, nem számlaadat; az adó, kedvezmény és fizetési árfolyam eltérhet. A Torii és a saját GPT API díja külön szerepel. A korábbi kreditfogyasztás változatlan, a forintértékét a program az aktuális csomagbeállítás alapján újraszámolja. A GPT korábban rögzített költségadata nem változik. „–” = nincs adat; „+ ?” = részleges adat. Az érvénytelen csomagértékhez nem jelenik meg hamis Ft-becslés.

Források:
- https://toriitranslate.com/pricing
- https://www.mnb.hu/arfolyamok

## Megőrzött működés

A fordítómotor, API-kérések, modellek, fontok, sorozatkezelő, GPT tokenmérés, beállítások és előzmények fájlformátuma, valamint az ALPHA 7 konzol nélküli indítója és tálcaikonja változatlan. Az új kijelzés nem indít extra Torii vagy OpenAI kéréseket, és nem igényel új Python-függőséget. Windowsos indítás: README_v3.0_ALPHA7.md.

Ellenőrizve: felületi teszt Linux/Tk környezetben, csomagárak, pontos forintosítás, hiányzó/részleges adatok, mentés/visszatöltés, heti/havi/éves időszak, futás közbeni újraszámolás, több szálas szimulált fordítás és előzménytörlés. Éles Windows és fizetős API-kérés nem futott.
