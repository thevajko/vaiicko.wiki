# Ako používať framework

Predpokladajme, že framework máte nainštalovaný a spustený. Overíte to tak, že po zadaní URL adresy [http://localhost/](http://localhost/) sa v prehliadači
zobrazí úvodná stránka frameworku:

![Úvodná stránka frameworku!](images/uvodna_strana_fw_vaiicko.png "Úvodná stránka frameworku")

## Ako framework pracuje?

Napriek tomu, že v URL adrese, ktorú ste zadali, nie je špecifikovaná žiadna adresa, framework zobrazil nejakú stránku. Pokiaľ nezadáte žiadne parametre použije
sa nasledovná URL adresa:  `http://localhost/?c=Home&a=index`. Môžete to vyskúšať jej zadaním do prehliadača.

Proces spracovania požiadavky až po vrátenie odpovede je nasledovný:

1. Keď framework dostane žiadosť od používateľa, najskôr v adresári `App/Controllers` nájde súbor, ktorý zodpovedá názvu uvedenému v parametri `c` (c ako
   _controller_), pričom odstráni koncovku `Controller.php`, v tomto prípade výsledkom bude `Home`. Požadovanú triedu vytvorí.
2. V tejto triede hľadá metódu podľa obsahu parametra `a` (a ako _action_), našom prípade `index`. Metóda danej triedy kontroléra zodpovedá akcii.
3. Metóda vo svojom tele vykoná definovanú aplikačnú logiku a vyberie pohľad, ktorý sa má poslať ako odpoveď na žiadosť používateľa. Ak neuvediete, aký pohľad
   sa má použiť, štandardne sa použije pohľad, ktorý sa nachádza v adresári `App/Views/` v podadresári, ktorý sa volá rovnako ako názov kontroléra. Súbor sa
   volá rovnako ako názov akcie, ku ktorému sa pridá prípona `.view.php`. V našom prípade teda sa použije pohľad `App/Views/Home/index.view.php`.
4. Daný pohľad sa zakomponuje do vybraného rozloženia webovej stránky podľa nastavenia v konfigurácii aplikácie (rozloženia sú súbory `*.layout.view.php` v
   adresári `App/Views/`) a takto sformovaná odpoveď sa pošle používateľovi ako odpoveď na jeho žiadosť.

