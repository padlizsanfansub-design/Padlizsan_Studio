# Padlizsán Studio – GitHub-frissítés (ALPHA 10-től)

## A csapatnak: egyszeri átállás
1. Zárd be a régi Studio-t. Csomagold ki az ALPHA 10-et, és futtasd egyszer az install.bat fájlt. Meglévő ALPHA 9 telepítésbe is bemásolhatod a friss forrásfájlokat; az új telepítő a régi EXE-t lecseréli, a felhasználói mappában lévő meglévő adatokat nem törli.
2. Indítsd a Studio-t a saját asztali parancsikonjáról, amely a Studio_APP/PadlizsanStudio/PadlizsanStudio.exe fájlra mutat.
3. A Frissítések menüben ellenőrizd a nyilvános repository címét. A javasolt alapérték: padlizsanfansub-design/Padlizsan_Studio. Ha a tényleges tároló más nevű, írd át és kattints a Mentés gombra.
4. Frissítések keresése → Letöltés → Telepítés és újraindítás. Az automatikus verzióellenőrzés bekapcsolható, de csak a felhasználó döntésére telepít. ALPHA/BETA/RC kiadások opcionálisan jelennek meg.
5. Újabb kiadás csak akkor jelenik meg, amikor a tárolóban van egy újabb, közzétett GitHub Release, amely tartalmazza a PadlizsanStudio-windows-x64.zip assetet, és a GitHub SHA-256 digest mezője rendelkezésre áll.

A kész GitHub-kiadás közvetlenül használható: a Releases oldalon töltsd le a PadlizsanStudio-windows-x64.zip fájlt, csomagold ki a teljes PadlizsanStudio mappát, és indítsd a benne található EXE-t. A mappa nevét ne változtasd meg. Python vagy helyi EXE-készítés nem szükséges.

Az automatikus frissítés a saját, Windows x64-es, mappás EXE telepítésen támogatott. Forrásból futtatva csak az ellenőrzés elérhető. A telepítés után a korábbi install.bat nem szükséges; a frissítés a kész alkalmazást cseréli, nem építi újra a gépeden. A teljes PadlizsanStudio könyvtár szükséges, beleértve a _internal mappát és a két kiadási jelzőfájlt. A beállítások, képanyagok, Torii/GPT API-kulcsok és az előzmények nem képezik a csomag részét, változatlan helyen maradnak. Az aktuális munkamenet számlálói és a memóriában lévő projektsor újraindításkor megszűnnek.

## GitHub – első létrehozás (a projektgazdának)

- A GitHubon hozz létre egy **nyilvános** repository-t, például a padlizsanfansub-design szervezet/fiók alatt Padlizsan_Studio néven. Csak akkor használd ezt a nevet, ha a tároló a tiéd. Egy már létező tárolónál annak pontos címét használd.
- Az aktuális teljes forrás-ZIP belső mappájának **tartalmát** tedd a repository gyökerébe, beleértve a rejtett .github/workflows/windows-release.yml és .gitignore fájlokat. A ZIP-et magát ne tedd fel, és ne tölts fel API-kulcsot, venv-et, configot vagy előzményfájlt.
- A GitHub Actions workflow a tag push-ra automatikusan készít Windows x64-es, saját ikonos, konzol nélküli teljes programcsomagot és GitHub Release-t. A workflow a repository GITHUB_TOKEN-jét használja írási jogosultsággal, külön API-kulcs nem szükséges. A tag és a studio_version.py VERSION mezője egyezzen.

### Példa Git parancsok (új, üres tároló esetén)

A kicsomagolt forrás mappájában (Git Bash vagy PowerShell, Git telepítve):

    git init
    git add .
    git commit -m "Padlizsán Studio ALPHA 11 – GitHub EXE-készítés javítása"
    git branch -M main
    git remote add origin https://github.com/padlizsanfansub-design/Padlizsan_Studio.git
    git push -u origin main
    git tag v3.0.0-alpha.11
    git push origin v3.0.0-alpha.11

