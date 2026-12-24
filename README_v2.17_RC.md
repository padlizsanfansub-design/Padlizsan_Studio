# Padlizsán Studio v2.17 RC

A v2.15.2 BETA alapból készült; megmaradt a 11 modell, köztük a GPT-5.6 Terra, és a Torii metadata-alapú statisztika.

Újdonságok:
- Vizuális Typeset vászon (helyi előnézet): kép és szövegdoboz-keretek, egérrel mozgatható dobozok, dupla kattintással szövegszerkesztés. A vászon önmagában nem fogyaszt kreditet.
- Keresés/csere a Typeset dobozok között; többes kijelölés és törlés.
- Figyelmeztetés a naplóban, ha a Torii tartalékmodellt használt.
- Forrásnyelv-szűrés a dokumentált source_langs_whitelist mezővel.
- Pillow függőség a JPG/PNG/WebP képek megjelenítéséhez: install.bat futtatása szükséges.

A vászon nem WYSIWYG: a végleges betűkép és a buborékon belüli tördelés a Torii Typeset végponton készül el. A Torii API nem kínál külön kontúrkövető tördelés-paramétert.

Tesztelés: szintaktikai ellenőrzés megtörtént; Windows GUI és éles API hívás NEM történt. A végleges stabil kiadáshoz felhasználói teszt szükséges.
