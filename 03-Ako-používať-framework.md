# Ako používať framework

Predpokladajme, že framework máte nainštalovaný a spustený. Overíte to tak, že po zadaní URL adresy [http://localhost/](http://localhost/) sa v prehliadači
zobrazí úvodná stránka frameworku:

![Úvodná stránka frameworku](images/uvodna_strana_fw_vaiicko.png "Úvodná stránka frameworku")

## Ako framework pracuje?

Napriek tomu, že v URL adrese, ktorú ste zadali, nie je špecifikovaná žiadna adresa, framework zobrazil nejakú stránku. Pokiaľ nezadáte žiadne parametre použije
sa nasledovná URL adresa:  `http://localhost/?c=Home&a=index`. Môžete to vyskúšať jej zadaním do prehliadača.

Proces spracovania požiadavky až po vrátenie odpovede je nasledovný:

1. Keď framework dostane žiadosť od používateľa, najskôr na základe žiadosti odvodí názov triedy controllera na základe parametra `c` (c ako
   _controller_) a to tak, že za názov špecifikovaný v parametri `c` pridá `Controller` (prvé písmeno názvu zmení na veľké). V našom prípade získame triedu
   `HomeController`. Plne kvalifikovaný názov triedy je na základe konvencií použitých v frameworku `App\Controllers\HomeController`, tým pádom táto trieda musí byť 
   umiestnená v súbore `App/Controllers/HomeController.php`.
2. V tejto triede hľadá metódu podľa obsahu parametra `a` (a ako _action_), našom prípade `index`. Metóda danej triedy kontroléra zodpovedá akcii. Pred
   spustením akcie framework zavolá metódu kontroléra `authorize()`, ktorá rozhodne, či je možné akciu vykonať (viac v článku [Autentifikácia](19-Autentifikácia)).
3. Metóda akcie dostane ako parameter inštanciu triedy `Request` s údajmi o žiadosti, vo svojom tele vykoná definovanú aplikačnú logiku a vyberie pohľad,
   ktorý sa má poslať ako odpoveď na žiadosť používateľa. Ak neuvediete, aký pohľad sa má použiť, štandardne sa použije pohľad, ktorý sa nachádza v adresári
   `App/Views/` v podadresári, ktorý sa volá rovnako ako názov kontroléra. Súbor sa volá rovnako ako názov akcie, ku ktorému sa pridá prípona `.view.php`.
   V našom prípade teda sa použije pohľad `App/Views/Home/index.view.php`.
4. Daný pohľad sa zakomponuje do vybraného rozloženia webovej stránky podľa nastavenia v konfigurácii aplikácie (rozloženia sú súbory `*.layout.view.php` v
   adresári `App/Views/Layouts/`) a takto sformovaná odpoveď sa pošle používateľovi ako odpoveď na jeho žiadosť.
