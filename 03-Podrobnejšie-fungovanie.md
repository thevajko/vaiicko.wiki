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
Jedná sa opäť o jednoduchú triedu, ktorej úlohou je ulahčiť programátorovi prácu zo získavaním parametrov z pola `$_GET` a `$_POST`. Samozrejme, nie je nutné túto triedu používať. Trieda sa nachádza v súbore  `<root>/App/Core/Request.php`.

Táto trieda kontroluje hlaviču HTTP dopytu a v prípade, že obsahuje `HTTP_X_REQUESTED_WITH: xmlhttprequest` trieda označi dopyt za AJAXoví a nastaví hodnotu privátneho atribútu `$this->ajax ` na hodnotu `true`. Túto hodnotu následne volaním metódy `isAjax()`.

Ďalšia užitočná metóda tento triedy je `getValue($key)`, ktorá na daný kľúč hľadá ako index najprv v poli `$_POST` a následne v `$_GET`. Ak ho nenájde vráti hodnotu `null`.

## Response
V základe sa jedná o abstraktnú triedu, ktorej úlohou je na základe dát zostaviť odpoved, ktorá sa pošle klientovi. Nachádza sa v súbore `<root>/App/Core/Response.php`. Preto táto trieda neobsahuje žiadnu inú logiku oba abstraktnú metódu `generate()`. Framework obsahuje dve implementácie odpovede: HTMLResnponse a JSONResponse:

### View Resposne

Jedná sa triedu, ktorá na základe názvu `view` súboru a dát zostaví HTML odpoveď, ktorá je zaslaná klientovi. Výber, ktorý súbor s definiciou `View` sa použije, závisí práve od hodntyy rduhého parametru `$viewName`. Ten može byť:

1. V prípade ak neurčíme ktorý `View` sa má použiť, použije sa predvolené vygenerovanie cestky k `View` suboru, ktoreho prepis by sa dal zapísať nasledovne: `App/Views/<prefix kontorlera>/<akcia>.view.php`.
2. Ak zadefunujeme druhý parameter ako string, potom bude zostavenie cesty pre `View` `App/Views/<prefix kontorlera>/<parameter>.view.php`.
3. Ak ho zadefunujeme ako pole stringov, tak potom bude zostavenie cesty pre `View` `App/Views/<parameter[0]>/<parameter[1]>.view.php`.

### JSON Response


