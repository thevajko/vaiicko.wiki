# Komponenty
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

Jedná sa triedu, ktorá na základe názvu `view` súboru a dát zostaví HTML odpoveď, ktorá je zaslaná klientovi. Trieda sa nachádza v súbore  `<root>/App/Core/ViewResponse.php`. Výsledné zostavenie výužíva dve šablony, ktoré sú:

1. __layout__  - Jedná sa o základne naformátovanie stránky. Obsahuje opakujúci sa `HTML` kód, spoločný pre všetky stránky. Tento súbor sa nachádza v `<root>/App/Views/root.layout.view.php` . Do tohto súbora vchádza `HTML` kód vybranej stránky v pre mennej `$contentHTML`.
2. __daný view__ -  je `View`, ktorý zodpovedá vykresleniu danej stránky. Podorobnejšie sme si to vysvetlitli v časti [HTML odpoveď](#HTML-odpoveď).

Generovanie HTML teda najprv vygenereju výstup daného view súbora, ktorý následne vloží do layoutu:

```php
class ViewResponse extends Response
{
    // ...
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


### JSON Response

Jedná sa triedu, ktorá na základe dát zostaví JSON odpoveď, ktorá je zaslaná klientovi. Trieda sa nachádza v súbore  `<root>/App/Core/JsonResponse.php`. Trieda nastavuje hlavičku odpovede na `Content-Type: application/json'` a následne iba vypíše dodané dáta v JSON formáte:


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

Controller je trieda, ktora obsahuje metody, ktoré vykreslujú jednotlivé stránky. Tieto metódy môžeme nazvať aj akcie. Controller by mal obsahovať metódy, ktoré zostavujú vykreslenie pre podobné stránky. Ak máme administračnú časť, tak každý model má mať svoj kontroler, kde budú akcie pre zobrazenie všerkých zázanomv, editacia a vytvorenie nového a zmazanie.

Na to aby framework zostavil odpoved je potrebné aby návratová hodnota každej metódy akcie bola inštancia potomka triedy `Response`. Z tohto dôvodu obsahuje trieda `AControllerBase` dve pomocné metódy pre vygenerovanie správne zostavenej návratovej hodnoty a to:

* `html()` - Táto metóda zostaví parametre, ktoré vyžaduje konštruktor triedy `ViewResponse` a vráti jeho novú inštanciu. Parametre sa zostavujú nasledovne:
Výber ktorý súbor s definiciou `View` sa použije, závisí práve od hodnotz druhého parametru `$viewName`. Ten može byť:
     1. V prípade ak neurčíme ktorý `View` sa má použiť, použije sa predvolené vygenerovanie cestky k `View` suboru, ktoreho prepis by sa dal zapísať nasledovne: `App/Views/<prefix kontorlera>/<akcia>.view.php`.
     2. Ak zadefunujeme druhý parameter ako string, potom bude zostavenie cesty pre `View` `App/Views/<prefix kontorlera>/<parameter>.view.php`.
     3. Ak ho zadefunujeme ako pole stringov, tak potom bude zostavenie cesty pre `View` `App/Views/<parameter[0]>/<parameter[1]>.view.php`.

* `json()` - - Táto metóda zostaví parametre, ktoré vyžaduje konštruktor triedy `JsonResponse` a vráti jeho novú inštanciu. 

Každý controller musí byť podomkom triedy `AControllerBase` a je nútený implementovať logiku pre vykreslenie predvolenej stránky akcie `index`. Čo je predvolená akcia.  `AControllerBase`  obsahuje referenciu na inštanciu aplikácie v atribúte `protected App $app;` reps. `$this->app`.

Nasledujú pomocné metódy:
* `request()` - obsahuje referenciu na inštanciu triedy `Router`

## Configuration

Je jednoducha trieda obsahujúca čisto verejne konštatny. Jej cieľom je oddeli a zjednodiť konfiguračné veci aplikácie. Nachádza sa  v súbore `<root>/App/Config/Configuration.php`.

# Doručenie dopytu do metódy kontrolera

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

## Inicializacia aplikácie

Jadrom celého framweoku je trieda `App` nachadzajúca sa v súbore `<root>/App/App.php`. Konštruktor tejnto triedy vytvorí inštanice tried `Router` a `Request`.

Následne sa v súbore index.php zavolá metóda `App->run()`. Ta v provom rade začne zachytávať PHP výstup do buffera, na klienta tým pádom nejde nič. Je teda možné nastaviť luboboľne HTTP hlavičku z konrollera. Zavolá sa metóda triedy Router `processURL()`, ktorá spracuje dáta z `URL` získajú sa tak potrebné informácie na spustenie danej akcie na danom kontrollery. Vytvorí sa jeho inštancia a nastaví sa do neho referencia na inštanciu triedy `App` cez metodu `setApp()`. Po tomto kroku sa zavolá príslušná metóda akcie kontrollera a očakáva sa návratova hodnota, ktorá ma predka triedu `Response`.

Pokiaľ nie je buffer vypísany cez `$response->generate();` tak ho PHP po dobehnuty skriptov vypísa na výstup automaticky.
