Predpokladáme, že framework je nainštalovaný a spustelný. To znamená, že sa po zadaní `URL` zobrazuje zakladne zobrazenie frameworku.

## Názov controllera a akcie

Názov _controllera_ sa vo frameworku _Vaiičko_ rozdeľuje na dve časti. Ako príklad majme názov _controlelra_ `SuperTajnyController`.

1. _prefix_ alebo _hlavná časť_ - sú znaky pred výrazom `Controller`. V našom prípade sa jedná o reťazec `SuperTajny`
2. _postfix_ - je vždy rovnaký. Jedná sa o výraz `Controller`.

Pojom _akcia_ označujeme jednak metódu _controllera_, ktorá vytvorí dáta a určí _view_, ktorý generuje HTML a tak isto `HTTP` `GET` paramater, ktorý nesie informáciu o názve metódy _controllera_ na vykonanie.

## URL a jej preklad na controller

Ak máme __Vaiijicko__ spustené cez _Docker_ a zadáme `URL` napr. `http://localhost/?c=Home&a=contact`, vidíme v `URL` dva `GET` parametre:

1. Parameter __c__ - obsahuje __prefix__ _controllera_, ktorý sa má použiť pre zavolanie nejakej akcie. Ak tento parameter nie je prítomný jeho hodnota sa nastaví na hodnotu `Home`. Prefix sa môže v _URL_ začínať buď velikým alebo malým písmom. V prípade, že používate _cammel_ názvy, je následne dodržať veľké a malé písmena.
1. Parameter __a__ - definuje, ktorá metóda z _controllera_ sa výkona.  Ak tento parameter nie je prítomný jeho hodnota sa nastaví na hodnotu `index`.

Framework vyberie triedu _controllera_ tak, že k hodnotu `GET` parametra `c` doplní ako `'App\Controllers\\' . $_GET['c'] . "Controller";` a následne sa bude snažiť zavolať metódu podľa hodnoty v `GET` parametre `a`.

> !!! POZOR !!! Z toho vyplýva, že musíte dodržať veľké a malé písmena v `URL` podľa názvu triedy _controllera_ a jeho metód. Ináč framework nebude vedieť nájsť a spustiť logiku podľa parametrov. Dôvod pre takéto riešenie je vytvorenie veľmi jednoduchého a prehľadného frameworku pre študentov.

Samozrejme, študentom nijako nebránime v upravení frameworku podľa vlastnej potreby.

## Pridanie vlastnej stránky

Ako prvé je potrebné vytvoriť nový _controller_. Ten vytvoríme v adresári `<root>/App/Controllers` a nazveme ho `TestController`. Nesmieme zabudnúť zadefinovať ako predka triedu `AControllerBase`. Náš novo vytvorený _controller_ bude vyzerať nasledovne:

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

Jediné, čo je potrebné implementovať je metóda `index`, ktorá sa vykoná pokiaľ nie je zadaný aj `GET` parameter `a`. V tomto prípade metódu spustíme zadaním `http://localhost/?c=Test`.

Samozrejme, pokiaľ túto adresu zadáme, skončí beh aplikácie chybou: `Fatal error: Uncaught Error: Call to a member function generate() on string in /var/www/html/App/App.php:53 Stack trace: #0 /var/www/html/index.php(7): App\App->run() #1 {main} thrown in /var/www/html/App/App.php on line 53`
a to z toho dôvodu, že nemáme určené aký _view_ sa bude používať na vykreslenie odpovedi.

## Generovanie odpovede

Framework očakáva, že každá _metóda akcie_ bude vracať ak výstupný parameter inštanciu triedy `Response`. Z tohto dôvodu obsahuje trieda `AControllerBase` pomocnú logiku generovania odpovedí. Obsahuje tovarničkové metódy pre generovanie `HTML` alebo `JSON` odpovede.

### HTML odpoveď

Ak chceme vrátiť klientovi `HTML` odpoveď, tak použijeme pomocnú metódu `AControllerBase->html()`. Tej môžeme vložiť ako nepovinné vstupné parametre až dve hodnoty. Momentálne nám bude stačiť vedieť, že __prvý parameter__ tvoria dáta, ktoré budú predané `View`.

Súbor definujúci `View` sa následne vyberie podla prepisu: `App/Views/<prefix controllera>/<akcia>.view.php`.

### JSON odpoveď

Pokiaľ chceme vrátiť klientovi odpoveď v tvare `JSON` stačí v _metóde akcie_ vrátiť výsledok metódy `AControllerBase->json()`. Táto metóda potrebuje jeden vstupný parameter a to dáta, ktoré chceme serializovať do formátu `JSON`.

## View

`View` je obyčajný _PHP skript_, ktorého cieľom je zostaviť pre klienta textovú odpoveď v žiadanom tvare. Základný adresár pre `View` je v `<root>/App/Views/`. Nasledovná štruktúra je predvolene rozdelená podla prefixu použitých _controllerov_.

Základne formátovanie do `HTML` výstupu používa dve grafické šablóny a to:

1. __layout__ - Jedná sa o základne naformátovanie stránky. Obsahuje opakujúci sa `HTML` kód, spoločný pre všetky stránky. Tento súbor sa nachádza v `<root>/App/Views/root.layout.view.php` . Do tohto súbora vchádza `HTML` kód vybranej stránky v premennej `$contentHTML`.
2. __daný view__ - je `View`, ktorý zodpovedá vykresleniu danej stránky.

### View a predávané dáta

Kde sú ale dáta? V každom `View` pre danu _akciu_ sú inicializované nasledovné premenné:

1. `$this` - odkazuje na referenciu triedy `ViewResponse`
2. `$data` - obsahuje rovnaké dáta ako premenná, ktorú sme umiestnili vstupný parameter pri volaní `AControllerBase->html()`.

## Priklad

Máme _controller_ `HomeController`, ktorého obsah je:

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

Ak potrebujeme získať dáta z _requestu_, tak môžeme použiť triedu `Request`. Inštancia tejto triedy je doplnená na nasledovné miesto každého controllera: `$this->app->getRequest()`. Ak chceme teda získať parameter `id` môžeme to zapísať nasledovne:

```php
class HomeController extends AControllerBase
{

    public function index()
    {
        $id = $this->request()->getValue("id");
        $student = DB::getStudent($id);
        return $this->html(
            [
                'meno' => $student->getName()
            ]);
    }

}
```

Pri volaní metódy `$this->app->getRequest()->getValue()`, trieda `Request` hľadá daný index najprv v poli `$_POST` a následne v `$_GET`.