Ha a repository már tartalmaz fájlokat, klónozd le, másold be a forrásokat a klónozott mappába, majd add/commit/push. Ne használj force push-t.

A GitHub Actions fülön várd meg a Windows release futás sikeres befejezését. A Releases fülön ellenőrizd, hogy a kiadás közzétett és a ZIP asset elérhető. Az ALPHA 10 első GitHubos építése az ikon relatív útvonala miatt leállt. Az ALPHA 11 javítja az útvonalakat. Azonos verziót a Studio nem telepít újra.

## Következő verzió kiadása

1. Eddigi változtatásaidat a repo forrásán végezd el.
2. A studio_version.py fájlban módosítsd a VERSION, DISPLAY_VERSION és RELEASE_NOTE értékeket, pl. 3.0.0-alpha.17, 3.0 ALPHA 17 és a rövid újdonság.
3. A GitHub Desktop Summary mezőjébe a rövid címet, a Description mezőjébe a részletes, magyar változáslistát írd. Commit, push main, majd az ehhez a commithoz tartozó új tag (példa):

    git add .
    git commit -m "ALPHA 17" -m "Részletes változáslista az új kiadáshoz."
    git push
    git tag v3.0.0-alpha.17
    git push origin v3.0.0-alpha.17

4. A workflow ellenőrzi a verziót, elkészíti az ikonos EXE-t, elvégzi a saját indítási ellenőrzését, majd közzéteszi a ZIP-et. A Stable verzió tagje például v3.0.0; az ALPHA/BETA/RC tagek előzetes kiadásként jelennek meg. A tag verziószáma mindig növekedjen. Egy már kiadott tag assetjét ne írjuk felül.
5. A csapat a Studio Frissítések menüjében ellenőrizheti és telepítheti.

Az ALPHA 17-től a workflow a címkézett commit Description mezőjét a RELEASE_NOTE rövid szövege után a GitHub Release leírásába másolja, a sortörések és az ékezetek megőrzésével. Üres Description esetén a rövid szöveg marad. Ez a Studio régebbi, GitHub-frissítést támogató verzióiban is megjelenik. Korábbi vagy kézzel létrehozott release leírását a GitHub Releases → Edit menüpontban lehet módosítani; az automatizálás nem írja felül a már létező release szövegét.

## Biztonság és hiba esetén

- Kizárólag a kiválasztott nyilvános tároló publikált kiadásait használja. A GitHub release asset SHA-256 digestjét és fájlméretét ellenőrzi, megakadályozza a ZIP útvonal-kilépést, előkészíti a teljes új mappát, majd a futó Studio bezárása után cserél. A digest nem helyettesít egy független kódaláírást: csak saját, megbízható repository-t adj meg.
- Fordítás közben nem lehet telepíteni. Sikertelen letöltés nem írja felül az alkalmazást.
- Az updater megőrzi a korábbi alkalmazásmappát a Studio_APP mappában .padlizsan-backup-... néven; ha az új EXE indítási tesztje sikertelen, megkísérli a visszaállítást. Ha a helyreállítás nem sikerült, a figyelmeztetés mutatja a mentés helyét. Zárd be a Studio-t, nevezd át a hibás alkalmazásmappát, és az előző mentés mappát nevezd vissza PadlizsanStudio-ra, vagy kérj segítséget. Ne törölj beállítási fájlokat.
- A régi mentés mappákat a sikeres frissítések ellenőrzése után kézzel törölheted tárhely felszabadításához.
- Az ALPHA 11 GitHubos EXE-készítése és az ALPHA 10 → ALPHA 11 beépített frissítése Windows alatt sikeresen lezajlott. A következő kiadásokhoz ugyanezt a folyamatot használjuk.

Dokumentáció:
https://docs.github.com/en/rest/releases/releases
https://docs.github.com/en/rest/releases/assets
