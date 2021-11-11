# Komponenty podrobnejšie

## ClassLoader
Pri spustenú frameworku sa ako prvé sa načíta súbor `ClassLoader.php`, ktorý obsahuje triedu `ClassLoader`. Tá ma jedinú jednu úlohu, a to registrovať logiku, pomocou ktorej sa budú automaticky načítavať súbory s triedami na základne _namespace_ a názvu triedy.

_Namespace_ predpisuje umiestnenie súboru s triedou z pohľadu súborového systému. Ak sa konvencia nedodrží, nebude automatické načítavanie tried fungovať.

Majme triedu `HomeController`, ktorý sa ma zadefinovanú hodnotu pre namespace ako `App\Controllers`. Trieda `ClassLoader` transformuje tieto údaje na relatívnu cestu k súboru `<root>/App/HomeController.php` a pokúsi sa ho načítať.

## Router

Jedná sa o veľmi jednoduchú triedu, ktorej úlohou je získať informácie z `URL` o tom, ktorá __metóda akcie__ daného __controllera__ sa má vykonať. Router sa nachádza v súbore `<root>/App/Core/Router.php`.

Dáta ktoré získava:
1. __Meno controlera__ - túto informáciu získa z `HTTP GET` parametra `c`. Pokiaľ nie je v `URL` prítomná nastaví sa hodnota `Home`. Hodnota tohto parametera je __prefix__ mena reálneho _controllera_. Router vykladá plný názov triedy (aj s namespace) nasledovne:
2.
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
2. __Meno akcie__ - túto informáciu získa s `HTTP GET` parameta `a`. _Akcia_ je názov metódy daného _controllera_. Pokiaľ nie je v `URL` prítomná jej predvolená hodnota je `index`. Z tohto dôvodu definuje abstraktná trieda `AControllerBase` metódu akcie `index()` ako abstraktnú a potomok ju musí implementovať. Túto hodnotu `Router` získava nasledovne:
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

Jedná sa opäť o jednoduchú triedu, ktorej úlohou je uľahčiť programátorovi prácu zo získavaním parametrov z pola `$_GET` a `$_POST`. Samozrejme, nie je nutné túto triedu používať. Trieda sa nachádza v súbore `<root>/App/Core/Request.php`.

Táto trieda kontroluje hlavičku `HTTP` dopytu a v prípade, že obsahuje `HTTP_X_REQUESTED_WITH: xmlhttprequest` trieda označí dopyt za _AJAXoví_ a nastaví hodnotu privátneho atribútu `Request->ajax ` na hodnotu `true`. Túto hodnotu následne vieme získať volaním metódy `isAjax()`.

Ďalšia užitočná metóda tento triedy je `getValue($key)`, ktorá daný kľúč hľadá ako index najprv v poli `$_POST` a následne v `$_GET`. Ak ho nenájde vráti hodnotu `null`.

## Response

V základe sa jedná o abstraktnú triedu, ktorej úlohou je zostaviť odpoveď, ktorá sa pošle klientovi. Nachádza sa v súbore `<root>/App/Core/Response.php`. Táto trieda neobsahuje žiadnu inú logiku a iba definuje abstraktnú metódu `generate()`. Framework totiž očakáva, že návratová hodnota _metódy akcie_ _controllera_ je inštancia potomka triedy `Response`, nakoľko po jej získaní zavolá práve metódu `generate()`.

Framework obsahuje dve implementácie odpovede: `ViewResponse` a `JSONResponse`.

### ViewResponse

Jedná sa o triedu, ktorej úloha je zostavenie _HTML odpovede_. Trieda sa nachádza v súbore  `<root>/App/Core/ViewResponse.php`. Táto trieda, pri zostavení odpovede používa dve šablóny:

1. __daný view__ - je `View`, ktorý zodpovedá vykresleniu danej stránky. 
2. __layout__ - Jedná sa o základne naformátovanie stránky. Obsahuje opakujúci sa `HTML` kód, spoločný pre všetky stránky. Tento súbor sa nachádza v `<root>/App/Views/root.layout.view.php` . Do tohto súbora vchádza `HTML` kód vybranej stránky v pre mennej `$contentHTML`.


`ViewResponse` obsahuje parametrický konštruktor, kde prvý paramater `$viewName` obsahuje cestu k súboru _view_ a druhý parameter `$data` obsahuje dáta pre tento súbor. 

```php
class ViewResponse extends Response
{
    // ...
        /**
     * ViewResponse constructor
     * @param $viewName
     * @param $data
     */
    public function __construct($viewName, $data)
    {
        $this->viewName = $viewName;
        $this->data = $data;
    }

    /**
     * Generates view with data
     */
    public function generate() {
        $data = $this->data;

        // render view
        require "App" . DIRECTORY_SEPARATOR . "Views" . DIRECTORY_SEPARATOR . $this->viewName . ".view.php";

        // gets current buffer content (a rendered view) and stores it into $contentHTML
        $contentHTML = ob_get_clean();

        require "App" . DIRECTORY_SEPARATOR . "Views" . DIRECTORY_SEPARATOR . $this->layoutName;
    }
    // ...
}
```
Zostavenie najskôr vygeneruje obsah akcie a následne ho vloží do hlavného _view_. Výsledok sa odošle klientovi v HTTP odpovedi.

