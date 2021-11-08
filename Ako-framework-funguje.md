## Koncept fungovania

Celý koncept fungovania frameworku Vaiičko je postavený na architektonickom vyzore MVC - Model - View - Controller. Úlohou frameworku je odlahčíť programátora od nutných a generických častí programovania a sústrediť jeho pozornosť na časti špecifické pre danú webovú aplikáciu.

Programátor, teda programuje výlučne:
* __Model__ - Sú triedy, ktoré reprezedntujú čisto dátový stav aplikácie. Tie je možné ukladať cez napr. dátovú službu do ľubovolného perzistentného úložiska
* __View__ - Je časť logiky, ktorá čisto vykresluje UI pre používateľa. V našom prídpade je výstup tvorený `HTML` kódom.  
* __Controller__ - Je medzi-vrstva v ktorej sa vykonáva samotná logika aplikácie a reakcia na použivateľské vstupy. V našom prípda webových aplikácií sa jedná o reakciu na `HTTP` dopyt.

## Konvencia rozdelenia logiky a služby

Ak stale neviete ako správne zaradiť jednotlivé časti aplikácie, možno Vám pomôže nasledovný text.

### Model

Model predstavuje jeden dátový celok. Pokiaľ máme aplikáciu v ktorej máme používateľov, ktorý sa môžu prihlásiť, logicky, vytvoríme trieru refelktujúcu potreby dát. V prom okamžiku vytvoríme napr. triedu `User`, ktorej pridáme minimálne dva atribúty a to __použivateľské meno a hash hesla pre prihlásenie__.

Dôležité je aby táto trieda obsahovala logiku výlučne týkajúcu sa __dát__ ničoho iného. To znamená vytvorenie get a set metód pre prístup k privatenym atribútom a pridanie metód výlučne pre získanie dodatočných relačných dát. Napríklad: ak používateľ môže pridávať príspevky tak ich chceme vedieť všetky získať. Pridáme teda na úrovni modelu (pridáme ju do našej triedy `User`) metódu `getAllUserComments()`, ktorej návratová hodnota bude tvorená kolekciou komentarov vytvorených daným používateľom.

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

## Vstupný bod

Framework má jeden vstupný bod a to súbor `index.php`. Vo vnútry tohto sriptu sa nachádza:

```php
<?php
require "ClassLoader.php";

use App\App;

$app = new App();
$app->run();
```

Beh skriptu načíta logiku potrebnú pre automatické načítavanie súborov tried, vytvorí novú inštanciu aplikácie a spustí ju.

## Automatické načítavanie súbrov tried
Ako prvé sa načíta súbor `ClassLoader.php`, ktorý obsahuje triedu `ClassLoader`. Tá ma jedínu jednu úlohu a to registrovať logiku, pomocou ktorej sa budú  automaticky načítavať súbory s triedami na základne namespace a názvu triedy.

Z tohto je potrebné dodržak konvecniu frameworku a používať namespace, v inakšom prípade nebude automatické načítavanie tried fungovať. Táto konvencia spočíva v tom, že __namespace__ sa priamo tranformuje na adresárovú sťruktúru a názov triedy musí zodpovedať názov súboru.

Majme triedu `HomeController`, ktorý sa ma zadefinovanú hodnotu pre namespace ako `App\Controllers`. Trieda `ClassLoader` transformuje tieto udaje na relativnu cestu k súboru `<root>/App/HomeController.php` a pokúsi sa ho načítať ak to bude potrebné.

## Router

Jedná sa o veľmi jednoduchú triedu, ktorej úlohou je získať informácie z `URL` o tom, ktorá __metóda__ daného __controllera__ sa má vykonať.

## Request

## Response