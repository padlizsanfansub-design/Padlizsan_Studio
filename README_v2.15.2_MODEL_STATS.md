Padlizsán Studio v2.15.2 BETA – frissítés a csatolt v2.14.1 LTS alapján

- 10 aktuális Torii API modell + GPT-5.6 Terra megőrizve.
- Fordítási statisztika: kép, kért modell, kredit, token, időzítések, modellpróbálkozások, fallback ok és próbálkozásonkénti reason.
- A statisztika memóriában van, külön fájlt nem ment.
- source_langs_whitelist dokumentált mezőnév javítva.
- API-kulcsot a statisztika nem mutatja.
- GPT-6.1 Sol szerveroldali működése nem ellenőrizhető API-kulcs nélkül; az új statisztika kiírja a Torii által visszaadott hibát.
- A meglévő funkciók megtartva. A csomag Python-szintaxis teszten átment, Windows/API élő teszt szükséges.
