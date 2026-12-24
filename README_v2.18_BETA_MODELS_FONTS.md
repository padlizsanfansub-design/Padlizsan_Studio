# Padlizsán Studio v2.18 BETA – Torii modell- és fontfrissítés

Kiindulás: v2.17 RC, a meglévő szerkesztő és statisztika megtartva.

## Fordítómodellek
A Torii 2026. novemberi API-dokumentációjában felsorolt 13 modell, plusz a korábbi GPT-5.6 Terra. A régi modell nem szerepel a jelenlegi dokumentált 13 modell között: Torii oldali támogatása nem garantált.

## Fontok
A 16 korábbi font mellett 6, a Torii novemberi frissítésében név szerint azonosítható új font szerepel a listában: ShantellSans, Pretendard, Pangolin, PatrickHand, LilitaOne, Mansalva.
A fő Fordítás és a Typeset fontválasztója szerkeszthető, így a Torii API által támogatott további fontnevek kézzel is megadhatók. A pontos 60-as API-fontlistát a publikus weboldal szöveges nézetéből nem lehetett teljesen ellenőrizni; a 44 új font mindegyikét ezért NEM állítjuk be találgatással.
Fontnév beírásakor ügyelj a Torii pontos azonosítójára: ismeretlen fontot a szerver az alapértelmezettre cserélhet.

## Teszt
Python szintaktikai ellenőrzés sikeres. Windows/Torii éles teszt nem történt.
