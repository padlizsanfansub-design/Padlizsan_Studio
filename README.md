# Padlizsán Studio v3.0 ALPHA 12 – Sorozatkezelő javítása

- A fejezetmappák átnevezése felismeri a szám után álló (Official) vagy Official jelölést is; a jelölés nem kerül bele az új névbe.
- Példa: Ch. 125 (Official) → CH125, a kiválasztott előtag, számozás és szóközbeállítás szerint.
- A névütközés-védelem és az előnézet változatlan.
- Frissíthető a program Frissítések menüjéből, miután a GitHub-kiadás elkészült.

# Padlizsán Studio v3.0 ALPHA 11 – GitHub EXE-készítés javítása

- A GitHubos EXE-készítő teljes elérési útvonalakat használ az ikonhoz és a frissítőhöz.
- Node.js 24-kompatibilis GitHub Actions lépések, magyar kiadási megjegyzések.
- A fordítómotor és a funkciók változatlanok. Az ALPHA 10-ről a Frissítések menüvel lehet áttérni, ha a GitHub-kiadás elkészült.

# Padlizsán Studio v3.0 ALPHA 10 – GitHub-frissítés

Új Frissítések menü: verzióellenőrzés, letöltés, biztonsági másolat, automatikus telepítés és újraindítás. A kiadás GitHub Actions segítségével készül. A mostani egyszeri install.bat telepítés után a jövőben nincs szükség újratelepítésre.

A program továbbra is saját ikonos, konzol nélküli Windows EXE-t használ; a Torii kredit / Ft, GPT token / Ft, előzmények és fordítási funkciók változatlanok. A repository még beállítható. A csapatnak és a projektgazdának szóló részletes útmutató: README_GITHUB_FRISSITES.md.

---

# Padlizsán Studio v2.13 LTS – Torii API Full Integration

A részletes Torii API újdonságok: `README_TORII_API_FULL_2_13.md`.

# Padlizsán Studio v2.11 LTS – Final

Ez a verzió a működő v2.x alapra épül.

## Változások a v2.8-hoz képest

- A teljes **Fordítás főoldal** jobb oldali csúszkával görgethető.
- A napló saját görgetősávja megmaradt.
- Az **⬇ Ugrás az aljára** gomb megmaradt.
- A naplóban a hibák pirossal, figyelmeztetések sárgával, sikeres sorok zölddel jelennek meg.
- Hiba / figyelmeztetés / siker számláló továbbra is látható.

## Fontos

A fordítómotorhoz nem nyúltam. Ez csak felületi javítás, hogy kisebb kijelzőn is le lehessen görgetni a naplóig.

---

## v2.10 LTS – Torii 2026 frissítés

Újdonságok:

- frissített Torii modell- és betűtípuslista;
- új **Forrásnyelvek** kapcsoló a Fordítás főképernyőn;
- részletes **Forrásnyelvi engedélyezési lista** a Haladó beállítások fülön;
- több nyelv hozzáadható és eltávolítható;
- a kiválasztás automatikusan mentődik;
- ha a kapcsoló ki van kapcsolva vagy nincs kiválasztott nyelv, a fordítás a korábbi megszokott módon működik.

### Használat

1. Nyisd meg a **Haladó beállítások** fület.
2. A Forrásnyelvi engedélyezési listánál válassz nyelvet, majd kattints a **Nyelv hozzáadása** gombra.
3. A főképernyőn kapcsold be a **Forrásnyelvek** jelölőt.
4. Indítsd el a fordítást.

A funkció a Torii oldalán is kísérleti. Ha egyes feliratok kimaradnak, kapcsold ki a főképernyőn a **Forrásnyelvek** kapcsolót.


---

## v2.11 LTS – Final

Utolsó finomítások:

- új **Szóköz az előtag után** kapcsoló a Sorozatkezelőben;
- bekapcsolva: `CH 001`, `Chapter 001`, `Fejezet 001`;
- kikapcsolva: `CH001`, `Chapter001`, `Fejezet001`;
- a választás automatikusan mentődik;
- a Súgó felületen megjelenik: **Készítette: Padlizsánfansub csapata**;
- a stabil fordítómotor és a Torii API-hívás változatlan maradt.

Készítette: 🍆 **Padlizsánfansub csapata**  
Powered by Torii Translate API


## v2.12 LTS – Torii 2026 Update
- Fordítólista frissítve: GPT-5.6 Luna és Gemini 3.6 Flash hozzáadva.
- Torii 2026 fontlista rendezve/frissítve a jelenlegi választóhoz.
- Haladó beállítások: több soros, max. 1000 karakteres egyéni fordítási prompt.
- Mentett promptok: név szerinti mentés/frissítés, betöltés és törlés.
- Mentett promptok és aktív prompt megmaradnak a Padlizsán Studio konfigurációjában.
- Meglévő vizuális effekt-védelem (szövegszín, outline, árnyék, glow, gradient) megtartva.
- A stabil Torii v2 upload motor és a kreditvédelem változatlan maradt.
