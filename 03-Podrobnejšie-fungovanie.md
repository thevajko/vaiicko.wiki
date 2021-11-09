## Vstupný bod

Framework má jeden vstupný bod a to súbor `index.php` (všetky HTTP dopyty na aplikáciu idú cez neho) . Vo vnútry tohto sriptu sa nachádza:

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