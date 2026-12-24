# Padlizsán Studio v2.14 LTS – Torii 2026 Model Update

## Újdonságok

- Frissített fordítómodell-lista a 2026. szeptemberi Torii felület alapján.
- A GPT-5.4 (2+ kredit) továbbra is választható maradt.
- Új modellek: Gemini 3.7 Flash, GPT-5.6 Terra, Claude Sonnet 5, GPT-5.6 Sol, Claude Opus 5.
- Új **Gondolkodás mértéke** beállítás magyarul: Nincs (letiltva), Alacsony, Közepes, Magas.
- Magyar nyelvű magyarázat a gondolkodási beállításhoz.
- A kiválasztott gondolkodási szint a Torii kérésben `reasoning_effort` mezőként kerül elküldésre.
- A Haladó beállításokban több névvel ellátott BYOK API-kulcs menthető, betölthető, választható és törölhető.
- Külön **Nem használok saját API kulcsot** választás: ilyenkor a Studio nem küld BYOK kulcsot, hanem a Torii krediteket használja.
- A v2.13.x egyetlen korábbi BYOK kulcsa első indításkor automatikusan `Korábbi API kulcs` profilként migrálódik.
- A szövegigazítás feliratai magyarok: Automatikus, Balra, Középre, Jobbra.
- A Typeset szövegdoboz igazítási választása is magyarítva lett, miközben az API felé továbbra is a szükséges angol azonosító megy.
- A meglévő görgetősávok, Sorozatkezelő-menüsorrend és Torii API eszközök változatlanul megmaradtak.

## Megjegyzés

A Torii publikus API-oldala 2026-09-02-án már a frissített v2 upload végpontot, BYOK szolgáltatókat és a részletes válasz-metaadatokat dokumentálja. A Torii webes fordítófelületén a Reasoning Effort választó látható; a Studio ennek megfelelően a `reasoning_effort` mezőt használja.
