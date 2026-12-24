# Padlizsán Studio v3.0 ALPHA 1 – Új kezelőfelület
2026. december 24.

A kiadás a v2.19.3 BETA (Vizuális betűtípusválasztó) forráskódjára épül.
A cél a kezelőfelület modernizálása, nem a stabil fordítási logika átírása.

## Újdonságok
- Sötét, lila arculat, meglévő Padlizsán logó, bal oldali navigáció.
- Megmaradt a menüsorrend: Fordítás, Haladó beállítások, Sorozatkezelő, Torii API eszközök, QA / AI, Előzmények, Súgó.
- A Fordítás indítása és leállítása, kézi újrapróbálás, Benchmark, statisztika, mentés mindig elérhető a fejlécből.
- Nagy zöld kreditegyenleg, ugyanolyan méretű lila munkamenet-fogyasztás, külön frissítési kártya.
- Két haladási sáv és becsült hátralévő idő, egy helyen.
- Kétoszlopos fordítómodell/API és fordítási beállítások.
- Gyorsugrás az állapothoz, a beállításokhoz, mappákhoz/projektsorhoz és naplóhoz.
- Egységes sötét beviteli mezők, táblázatok, jelölőnégyzetek, görgetősávok.
- A Typeset részletes textbox-szerkesztő a saját görgethető oldalon található; a táblázat magyar fejléceket kapott.
- A meglévő modelllista, tesztelt kreditbecslések, magyar fontlista/előnézet, BYOK, promptok, OCR és minden API-hívás megmaradt.
- Nem került be új API-végpont, külső felületi csomag vagy automatikus TXT/clean mentés.

## Indítás (Windows)
1. Csomagold ki külön mappába. A működő v2.19.3-at tartsd meg!
2. A meglévő Python 3.11-es telepítéssel futtasd a Padlizsan_Studio_inditas.bat fájlt. Ha nincs virtuális környezet, a megszokott telepítő elindul. A requirements.txt nem változott.
3. A meglévő konfiguráció és előzmények helye változatlan: a felhasználó saját mappájában a .padlizsan_studio_config.json és .padlizsan_studio_history.jsonl fájlok. Érdemes biztonsági másolatot készíteni róluk; a konfiguráció API-kulcsokat is tartalmazhat, ne oszd meg.
4. A felület javasolt mérete 1440 × 920, kisebb ablakban görgethető (minimum 1100 × 720).

## Ellenőrzés
- A Python 3.11 nyelvi szintaktikai ellenőrzés sikerült.
- A GUI Linux virtuális képernyőn, Python 3.13 alatt 1440×920 és 1100×720 ablakméretben elindult.
- A hét főmenü és az öt Torii-alfelület bejárása, a modellek/fontok kiválasztása, mentése és visszatöltése, helyi projektsor, prompt- és BYOK-profil hozzáadás/törlés, forrásnyelv-lista, Typeset textbox hozzáadás/törlés, napló, előzmények, gyorsugrás, két haladási sáv és kreditmegjelenítés helyi tesztje sikerült.
- A fordítási motorfüggvények és a modellek/fontok adatainak AST-összehasonlítása igazolta a megtartásukat.
- A Windows-indítás, EXE-építés, tényleges API-kérés és fizetős fordítás nincs élesben tesztelve. Ezért ALPHA 1; először néhány képpel teszteld, mielőtt a teljes csapat átállna.

Készítette: Padlizsánfansub · Powered by Torii Translate API
