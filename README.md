# Padlizsán Studio v3.0 ALPHA 17 – Részletes kiadási megjegyzések

- A GitHub Desktop commit Description mezőjének tartalma automatikusan bekerül az új GitHub Release leírásába, a rövid verziószöveg után.
- A Frissítések menüben a csapattagok az ékezetes, többsoros változáslistát is látják a Kiadási megjegyzések alatt, már a frissítés telepítése előtt.
- Üres Description esetén a rövid verziószöveg marad. A megfelelő, taggel megjelölt commit leírását használja, nem a legújabb main commitét.
- Korábbi kiadások leírását a GitHub Releases oldalon kézzel lehet kiegészíteni, EXE-újraépítés nélkül. Létező release szövegét az automatizálás nem írja felül.
- A fordítás, a Sorozatkezelő, a Képösszefűző és a frissítés biztonsági ellenőrzései változatlanok.

**Kiadás:** az ALPHA 16 forrásmappába másold a javítócsomag tartalmát, a rejtett .github mappával együtt. A GitHub Desktop Description mezőjébe írd a részletes változáslistát. Commit, push, majd `v3.0.0-alpha.17` tag és push.

# Padlizsán Studio v3.0 ALPHA 16 – Fejezetfelismerés javítása

- A Sorozatkezelő a fejezetjelölés (Chapter, Ch, CH, Fejezet) után következő számot használja, akkor is, ha a mappa neve teljes sorozatcímmel kezdődik.
- Például `Seniors of Class 005 Raw Chapter 164` → `CH164` a CH előtag, 1-es számozás és szóköz nélküli beállítással. A címben lévő 005-öt figyelmen kívül hagyja.
- A pont, szóköz, kis- és nagybetűs változatok, a tizedes fejezetszámok, a címes és (Official) utótagok, valamint a tisztán számozott fejezetek továbbra is támogatottak.
- Az átnevezés, a rendezés és a fejezetellenőrzés közös felismerést használ. A nem fejezetként jelölt, szöveges nevek számaiból nem következtet; a kétértelmű fejezetjelöléseket biztonságból kihagyja.
- Az előnézet, a névütközés-védelem és a képfájlok változatlanul hagyása megmaradt. Az összefűző és a fordítómotor nem változott.

**Kiadás:** az ALPHA 15 forrásmappába másold a javítócsomag tartalmát. Commit, push, majd `v3.0.0-alpha.16` tag és push. Teszteléshez futtasd a Build_EXE_Windows.bat fájlt a projekt másolatában.

# Padlizsán Studio v3.0 ALPHA 15 – Képösszefűző finomítása

- Az összeillesztési módok kerültek a Képösszefűző fül tetejére; a kijelölt mód teljes sora lila keretet és hátteret, valamint „Kiválasztva” jelölést kapott.
- A Max. kimeneti fájlok módnál menthető **Max. magasság** (pixel) mező, alapérték 40 000. Csak erre a módra vonatkozik. A darabszám célérték, a magasságkorlát elsőbbséget élvez.
- A képek számsorrendben maradnak; a kész képek magassága szerint kiegyensúlyozottabban csoportosít, és eltérő szélesség esetén a tényleges átméretezett magasságot veszi figyelembe.
- Például 20 000 px határnál a 16 000 és 5 000 px kép nem kerül egybe. Pontosan a határértéket elérő kép megengedett. Ha szükséges, több PNG készül a kért darabszámnál.
- Az önmagában túl magas eredeti kép külön, teljes méretben marad, a napló sárga figyelmeztetést ad. Nem vágja vagy kicsinyíti le.
- A többi összeillesztési mód, a forrásképek védelme és az előző funkciók változatlanok.

**Kiadás:** ez a csomag az ALPHA 13 és az ALPHA 14 forrásra is rámásolható. Commit és push, majd `v3.0.0-alpha.15` tag és push. Teszteléshez futtasd a Build_EXE_Windows.bat fájlt a projekt másolatában.

