# Padlizsán Studio v3.0 ALPHA 7 – CMD nélküli indítás és tálcaikon

2026. december 24. · Az ALPHA 6 kiadásra épül.

## Indítás Windows alatt

1. Csomagold ki a teljes ZIP-et.
2. Ha a program mappájában még nincs működő venv, futtasd egyszer az install.bat fájlt. A függőségek telepítése után frissíti az asztali és Start menüs parancsikont.
3. Ha a venv már létezik, elegendő a Parancsikon_keszito.bat futtatása: a régi asztali Padlizsan Studio.lnk parancsikont frissíti az aktuális mappa elérési útjával.
4. A mindennapi indításhoz a friss asztali Padlizsan Studio ikont használd. A cél a venv ablakos pythonw.exe-je, amely a Padlizsan_Studio.pyw indítót futtatja. Ezért a Studiohoz nem nyílik külön CMD-ablak.
5. A Padlizsan_Studio.pyw fájl közvetlenül is használható, ha a Windows a .pyw fájlokat a Pythonhoz társítja. Ha nincs telepített venv, érthető hibaablak jelenik meg.
6. A régi BAT indítók is megmaradtak: ezek egyszeri telepítést indíthatnak, ha még nincs venv, majd elindítják a pythonw folyamatot és kilépnek. A BAT saját konzolja röviden felvillanhat. A teljesen konzol nélküli napi indításhoz a friss parancsikon (vagy a .pyw) szükséges.

## Tálcaikon

- A Studio saját, verziófüggetlen Windows AppUserModelID-t kapott: Padlizsanfansub.PadlizsanStudio. A program ezt a Tk ablak létrehozása előtt állítja be.
- A PadlizsanStudio.ico az alapértelmezett Tk ablakikon, és külön a natív Win32 nagy/kis ablakikon is beállításra kerül. Az ikon meglévő 16–256 px-es változatai megmaradtak.
- Az asztali és Start menüs parancsikon ugyanazt az ikonfájlt és lehetőség szerint ugyanazt az AppUserModelID-t használja. Az alkalmazásazonosító beállítása nem szükséges a konzol nélküli indításhoz; ha a Windows korlátozza a parancsikon-tulajdonság mentését, az indító ettől még elkészül, és a program saját azonosítóját beállítja.
- Ha a régi Python- vagy CMD-ikon konkrétan a tálcára volt rögzítve, oldd fel a régi rögzítést, majd az újonnan indított Studio ikonját rögzítsd. A telepítő nem módosítja automatikusan a személyes tálcabeállításokat.
- A Windows ikon-gyorsítótára miatt régi, korábban rögzített ikon átmenetileg megmaradhat. Ne törölj kézzel rendszerfájlokat; az új parancsikon használata és újrarögzítés a javasolt megoldás.

## Opcionális EXE

A működő Build_EXE_Windows.bat továbbra is ablakos (windowed) EXE-t készít a saját ikonnal, de nem szükséges az új konzol nélküli Python-indításhoz. A Parancsikon_EXE_keszito.bat az új vagy korábbi néven készült EXE-hez is létrehozza az egyedi ikonos parancsikont.

## Teszt és kompatibilitás

- Python 3.11 szintaxis; szimulált Win32 API teszt az alkalmazásazonosító, nagy/kis ikon és 64 bites ablak-/ikonhandle kezelésére.
- Az ablakos indító hiányzó venv, meglévő venv és globális Pythonból történő átindítás eseteinek szimulált ellenőrzése. Szóközös és ékezetes útvonalak.
- A korábbi ALPHA 6 GUI-, token-, kredit-, párhuzamos feldolgozási és előzménytörlési regressziós tesztje is sikeres. A fordító, modellek, Torii API, beállítások, token és sorozatkezelő változatlan.
- Éles Windows tálca, PowerShell/COM parancsikon és tényleges Windows pythonw indítás nem volt közvetlenül futtatható ebben a Linuxos tesztkörnyezetben; a Windowsos próba szükséges.
- Nincs új Python-függőség, rendszergazdai jogosultság vagy új Torii API-hívás. A beállítások és előzmények a korábbi helyükön maradnak.

A Windows alkalmazásazonosítók dokumentációja:
https://learn.microsoft.com/windows/win32/shell/appids
https://learn.microsoft.com/en-us/windows/win32/api/shobjidl_core/nf-shobjidl_core-setcurrentprocessexplicitappusermodelid
