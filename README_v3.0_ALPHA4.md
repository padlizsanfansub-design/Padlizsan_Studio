# Padlizsán Studio v3.0 ALPHA 4 – Előzmények és kreditfogyasztás

2026. december 24. · A v3.0 ALPHA 3 kiadásra épül.

## Előzmények
- Új Kredit oszlop: a Torii válaszokban szereplő metadata.credits_used projekt-szintű összege. Nem becslés a modell listaárából és nem az esetleg más felhasználók által is módosított egyenlegkülönbségből.
- Összes ismert kreditfogyasztás nagy lila kijelzőn. Az összeg minden mentett bejegyzést figyelembe vesz, miközben a táblázat továbbra is az utolsó 200-at jeleníti meg.
- Régi vagy hiányzó adat: „–”. Részlegesen közölt adatok: a megismert kreditösszeg mellett „+ ?”. Kihagyott vagy gyorsítótárból kiszolgált, feltöltés nélküli projekt: 0 kredit.
- A kézi újrapróbálás ismert kreditfogyasztását külön bejegyzésként menti. Egy projektben több mint 1000 képes, párhuzamos feldolgozásnál is gyűjti a kreditet.
- Előzmények törlése gomb, megerősítéssel. A helyi .padlizsan_studio_history.jsonl fájlt törli; a beállítások, képek, API-kulcsok és a Torii-egyenleg változatlanok. Fordítás alatt a törlés tiltott.
- Fogyasztás csak a jelen verziótól rögzül az előzményekben. Régi rekordok nem tartalmazták a kreditértéket, ezért nem tudjuk utólag pontosan kiszámolni. A kijelzett összeg a mentett képfeltöltési fordítások ismert Torii kreditjeit jelenti, nem a teljes Torii-fiók vagy a BYOK-szolgáltató számláját.

## Teszt
A Linux virtuális képernyős GUI-próbán a helyi előzmények listája, szálbiztos számláló (1250 párhuzamos bejegyzés), szimulált Torii-válaszokkal a valós projektfeldolgozási és kézi újrapróbálási folyamat, hiányos és nulla kreditadatok, az összes mentett rekord összege, törlés/lemondás, futás közbeni védelem és a képek/beállítások megmaradása sikeresen ellenőrizve. Python 3.11 nyelvi szintaktikai ellenőrzés sikerült. Éles Windows és fizetős Torii API próba nem történt.
A fordítási API végpontok, modellek, fontok és az ALPHA 3 működő javításai változatlanok. Nincs új függőség, extra fizetős API-kérés vagy külön TXT/clean fájlmentés.
