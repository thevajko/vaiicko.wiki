Predpokladáme, že framework je nainštalovaný a spustelný. To znamená, že sa po zadaní `URL` zobrazuje zakladne zobrazenie frameworku.


## URL a jej preklad na kontroler
Ak máme Vaiijicko spustene cez Docker a zadáme `URL` napr. `http://localhost/?c=Home&a=contact`, vidíme v `URL` dva `GET` parametre:

1. Parameter __c__ - Obsahuje __prefix__ kontrolera, ktorý sa má použiť pre zavolanie nejakej akcie. Ak tento paramerer nie je prítomný jeho hodnota sa nastaví na hodnotu `Home`.
1. Parameter __a__ - Definuje, ktorá metóda z kontrolera sa vykona.  Ak tento paramerer nie je prítomný jeho hodnota sa nastaví na hodnotu `index`.

Framework vyberie triedu kontrolera tak, že k hodnotu `GET` parametra `c` doplni ako `'App\Controllers\\' . $_GET['c'] . "Controller";` a následne sa bude snažiť zavolať metódu podľa hodnoty v `GET` parametre `a`.

!!! POZOR !!!

Z toho vypliva, že musíte dodržať veľké a malé písmena v `URL` podľa názvu triedy kontorlera a jeho metód. Ináč framework nebude vedieť nájsť a spustiť logiku podľa parametrov. Dôvod pre takéto riešenie je vytvorenie veľmi jednoduchého a prehĺadného frameworku pre študentov.

Samozrejme, študentom nijako nebrávnime v upravení frameworku podľa vlastnej potreby.

## Pridanie vlastnej stranky

Ako prvé je potrebné vytvoriť nový kontroler. Ten vytvoríme v adresáry `<root>/App/Controllers` a nazveme ho `TestController`. Nesmieme zabudnuť zadefinovať ako predka triedu `AControllerBase`. Náš novo vytvorený kontroler bude vyzerať nasledovne:

```PHP
<?php

namespace App\Controllers;

use App\Core\AControllerBase;
use App\Core\Responses\Response;

class TestController  extends AControllerBase
{

    public function index()
    {
        // TODO: Implement index() method.
    }
}
```

Jediné, čo je potrebné implementovať je metóda `index`, ktorá sa vykoná pokiaľ nie je zadaný aj `GET` parameter `a`. V tomto pripade metódu spustíme zadaním `http://localhost/?c=Test`.

Samozrejme, pokiaľ túto adresu zadáme, skončí beh aplikácie chybou: `Fatal error: Uncaught Error: Call to a member function generate() on string in /var/www/html/App/App.php:53 Stack trace: #0 /var/www/html/index.php(7): App\App->run() #1 {main} thrown in /var/www/html/App/App.php on line 53`
a to z toho dôvodu, že nemáme určené aký `View` sa bude používať na vykreslenie odpovedi.

## Generovanie odpovede

Trieda predka `AControllerBase` nám pridáva pomocnú logiku. Z jednoduchého pohľadu máme dve možnosti ako formátovať odpoveď a to buď ako `HTML` alebo ako `JSON`. Podrobnejšie je generovanie odpovede rozobrane v ???.

### HTML odpoveď

Ak chceme vrátit klientovi `HTML` odpoveď, tak ako výsledok metódy akcie výsledok metódy ` $this->html()`. Tej môžeme vložiť ako nepovinné vstupné parametre až dve hodnoty:

1. prvy parameter tvoria dáta, ktoré budú predané `View`
2. druhý parameter je názov súboru s definíciou `View` súboru.

Výber ktorý súbor s definiciou `View` sa použije, závisí práve od hodnotz druhého parametru `$viewName`. Ten može byť:

1. V prípade ak neurčíme ktorý `View` sa má použiť, použije sa predvolené vygenerovanie cestky k `View` suboru, ktoreho prepis by sa dal zapísať nasledovne: `App/Views/<prefix kontorlera>/<akcia>.view.php`.
2. Ak zadefunujeme druhý parameter ako string, potom bude zostavenie cesty pre `View` `App/Views/<prefix kontorlera>/<parameter>.view.php`.
3. Ak ho zadefunujeme ako pole stringov, tak potom bude zostavenie cesty pre `View` `App/Views/<parameter[0]>/<parameter[1]>.view.php`.

### JSON odpoveď

Pokiaľ chceme vrátiť klientovi odpoveď v vraje `JSON` stačí zavolať v metóde akcie vrátit výsledok metódy `$this->json()`. Táto metóda potrebuje jeden vstupný parameter a to dáta, ktoré chceme serializovať do formátu `JSON` a vrátiť klientovy ako odpoveď.

## View 

`View` je obyčajný skript, ktorého cielom je zostaviť pre klienta textovú odpoveď v žiadanom tvare. Základný adresát pre `View` je v `<root>/App/Views/` Nasledovná štruktúra predovlene rozdelená podla prefixu použitých kontorlerov.

Základne formátovanie do `HTML` výstupu používa dve grafické šablóny a to:

1. __layout__  - Jedná sa o základne naformátovanie stránky. Obsahuje opakujúci sa `HTML` kód, spoločný pre všetky stránky. Tento súbor sa nachádza v `<root>/App/Views/root.layout.view.php` . Do tohto súbora vchádza `HTML` kód vybranej stránky v pre mennej `$contentHTML`.
2. __daný view__ -  je `View`, ktorý zodpovedá vykresleniu danej stránky. Podorobnejšie sme si to vysvetlitli v časti [HTML odpoveď](#HTML-odpoveď).

### View a predanané dáta

Kde sú ale dáta? V každom `View` pre danu akciu sú inicializované nasledovné premenne:

1. $this - odkazuje na referenciu triedy `ViewResponse`
2. $data - obsahuje rovnaké dáta ako premenná, ktorú sme umiestnili ako prvý parameter pri volani `$this->html()` na úrovni kontrollera.

## Priklad

Máme kontroler `HomeController`, ktorého obsah je:

```php
<?php

namespace App\Controllers;

use App\Core\AControllerBase;
use App\Core\Responses\Response;

class HomeController extends AControllerBase
{

    public function index()
    {
        return $this->html(
            [
                'meno' => 'študent'
            ]);
    }

}
```

Ako vstupný parameter vkladáme iba dáta vo forme pola. `View` sa teda použije `<root>/App/Views/Home/index.view.php`. Následne dáta vieme vo `View` vypísať:

```php
<?php /** @var Array $data */ ?>
<div class="container">
    <div class="row">
        <div class="col">
            Ahoj <?= $data['meno'] ?>!
        </div>
    </div>
</div>
```

# Získavanie dát z requestu

Ak potrebujeme získať dáta z requestu, tak môžeme použiť tiedu `Request`. Inštancia tejto triedy je doplnená na nasledovné miesto každého controllera: `$this->app->getRequest()`. Ak chceme teda získať parameter `id` môžeme to zapísať nasledovne:

```php
class HomeController extends AControllerBase
{

    public function index()
    {
        $id = $this->app->getRequest()->getValue("id");
        $student = DB::getStudent($id);
        return $this->html(
            [
                'meno' => $student->getName()
            ]);
    }

}
```

Pri volaní metódy `$this->app->getRequest()->getValue()`, trieda `Request` hľadá daný index najprv v poli `$_POST` a nasledne v `$_GET`.