# Padlizsán Studio v3.0 ALPHA 14 – Beépített képösszefűző

A Sorozatkezelőben a Fejezetmappák kezelése mellett megjelent a **Képösszefűző** fül, a Padli Képösszefűző v2.3.2 BETA motorjával és a Studio egységes sötét-lila megjelenésével.

- Négy összeillesztési mód: max. kimeneti fájlok (1–50), képenkénti összeillesztés (1–20), Ashura (2-es), Vortex/Elftoon/Thunderscan (4-es).
- Forrás és választható kimeneti mappa; üres kimenet esetén a forrás alatt `Padli_osszefuzott`. Megmarad a sorozat–fejezet mappaszerkezet. A Fordítás Output mappája és a kijelölt sorozat mappája egy gombbal átvehető.
- Almappák feldolgozása, SHA-256-tal ellenőrzött kész fejezetek kihagyása, százalékos folyamatjelző, indítás/leállítás, színes napló, összesítés és kimenet megnyitása.
- Új PNG-fájlok természetes számsorrendben; eredeti képek változatlanok. A fejezetek biztonságos ideiglenes mappában készülnek el. Idegen fájlokat, ismeretlen tartalmú célmappákat nem ír felül.
- A korábbi önálló összefűző adatbázisa (%LOCALAPPDATA%/PadliKeposszefu/state.sqlite3) kompatibilis. Első indításkor átveszi az önálló összefűző meglévő beállításait, ha vannak; azután a Studio Beállítások mentése gombjával menthetőek.
- API és kredit nélkül működik. Képösszefűzés alatt a Studio fordítása, újraszámozása/átnevezése és a frissítés telepítése nem indítható; bezárás előtt biztonságosan le kell állítani.
- Az ALPHA 13 automatikus újrapróbálása és költségkijelzése változatlan.

**Kiadás:** másold a javítócsomag fájljait az ALPHA 13 forrás gyökerébe. Commit, push, majd `v3.0.0-alpha.14` tag és push. A GitHub Actions készíti a Windows-csomagot.

# Padlizsán Studio v3.0 ALPHA 13 – Automatikus újrapróbálás és költségkijelzés

- A Fordítás menüben új, menthető kapcsoló: **Hibás képek automatikus újrapróbálása**. Alapértelmezésben kikapcsolt, így a korábbi kézi újrapróbálás marad.
- Bekapcsolva egy projekt első fordítási köre után csak a sikertelen képeket próbálja újra, sorban, amíg azok elkészülnek. A kézi újrapróbálás után is folytatódhat, ha a kapcsoló be van kapcsolva.
- Az ismétlések között 5, 10, 20, 40, majd 60 másodperces, megszakítható várakozás van. A Leállítás gomb, a kapcsoló kikapcsolása, illetve a felismert kredit-/jogosultsági hiba megszakítja az ismétlést. A már futó kérés még befejeződhet. A megmaradt hibás képek kézzel újrapróbálhatók.
- A sikeresen újrapróbált képek kikerülnek a hibalistából; a képszámlálók nem számolják őket kétszer. Az új kérések ismert fogyasztása bekerül a projekt előzményeibe.
- A Torii és GPT fogyasztási összesítésekben, az előzményekben és a statisztikában a hiányzó adatok 0-ként (0 Ft) jelennek meg. A részleges adatoknál az ismert összeg látszik, kérdőjel nélkül. A ténylegesen ismert adatok és a hiányjelzők továbbra is megmaradnak a mentett előzményekben. A forintérték becslés, nem számlaadat.
- Az ALPHA 12 Official fejezetnév-javítása és a GitHub-frissítő változatlan.

**Kiadás:** a javítócsomag fájljait a meglévő ALPHA 12 forrás gyökerébe kell másolni, felülírással. Commit, push és a `v3.0.0-alpha.13` tag feltöltése után a GitHub Actions készíti a Windows-kiadást.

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
