# Padlizsán Studio v3.0 ALPHA 6 – GPT token- és költségfigyelő

2026. december 24. · A v3.0 ALPHA 5 kiadásra épül.

## Újdonságok
- Fordítás felső eszköztárában élő GPT token / becsült saját API-díj kijelzés a kreditfigyelő és munkamenet-fogyasztás mellett. A munkamenet a Fordítás indítása gombnál újrakezdődik; a kézi újrapróbálás hozzáadódik.
- Előzmények: a felső kredit és GPT token/forint összesítő immár a kiválasztott heti, havi vagy éves időszakra vonatkozik. A nyilakkal és Ma gombbal együtt frissül. Új GPT token / Ft oszlop minden mentett projekt mellett; a táblázat az utolsó 200 bejegyzést mutatja valamennyi időszakból.
- A projekt- és kézi újrapróbálási token/költségadatok a meglévő helyi előzményfájlba kerülnek. Korábban nem rögzített tokenek/költségek nem rekonstruálhatók (– és + ? jelölés). Az előzmények törlése ezeket az adatokat is törli, a képek és kulcsok érintetlenek.
- A Fordítási statisztika összes tokenkijelzője és a motorok táblázata token / Ft formátumot mutat; a képenkénti részletekben a prompt-, completion- és reasoning-tokenek is olvashatók, ha a Torii közölte őket. Ez továbbra is a programindítástól érkező képválaszokra vonatkozik.
- A hosszú, több ezer képes fordításoknál is szálbiztos számlálás; nincs külön TXT/clean fájl vagy új API-hívás.

## A forintösszeg értelmezése
A tokenek a Torii dokumentált metadata.total_tokens, prompt_tokens, completion_tokens és reasoning_tokens mezőiből származnak. A GPT-token számláló a GPT-hez rendelhető sikeres képkérések adatait összesíti; a vegyes modellekhez nem rendelhető tokenek, régi vagy hiányzó adatok nem kapnak kitalált értéket. A statisztika összes tokenje továbbra is minden modell tokenjét tartalmazza.

A Ft kizárólag a saját GPT API használatának becsült díja. Torii-kredites használatkor 0 Ft saját GPT API-díjat mutat (a Torii-kredit költsége külön marad). A nem közvetlen OpenAI BYOK GPT-költségét (pl. OpenRouter), a tartalékmodelles/vegyes és hiányzó adatokból nem bizonyítható díjakat ismeretlenként jelöli. A sikertelen, tokenadat nélküli kérések esetleges díja nem számítható pontosan.

A közvetlen OpenAI BYOK GPT-modelleknél a standard, normál, nem cache-elt input/output USD árakat használja. A reasoning tokent nem adja kétszer hozzá. A hiányzó input/output bontásnál a normál árakra számított becsült tartományt jeleníti meg, nem kitalált pontos díjat. Gyorsítótárazás, cache-írás, speciális szolgáltatási csomag, adó és banki átváltás eltérítheti a számlát. A kijelzett összeg tájékoztató becslés, nem számlaadat.
 
2026.12.24-i ellenőrzött standard díjak (USD/millió input, output token):
- GPT-6 Luna: 0,10 / 0,50
- GPT-6.1 Terra: 1 / 5
- GPT-6.1 Sol: 2 / 10
- GPT-5.6 Terra: 2 / 12
A hosszú, 272 000 bemeneti token feletti hívások magasabb normál díjával számol, a több hívásból álló összesített hosszú promptnál tartományt adhat.

USD/HUF alapárfolyam 343,45 (MNB, 2026.12.23.). Haladó beállítások / GPT API költségbecslés alatt kézzel módosítható és a beállításokkal együtt menthető. A módosítás az új kérésekre vonatkozik, nem írja át a régi előzményeket.

Források:
https://toriitranslate.com/api
https://developers.openai.com/api/docs/pricing
https://developers.openai.com/api/docs/models/gpt-6.1-sol
https://developers.openai.com/api/docs/models/gpt-5.6-terra
https://mnb.hu/arfolyamok

## Tesztelés
Python 3.11 szintaxis; virtuális Linux Tkinter-ellenőrzés és szimulált Torii API: árképlet, reasoning, hiányzó bontás és becsült tartomány, GPT BYOK/nem BYOK, fallback, 1250 párhuzamos válasz, heti/havi/éves és korábbi időszakok, mentett előzmények, újrapróbálás, kreditvédelem, törlés/lemondás, kis ablakos felület. API-kulcs nem kerül a számláló-adatokba.
Az eredeti fordítási végpontok, kérésparaméterek, modellek, fontok és sorozatkezelő változatlanok. Éles Windows és valódi fizetős API-teszt nem történt.
