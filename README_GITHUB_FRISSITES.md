# Padlizsán Studio – GitHub-frissítés (ALPHA 10-től)

## A csapatnak: egyszeri átállás
1. Zárd be a régi Studio-t. Csomagold ki az ALPHA 10-et, és futtasd egyszer az install.bat fájlt. Meglévő ALPHA 9 telepítésbe is bemásolhatod a friss forrásfájlokat; az új telepítő a régi EXE-t lecseréli, a felhasználói mappában lévő meglévő adatokat nem törli.
2. Indítsd a Studio-t a saját asztali parancsikonjáról, amely a Studio_APP/PadlizsanStudio/PadlizsanStudio.exe fájlra mutat.
3. A Frissítések menüben ellenőrizd a nyilvános repository címét. A javasolt alapérték: padlizsanfansub-design/Padlizsan_Studio. Ha a tényleges tároló más nevű, írd át és kattints a Mentés gombra.
4. Frissítések keresése → Letöltés → Telepítés és újraindítás. Az automatikus verzióellenőrzés bekapcsolható, de csak a felhasználó döntésére telepít. ALPHA/BETA/RC kiadások opcionálisan jelennek meg.
5. Újabb kiadás csak akkor jelenik meg, amikor a tárolóban van egy újabb, közzétett GitHub Release, amely tartalmazza a PadlizsanStudio-windows-x64.zip assetet, és a GitHub SHA-256 digest mezője rendelkezésre áll.

Az automatikus frissítés a saját, Windows x64-es, mappás EXE telepítésen támogatott. Forrásból futtatva csak az ellenőrzés elérhető. A telepítés után a korábbi install.bat nem szükséges; a frissítés a kész alkalmazást cseréli, nem építi újra a gépeden. A teljes Studio_APP/PadlizsanStudio könyvtár szükséges. A beállítások, képanyagok, Torii/GPT API-kulcsok és az előzmények nem képezik a csomag részét, változatlan helyen maradnak. Az aktuális munkamenet számlálói és a memóriában lévő projektsor újraindításkor megszűnnek.

## GitHub – első létrehozás (a projektgazdának)

- A GitHubon hozz létre egy **nyilvános** repository-t, például a padlizsanfansub-design szervezet/fiók alatt Padlizsan_Studio néven. Csak akkor használd ezt a nevet, ha a tároló a tiéd. Egy már létező tárolónál annak pontos címét használd.
- A ZIP belső Padlizsan_Studio_v3.0_ALPHA10 mappájának **tartalmát** tedd a repository gyökerébe, beleértve a rejtett .github/workflows/windows-release.yml és .gitignore fájlokat. A ZIP-et magát ne tedd fel, és ne tölts fel API-kulcsot, venv-et, configot vagy előzményfájlt.
- A GitHub Actions workflow a tag push-ra automatikusan készít Windows x64-es, saját ikonos, konzol nélküli teljes programcsomagot és GitHub Release-t. A workflow a repository GITHUB_TOKEN-jét használja írási jogosultsággal, külön API-kulcs nem szükséges. A tag és a studio_version.py VERSION mezője egyezzen.

### Példa Git parancsok (új, üres tároló esetén)

A kicsomagolt forrás mappájában (Git Bash vagy PowerShell, Git telepítve):

    git init
    git add .
    git commit -m "Padlizsan Studio ALPHA 10 GitHub updater"
    git branch -M main
    git remote add origin https://github.com/padlizsanfansub-design/Padlizsan_Studio.git
    git push -u origin main
    git tag v3.0.0-alpha.10
    git push origin v3.0.0-alpha.10

Ha a repository már tartalmaz fájlokat, klónozd le, másold be a forrásokat a klónozott mappába, majd add/commit/push. Ne használj force push-t.

A GitHub Actions fülön várd meg a Windows release futás sikeres befejezését. A Releases fülön ellenőrizd, hogy a kiadás közzétett és a ZIP asset elérhető. Az ALPHA 10 tag alapkiadás, azonos verziót a Studio nem telepíti újra.

## Következő verzió kiadása

1. Eddigi változtatásaidat a repo forrásán végezd el.
2. A studio_version.py fájlban módosítsd a VERSION, DISPLAY_VERSION és RELEASE_NOTE értékeket, pl. 3.0.0-alpha.11, 3.0 ALPHA 11 és a rövid újdonság.
3. Commit, push main, majd új tag (példa):

    git add .
    git commit -m "ALPHA 11"
    git push
    git tag v3.0.0-alpha.11
    git push origin v3.0.0-alpha.11

4. A workflow ellenőrzi a verziót, elkészíti az ikonos EXE-t, elvégzi a saját indítási ellenőrzését, majd közzéteszi a ZIP-et. A Stable verzió tagje például v3.0.0; az ALPHA/BETA/RC tagek előzetes kiadásként jelennek meg. A tag verziószáma mindig növekedjen. Egy már kiadott tag assetjét ne írjuk felül.
5. A csapat a Studio Frissítések menüjében ellenőrizheti és telepítheti.

## Biztonság és hiba esetén

- Kizárólag a kiválasztott nyilvános tároló publikált kiadásait használja. A GitHub release asset SHA-256 digestjét és fájlméretét ellenőrzi, megakadályozza a ZIP útvonal-kilépést, előkészíti a teljes új mappát, majd a futó Studio bezárása után cserél. A digest nem helyettesít egy független kódaláírást: csak saját, megbízható repository-t adj meg.
- Fordítás közben nem lehet telepíteni. Sikertelen letöltés nem írja felül az alkalmazást.
- Az updater megőrzi a korábbi alkalmazásmappát a Studio_APP mappában .padlizsan-backup-... néven; ha az új EXE indítási tesztje sikertelen, megkísérli a visszaállítást. Ha a helyreállítás nem sikerült, a figyelmeztetés mutatja a mentés helyét. Zárd be a Studio-t, nevezd át a hibás alkalmazásmappát, és az előző mentés mappát nevezd vissza PadlizsanStudio-ra, vagy kérj segítséget. Ne törölj beállítási fájlokat.
- A régi mentés mappákat a sikeres frissítések ellenőrzése után kézzel törölheted tárhely felszabadításához.
- Nem történt valós GitHub publikálás ebben a csomagban. A repository létrehozása/feltöltése, egy valódi Windowsos Actions futtatás és egy próba ALPHA 11 frissítés szükséges a teljes online lánc ellenőrzéséhez.

Dokumentáció:
https://docs.github.com/en/rest/releases/releases
https://docs.github.com/en/rest/releases/assets
