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

## ClassLoader
Ako prvé sa načíta súbor `ClassLoader.php`, ktorý obsahuje triedu `ClassLoader`. Tá ma jedínu jednu úlohu a to registrovať logiku, pomocou ktorej sa budú  automaticky načítavať súbory s triedami na základne namespace a názvu triedy.

Z tohto je potrebné dodržak konvecniu frameworku a používať namespace, v inakšom prípade nebude automatické načítavanie tried fungovať. Táto konvencia spočíva v tom, že __namespace__ sa priamo tranformuje na adresárovú sťruktúru a názov triedy musí zodpovedať názov súboru.

Majme triedu `HomeController`, ktorý sa ma zadefinovanú hodnotu pre namespace ako `App\Controllers`. Trieda `ClassLoader` transformuje tieto udaje na relativnu cestu k súboru `<root>/App/HomeController.php` a pokúsi sa ho načítať ak to bude potrebné.

## Router

Jedná sa o veľmi jednoduchú triedu, ktorej úlohou je získať informácie z `URL` o tom, ktorá __metóda__ daného __controllera__ sa má vykonať. Router sa nachádza v súbore `<root>/App/Core/Router.php`.

 Dáta ktoré získava:
1. __Meno kontrolera__ - túto informáciu získa s HTTP GET parameta `c`. Pokiaľ nie je v URL prítomná je nastavená hodnota `Home`. Tento parameter tvorí __prefix__ mena reálneho kontrolera. Router vyskladá plný názov triedy (aj s namespaece) nasledovne: 
```php
class Router
{
    // ...
    /**
     * Returns a full controller name (with their namespace path) from an URL (Home controller as default)
     * @return string
     */
    public function getFullControllerName(): string
    {
        return 'App\Controllers\\' . $this->getControllerName() . "Controller";
    }

    /**
     * Returns a controller name from an URL (Home controller action by default)
     * @return string
     */
    public function getControllerName() : string
    {
            return empty(trim(@$_GET['c'])) ? "Home" : trim(ucfirst(strtolower($_GET['c'])));
    }
    // ...
}
```
2. __Meno akcie__ - túto informáciu získa s HTTP GET parameta `a`. Akcia je názov metódy daného kontrolera. Pokiaľ nie je v URL prítomná jej predvolená hodnota je `index`. Z tohto dôvodu je potrebné implementovať logiku triedy pri dedení z triedy `AControllerBase`. Túto hodnotu Router získava nasledovne:
```php
class Router
{
    // ...
    /**
    * Returns an action name from an URL (index action by default)
    * @return string
    */
    public function getAction(): string
    {
        return (empty(trim(@$_GET['a'])) ? "index" : $_GET['a']);
    }
}
```
## Request

## Response