# Padlizsán Studio v2.13.1 LTS – Output Cleanup Hotfix

## Változás
A normál fejezetfordítás többé nem hoz létre automatikusan `.torii` almappát, Torii JSON/TXT jellegű segédfájlokat vagy `*.clean.png` letisztított képeket.

A kimeneti fejezetmappába normál fordításkor csak a végleges lefordított képek kerülnek.

A külön Torii API eszközök (OCR / Inpaint / Typeset) manuális mentési funkciói megmaradtak, mert ezek csak akkor mentenek fájlt, ha a felhasználó kifejezetten elindítja vagy mentést választ.
