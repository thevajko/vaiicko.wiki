PDF kniha z wiki frameworku Vaííčko
===================================

Adresár obsahuje skript build_book.py, ktorý zo stránok wiki (súbory NN-*.md
v nadradenom adresári) vygeneruje PDF knihu Vaiicko-dokumentacia.pdf.

Kniha obsahuje obálku, klikateľný obsah, záložky, zvýraznenie syntaxe kódu,
tabuľky, obrázky a sekvenčný diagram vykreslený zo zápisu Mermaid
(podporované sú len sekvenčné diagramy).

Požiadavky
----------
- Python 3.10 alebo novší
- knižnice zo súboru requirements.txt (nepotrebujú žiadne systémové knižnice)
- pri prvom spustení pripojenie na internet: skript si stiahne fonty DejaVu
  (kvôli slovenskej diakritike) do adresára book/fonts (nie je v gite)

Inštalácia (raz)
----------------
  python3 -m venv book/.venv
  book/.venv/bin/pip install -r book/requirements.txt

  (vo Windows: book\.venv\Scripts\pip install -r book\requirements.txt)

Vygenerovanie knihy
-------------------
Príkaz spustite v koreňovom adresári repozitára wiki:

  book/.venv/bin/python book/build_book.py

Voliteľné parametre:
  --fw-version 3.0.7   verzia frameworku na obálke
  --out subor.pdf      výstupný súbor (predvolene book/Vaiicko-dokumentacia.pdf)
  --wiki adresar       adresár so stránkami wiki (predvolene nadradený adresár)
  --logo obrazok.png   logo na obálke (predvolene book/vaiicko_logo.png)

Poznámky
--------
- Do knihy sa zaradia všetky súbory NN-*.md v abecednom poradí, Home.md nie.
- Kapitoly sú v knihe číslované od 1 (súbor 00-... je Kapitola 1).
- Odkazy medzi stránkami wiki sa v PDF zmenia na odkazy na príslušnú kapitolu.
