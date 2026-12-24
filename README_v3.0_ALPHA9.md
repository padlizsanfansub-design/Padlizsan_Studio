# Padlizsán Studio v3.0 ALPHA 9 – Saját Windows tálcaikon

## Frissítés
1. Zárd be a futó Studio-t, és csomagold ki az ALPHA 9 ZIP-et. A korábbi telepítés mappájába is bemásolhatod a friss fájlokat, ha a venv továbbra is működik.
2. Futtasd az install.bat fájlt. Meglévő, működő venv esetén a Parancsikon_keszito.bat is automatikusan elkészíti az új EXE-t (ha még nincs).
3. Várd meg a sikeres EXE-építést és indítási tesztet. Az első build a géptől függően néhány percet is igénybe vehet.
4. Ha a régi Python-ikon rögzítve volt, oldd fel a tálcán. Indítsd a Studio-t a frissített asztali/Start menüs Padlizsan Studio ikonról. Az új futó ikont lehet rögzíteni.
5. Ha a Windows a régi parancsikont még gyorsítótárazza, ellenőrizd a Tulajdonságok → Cél mezőt: a Studio_APP\PadlizsanStudio\PadlizsanStudio.exe fájlra kell mutatnia, nem a pythonw.exe-re és nem BAT-ra.

## Mi változott?
- Az eddigi pythonw.exe indítás helyett a napi parancsikon a valódi PadlizsanStudio.exe futtatható állományt célozza. Maga a fordító ebben a folyamatban fut, nem indít külön Python-folyamatot. A Padlizsán ikon az EXE erőforrásában van, így a Windows a futó EXE ikonját is használhatja.
- A PyInstaller mappás (onedir), ablakos (windowed) buildet készít. A teljes Studio_APP\PadlizsanStudio mappára szükség van, az EXE önmagában nem hordozható. Külön telepítői CMD csak az első építéshez szükséges; a mindennapi indításhoz nincs konzol.
- Az első build után automatikus, API-hívás nélküli ellenőrzés teszteli a csomagolt Python-modulok, Tk és ikon betöltését. Csak sikeres ellenőrzés után jön létre a normál parancsikon.
- Az alkalmazás és a parancsikon új, későbbi verzióktól független AppUserModelID-t használ (Padlizsanfansub.PadlizsanStudio.Desktop), hogy a régi Pythonhoz társított azonosító helyett külön alkalmazásként jelenjen meg.
- A fordító Python-forrása (az indítási verziófelirat kivételével), a Torii kredit- és GPT tokenköltségek, modellek, fontok, sorozatkezelő, vizuális szerkesztő, API-kulcsok és előzmények változatlanok. A Python-forrás mód fejlesztői tartalékként megmaradt.
- A buildhez a requirements.txt-ben már korábban is szereplő PyInstaller használható. Nincs új függőség vagy rendszergazdai jogosultság. A .padlizsan_studio_config.json és a .padlizsan_studio_history.jsonl továbbra is a Windows felhasználói mappában van.

## Ha az építés nem sikerül
A Build_EXE_Windows.bat megmutatja a hibát. A sikeres build után a Parancsikon_keszito.bat újra létrehozza az EXE-re mutató linkeket. Ha a tálcaikon továbbra is régi, a régi rögzítés feloldása és az új futó ikon újbóli rögzítése javasolt; a telepítő nem módosít személyes tálcabeállításokat.

A csomag Python 3.11-szintaxisát és működését, az ikon betöltését, az indítási és előzménykezelési regressziókat Linux/Tk környezetben, valamint a Windows-indítási útvonalakat szimulációban ellenőriztük. A Windowsos EXE tényleges építése és a tálca megjelenése a felhasználó gépén történik; itt nem futtatható Windows Explorer.

Dokumentáció:
https://pyinstaller.org/en/stable/usage.html
https://learn.microsoft.com/windows/win32/shell/appids