### JSON Response

Jedná sa triedu, ktorá na základe dát zostaví JSON odpoveď. Trieda sa nachádza v súbore  `<root>/App/Core/JsonResponse.php`. Trieda nastavuje hlavičku odpovede na `Content-Type: application/json'` a následne iba vypíše dodané dáta v JSON formáte:


```php
class JsonResponseextends Response
{
    // ...
    /**
    * Generates view with data
    */
    public function generate() {
        header('Content-Type: application/json');
        echo json_encode($this->data);
    }
    // ...
}
```

## Controller

_Controller_ je trieda, ktorá obsahuje metódy dostavujúce dáta pre jednotlivé stránky. Tieto metódy môžeme nazvať aj _akcie_. _Controller_ by mal obsahovať iba metódy, ktoré zostavujú vykreslenie pre podobné stránky. Ak máme administračnú časť, tak každý _model_ má mať svoj _controller_, kde budú akcie pre: zobrazenie všetkých záznamov, editácia a vytvorenie nového a zmazanie, ...

Na to aby framework zostavil odpoveď je potrebné aby návratová hodnota každej metódy akcie bola inštancia potomka triedy `Response`. Z tohto dôvodu obsahuje trieda `AControllerBase` dve pomocné metódy pre vygenerovanie správne zostavenej návratovej hodnoty a to:

* `html()` - Táto metóda zostaví parametre, ktoré vyžaduje konštruktor triedy `ViewResponse` a vráti jeho novú inštanciu. Metóda má dva nepovinné parametre. Prvým sú dáta a druhým parametrom je definícia _view_. Výber _view_ vieme ovplyvniť nasledovne:
    1. V prípade ak neurčíme, ktorý _view_ sa má použiť (parameter nedoplníme), použije sa predvolené vygenerovanie cesty k _view_ súboru, ktorého prepis je: `App/Views/<prefix contorllera>/<akcia>.view.php`.
    2. Ak ho vložíme ako string, potom bude zostavenie cesty pre _view_ `App/Views/<prefix kontorlera>/<parameter>.view.php`.
    3. Ak vložíme ako pole stringov, tak potom bude zostavenie cesty pre _view_ `App/Views/<parameter[0]>/<parameter[1]>.view.php`.
* `json()` - táto metóda predá parametre, ktoré vyžaduje konštruktor triedy `JsonResponse` a vráti jeho novú inštanciu.

Každý _controller_ musí byť potomkom triedy `AControllerBase` a je nútený implementovať logiku pre vykreslenie predvolenej stránky akcie `index`. `AControllerBase` obsahuje referenciu na inštanciu aplikácie v atribúte `protected App $app;` reps. `AControllerBase->app`.

Získanie inštancie triedy `Request` vieme dosiahnut zavolaním metódy `AControllerBase->request()`;

## Configuration

Je jednoduché trieda obsahujúca čisto verejne konštanty. Jej cieľom je oddeliť a zjednotiť konfiguračné dáta aplikácie. Nachádza sa v súbore `<root>/App/Config/Configuration.php`.

# Doručenie dopytu do metódy controllera

## Vstupný bod

Framework má jeden vstupný bod - súbor `index.php` (všetky `HTTP` dopyty na aplikáciu idú cez neho). Vo vnútri tohto skriptu sa nachádza:

```php
<?php
require "ClassLoader.php";

use App\App;

$app = new App();
$app->run();
```

Beh skriptu načíta logiku potrebnú pre automatické načítavanie súborov tried, vytvorí novú inštanciu aplikácie a spustí ju.

## Inicializácia aplikácie

Jadrom celého frameworku je trieda `App` nachádzajúca sa v súbore `<root>/App/App.php`. Konštruktor tejto triedy vytvorí inštancie tried `Router` a `Request`.

Následne sa v súbore `index.php` zavolá metóda `App->run()`. Ta v provom rade začne zachytávať `PHP` výstup do _buffera_, na klienta tým pádom nejde nič. Je teda možné odoslať ľubovoľne `HTTP` hlavičku z úrovne _controllera_. 

Trieda `App` počas behu zavolá metódu triedy `Router` `processURL()`, ktorá spracuje dáta z `URL`. Získajú sa tak potrebné informácie: názov _controller_ a _akcia_. Vytvorí sa inštancia _controllera_ a nastaví sa do neho referencia na inštanciu triedy `App` cez metódu `setApp()`. Po tomto kroku sa zavolá príslušná metóda _akcie_ _controllera_ a očakáva sa návratov hodnota, ktorá ma predka triedu `Response`. Tá nasledne vygeneruje odpoveď.

Pokiaľ nie je buffer vypísaný cez `$response->generate();` tak ho `PHP` po dobehnutí skriptov vypíše na výstup automaticky.