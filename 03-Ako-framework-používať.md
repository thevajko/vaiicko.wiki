# Ako framework používať

Predpokladajme, že framework máte nainštalovaný a spustený. Overíte to tak, že po zadaní URL adresy [http://localhost/](http://localhost/) do prehliadača sa
zobrazí úvodná stránka frameworku:

![Úvodná stránka frameworku](images/uvodna_strana_fw_vaiicko.png)

## Ako framework pracuje?

Napriek tomu, že v URL adrese, ktorú ste zadali, nie je špecifikovaná žiadna adresa, framework zobrazil nejakú stránku. Pokiaľ nezadáte žiadne parametre použije
sa nasledovná URL adresa:  `http://localhost/?c=Home&a=index`. Môžete to vyskúšať jej zadaním do
prehliadača: [http://localhost/?c=Home&a=index](http://localhost/?c=Home&a=index).

1. Keď framework dostane žiadosť od používateľa, najskôr v adresári `App/Controllers` nájde súbor, ktorý zodpovedá názvu uvedenému v parametri `c` (c ako
   controller), pričom odstráni koncovku `Controller.php`, v tomto prípade `Home`. V tomto súbore hľadá akciu podľa obsahu parametra `a`(a ako action), našom
   prípade `index`. Akcia zodpovedá metóda danej triedy kontroléra.
2. Metóda vo svojom tele vykoná definovanú aplikačnú logiku a vyberie pohľad, ktorý sa má poslať ako odpoveď na žiadosť používateľa. Ak neuvediete, aký pohľad
   sa má použiť, štandardne sa použije pohľad, ktorý sa nachádza v adresári `App/Views/` v podadresári, ktorý sa volá rovnako ako názov kontroléra. Súbor sa
   volá rovnako ako názov akcie, ku ktorej sa pridá prípona `.view.php`. V našom prípade teda sa použije pohľad `App/Views/Home/index.view.php`.
3. Daný pohľad sa zakomponuje do rozloženia webovej stránky (súbory `*.layout.view.php`) a takto sformovaná odpoveď sa pošle používateľovi ako odpoveď na jeho
   žiadosť.

