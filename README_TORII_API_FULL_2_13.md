# Padlizsán Studio v2.13 LTS – Torii API Full Integration

Ez a verzió a stabil Padlizsán Studio v2.12 LTS alapjára épül, és a Torii 2026-08-16-i publikus API dokumentációjában szereplő fő végpontokat integrálja.

## Újdonságok

- Translate: választható text_align (auto/left/center/right), stroke kikapcsolás, minimum fontméret, bubbles-only, custom prompt, context, BYOK.
- Context chain: opcionálisan a Torii által visszaadott kontextust továbbviszi a következő képre. Context chain esetén a projekt 1 szálon, sorrendben fut.
- Szerkesztési sidecar: a Translate válasz `text` metaadatait és az `inpainted` clean képet `.torii` almappába menti, így később újra typesetelhető.
- OCR API: részletes OCR, fontméret, szög, igazítás, irány, nyelv és confidence megjelenítéssel; JSON export; közvetlen átadás a Typeset szerkesztőnek.
- Inpaint API: eredeti kép + maszk alapján önálló inpaint művelet.
- Typeset API: textboxonként szerkeszthető szöveg, pozíció / polygon OBB, igazítás, fill, stroke, direction, angle, source_lang és fontsize; globális font/min font/stroke beállítás.
- Nyers szövegfordítás: a Translate végpont `texts` módjának kezelőfelülete.
- Kreditmegosztás: Torii felhasználónak e-mail cím alapján kredit küldhető külön megerősítéssel.
- Modell- és fontlista frissítve a rendelkezésre álló Torii felület alapján.

## Fontos

A Torii API publikus dokumentációja szerint az OCR 1 kredit, az Inpaint 0,02 kredit, a Typeset 0,02 kredit, míg a Translate változó kreditköltségű. A program nem futtat automatikus újrapróbálást a fordítási hibákra, így a stabil kreditvédelem megmaradt.

A Typeset szerkesztő a Torii dokumentált mezőket használja; nem küld nem dokumentált glow/shadow mezőket a szervernek.
