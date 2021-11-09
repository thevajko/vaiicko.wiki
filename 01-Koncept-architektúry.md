## Koncept fungovania

Celý koncept fungovania frameworku _Vaiičko_ je postavený na architektonickom vzore __MVCv2__ - __Model- View-Controller__. Úlohou frameworku je odľahčiť programátora od nutných a generických častí programovania a sústrediť jeho pozornosť na časti špecifické pre danú webovú aplikáciu.

Programátor, programuje výlučne:
* __Model__ - Sú triedy, ktoré reprezentujú čisto dátový stav aplikácie. Tie je možné ukladať cez napr. dátovú službu do ľubovolného perzistentného úložiska
* __View__ - Je časť logiky, ktorá čisto vykresľuje UI pre používateľa. V našom prípade je výstup tvorený `HTML` kódom.
* __Controller__ - Je medzivrstva v ktorej sa vykonáva samotná logika aplikácie a reakcia na používateľské vstupy. V našom prípade webových aplikácií sa jedná o reakciu na `HTTP` dopyt.

## Konvencia rozdelenia logiky a služby

Ak stále neviete, ako správne zaradiť jednotlivé časti aplikácie, možno Vám pomôže nasledovný text.

### Model

_Model_ predstavuje jeden _dátový celok_. Pokiaľ máme v aplikácií používateľov, vytvoríme triedu, ktorá bude predstavovať jednotlivého používateľa. 
Vytvoríme napr. triedu `User`, ktorej pridáme minimálne dva atribúty, a to __použivateľské meno__ a __hash hesla pre prihlásenie__.

Dôležité je aby táto trieda obsahovala logiku výlučne týkajúcu sa __dát__ používateľa a ničoho iného. To znamená vytvorenie `get` a `set` _metód_ pre prístup k _privátnym atribútom_ a _pridanie metód výlučne pre získanie dodatočných relačných dát_.

__Napríklad:__ ak používateľ môže pridávať príspevky, tak ich chceme vedieť všetky získať. Pridáme teda na úrovni modelu (pridáme ju do našej triedy `User`) metódu `getAllUserComments()`, ktorej návratová hodnota bude tvorená kolekciou komentárov vytvorených daným používateľom.

### View

`View` má obdržať výlučné dáta, ktoré v nejakej forme zobrazí. V našom frameworku mu dáta predprípravý `controller (o tom podrobnejšie neskôr). View by sa preto nemal nijko referenciami odkazovať na ďalšie časti aplikácie. Akceptovateľnú výnimku tvorí spoločná logika pre formátovanie výstupu.

### Controller

Pokial je zadaná nejaká `URL`, framework ju interpretuje a zavola jej zodpovedajúcu metódu zodpovedajúceho `controllera`. To znamená, že za zobrazenie danej stránky je zodpovedná __metoda_ kontrolera.

Tento spôsob umožňuje zhlukovať riadenie jednotlivých stránkok webovej aplikácie. Preto môžeme vytvoriť samostatný kontorler pre samostatné logické celkz ako napr.: prihlasovanie a odhlasovanie používateľa, administačné rozhranie správy použivateľov a stránky pristupné bez prihlásenia.

### Služby
Pre zlepšenie prehľadu výrazne doporučujeme sa držať konvencií frameworku. Ako prvé je potrebné si ujasniť akú logiku idem implementovať a následne ju rozdelím na jednotlivé časti, ktoré zaradím podla ich použitia.

Existuje tu však ešte jedna kategória logiky, ktorá sa nedá vždy dobre zaradiť do časti MVC. Jedná sa o __služby__. Čo tie služby sú?

Služba je logika, ktorá sa využíva na viacerých častiach aplikácie. Preto je dobre túto logiku zaobaliť do vlastnej triedy.

Príkladom služby je trieda, ktorá komunikuje z databázov a vracia nám dáta vo forme modelov. Takáto služba nie je ani _model_ a ani _controller_ (aj ked ju podvedome budeme zaradovať k modelovej vrstve). Ďaľším príkladom može byť trieda, ktora odosiela e-maily, generuje PDF, získava dáta z Google maps alebo nejakeho WEB API počasia, overuje používateľa či nie je robot (Captcha), vytvára logy, ...

Základom je teda správne oddelenie jednotlivých logických častí a nasledne "zaparkovanie" do správneho "tímu".