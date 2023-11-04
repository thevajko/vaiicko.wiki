
## Konvencia rozdelenia logiky a služby

>!!! Pre zjednodušenie vývoja doporučujeme sa držať konvencií frameworku. Ako prvé je potrebné si ujasniť, akú logiku ideme implementovať a následne ju rozdeliť na jednotlivé časti, ktoré zaradíme podla ich použitia.

Ak stále neviete, ako správne zaradiť jednotlivé časti aplikácie, možno Vám pomôže nasledovný text.

### Model

_Model_ predstavuje výlučne dátovú časť aplikácie t.j. jej aktuálny stav. Jedná sa teda výlučne o dáta a nesmie obsahovať žiadnu čast logiky aplikácie alebo zobrazenia.

Pokiaľ máme v aplikácií používateľov, vytvoríme triedu, ktorá bude predstavovať jednotlivého používateľa. Vytvoríme napr. triedu `User`, ktorej pridáme napr. dva atribúty, a to __používateľské meno__ a __hash hesla pre prihlásenie__.

Dôležité je, aby táto trieda obsahovala len logiku týkajúcu sa __dát__ používateľa a ničoho iného. To zahŕňa vytvorenie `get` a `set` _metód_ pre prístup k _privátnym atribútom_ a _pridanie metód pre prístup k privátnym atribútom a pridanie metód pre získanie dodatočných relačných dát.

__Napríklad:__ Ak používateľ môže pridávať príspevky, tak ich chceme vedieť všetky načítať. Pridáme teda na úrovni _modelu_ (do triedy `User`) metódu `getAllUserComments()`, ktorej návratová hodnota bude tvorená kolekciou komentárov vytvorených daným používateľom. __V žiadnom prípadne nemôže _model_ obsahovať logiku prihlásenia, odhlásenia alebo overenia hesla.__

### View

`View` dostane dáta, ktoré v nejakej forme zobrazí. V našom frameworku mu dáta predáva _controller_ (o tom podrobnejšie neskôr). _View_ by sa preto nemal nijako referenciami odkazovať na ďalšie časti aplikácie. Akceptovateľnú výnimku tvorí spoločná logika pre formátovanie výstupu, prípadne volanie služieb.

### Controller

Pokiaľ je zadaná nejaká `URL` adresa, framework ju interpretuje a zavolá jej zodpovedajúcu metódu zodpovedajúceho _controllera_. To znamená, že za voľbu zobrazenia danej stránky je zodpovedná __metóda__ _controllera_.

Tento spôsob umožňuje zhlukovať riadenie jednotlivých stránok webovej aplikácie. Preto môžeme vytvoriť samostatný _controller_ pre logické celky, ako napr.: prihlasovanie a odhlasovanie používateľa, administračné rozhranie správy používateľov a stránky prístupné bez prihlásenia.

Logika obsiahnutá v metódach _contorollera_ je miesto, kde sa logika skladá ako lego dohromady.

### Služby

Existuje jedna kategória logiky, ktorá sa nedá vždy dobre zaradiť do časti MVC. Jedná sa o časti samostatnej logiky, ktorá sa da použiť na viacerých miestach. Jedná sa o __služby__.

Príkladom _služby_ je trieda, ktorá komunikuje z databázou (upravuje, maže, vkladá alebo získava dáta). Tato služba nie je ani _model_, ale ani _controller_ (aj keď ju podvedome chceme zaradovať k modelovej vrstve). Ďalším príkladom môže byť trieda, ktorá odosiela e-maily, generuje PDF, získava dáta z Google maps alebo nejakého API rozhrania, overuje používateľa, či nie je robot (Captcha), vytvára logy, a pod.


# Pripojenie a konfigurácia

Ako prvé upravíme nastavenie na pripojenie k databáze v konfiguračnej triede `Configuration`, ktorá sa nachádza v `<root>/App/Config/Configuration.php`.

Naša implementácia využíva pre komunikáciu s databázou `PHP PDO`. Pre získanie referencie na _PDO_ stačí na ľubovolnom mieste v kóde zavolať `Connection::connect()`.

## Jednoduchý SQL dopyt s parametrami

Ak chceme odoslať dopyt na databázu, urobíme to nasledovne:

```php
$pr = Connection::connect()->prepare('SELECT * FROM cars WHERE year > ? AND name = ?');
$pr->execute([2000, "Lada"]);
$cars = $pr->fetchAll();
```
# Trieda Model

Pre uľahčenie programovania pri komunikácií s databázou sme pripravili podpornú anstraktnú triedu `Model` nachádzajúcu sa v `<root>/App/Code/Model.php`.

Táto trieda obsahuje generické algoritmy pre:
1. riešenie základných CRUD operácií
2. nájdenie záznamu podla ID
3. získanie zoznamu všetkých záznamov
4. konverziu do JSON

Aby ale logika fungovala, musí mať aktuálna trieda _modelu_ ako predka triedu `Model`. Tá je abstraktná a núti potomka implementovať dve metódy:

1. `setDbColumns()` - jej návratová hodnota je pole stringov obsahujúce názvy stĺpcov z DB. POZOR! Mapujú sa iba atribúty, ktoré sú tu zadané.
2. `setTableName()` - jej návratovou hodnotou je názov zodpovedajúcej tabuľky z DB

Pokiaľ máme v databáze tabuľku `Users`, ktorá má stĺpce `id`,`login` a `hash` vytvoríme model nasledovne:

```php
class User extends \App\Core\Model
{
    public $id;
    public $login;
    public $hash;

    static public function setDbColumns()
    {
        return [ 'id' ,'login', 'hash' ];
    }

    static public function setTableName()
    {
        return "users";
    }
}
```
> !!! POZOR !!! Názvy atribútov objektu musia byt verejne a mať rovnaký názov ako sú stĺpce v databáze.

Následne môžeme začať používať výber používateľov nasledovne:

```php
$allUsers = \User::getAll();
$filteredUsers = \User::getAll("id > ?", [ 10 ]);

// zmazanie
\User::getOne(4)->delete()

// zmena hesla
$u = \User::getOne(34);
$u->hash = Auth::generatePassHash("noveheslo");
$u->save();

// vytvorenie noveho pouzivatela
$u = new \User();
$u->login = "novy@user.sk";
$u->hash = Auth::generatePassHash("noveheslo");
$u->save();

```

Framework pokrýva iba tieto elementárne operácie. Pokročilejšie funkcie je potrebné implementovať samostatne.

# PDO Debug režim

V prípade ak potrebuje získať zoznam _SQL dopytov_, ktoré boli zaslané na DB a aplikácia používa výlučne triedu `Connection` a `Model` je možné ich zobraziť na konci stránky. Stačí ak hodnotu `Configuration::DEBUG_QUERY` nastavíme na hodnotu `true`.

Názov _controllera_ sa vo frameworku _Vaiičko_ rozdeľuje na dve časti. Ako príklad majme názov _controlelra_ `SuperTajnyController`.

1. _prefix_ alebo _hlavná časť_ - sú znaky pred výrazom `Controller`. V našom prípade sa jedná o reťazec `SuperTajny`
2. _postfix_ - je vždy rovnaký. Jedná sa o výraz `Controller`.

Pojom _akcia_ označujeme jednak metódu _controllera_, ktorá vytvorí dáta a určí _view_, ktorý generuje HTML a tak isto `HTTP` `GET` paramater, ktorý nesie
informáciu o názve metódy _controllera_ na vykonanie.

## URL a jej preklad na controller

Ak máme __Vaííčko__ spustené cez _Docker_ a zadáme `URL` napr. `http://localhost/?c=Home&a=contact`, vidíme v `URL` dva `GET` parametre:

1. Parameter __c__ - obsahuje __prefix__ _controllera_, ktorý sa má použiť pre zavolanie nejakej akcie. Ak tento parameter nie je prítomný jeho hodnota sa
   nastaví na hodnotu `Home`. Prefix sa môže v _URL_ začínať buď velikým alebo malým písmom. V prípade, že používate _cammel_ názvy, je následne dodržať veľké a
   malé písmena.
1. Parameter __a__ - definuje, ktorá metóda z _controllera_ sa výkona. Ak tento parameter nie je prítomný jeho hodnota sa nastaví na hodnotu `index`.

Framework vyberie triedu _controllera_ tak, že k hodnotu `GET` parametra `c` doplní ako `'App\Controllers\\' . $_GET['c'] . "Controller";` a následne sa bude
snažiť zavolať metódu podľa hodnoty v `GET` parametre `a`.

> !!! POZOR !!! Z toho vyplýva, že musíte dodržať veľké a malé písmena v `URL` podľa názvu triedy _controllera_ a jeho metód. Ináč framework nebude vedieť nájsť
> a spustiť logiku podľa parametrov. Dôvod pre takéto riešenie je vytvorenie veľmi jednoduchého a prehľadného frameworku pre študentov.

Samozrejme, študentom nijako nebránime v upravení frameworku podľa vlastnej potreby.

## Pridanie vlastnej stránky

Ako prvé je potrebné vytvoriť nový _controller_. Ten vytvoríme v adresári `<root>/App/Controllers` a nazveme ho `TestController`. Nesmieme zabudnúť zadefinovať
ako predka triedu `AControllerBase`. Náš novo vytvorený _controller_ bude vyzerať nasledovne:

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

Jediné, čo je potrebné implementovať je metóda `index`, ktorá sa vykoná pokiaľ nie je zadaný aj `GET` parameter `a`. V tomto prípade metódu spustíme
zadaním `http://localhost/?c=Test`.

Samozrejme, pokiaľ túto adresu zadáme, skončí beh aplikácie
chybou: `Fatal error: Uncaught Error: Call to a member function generate() on string in /var/www/html/App/App.php:53 Stack trace: #0 /var/www/html/index.php(7): App\App->run() #1 {main} thrown in /var/www/html/App/App.php on line 53`
a to z toho dôvodu, že nemáme určené aký _view_ sa bude používať na vykreslenie odpovedi.

## Generovanie odpovede

Framework očakáva, že každá _metóda akcie_ bude vracať ak výstupný parameter inštanciu triedy `Response`. Z tohto dôvodu obsahuje trieda `AControllerBase`
pomocnú logiku generovania odpovedí. Obsahuje tovarničkové metódy pre generovanie `HTML` alebo `JSON` odpovede.

### HTML odpoveď

Ak chceme vrátiť klientovi `HTML` odpoveď, tak použijeme pomocnú metódu `AControllerBase->html()`. Tej môžeme vložiť ako nepovinné vstupné parametre až dve
hodnoty. Momentálne nám bude stačiť vedieť, že __prvý parameter__ tvoria dáta, ktoré budú predané `View`.

Súbor definujúci `View` sa následne vyberie podla prepisu: `App/Views/<prefix controllera>/<akcia>.view.php`.

### JSON odpoveď

Pokiaľ chceme vrátiť klientovi odpoveď v tvare `JSON` stačí v _metóde akcie_ vrátiť výsledok metódy `AControllerBase->json()`. Táto metóda potrebuje jeden
vstupný parameter a to dáta, ktoré chceme serializovať do formátu `JSON`.

## View

`View` je obyčajný _PHP skript_, ktorého cieľom je zostaviť pre klienta textovú odpoveď v žiadanom tvare. Základný adresár pre `View` je v `<root>/App/Views/`.
Nasledovná štruktúra je predvolene rozdelená podla prefixu použitých _controllerov_.

Základne formátovanie do `HTML` výstupu používa dve grafické šablóny a to:

1. __layout__ - Jedná sa o základne naformátovanie stránky. Obsahuje opakujúci sa `HTML` kód, spoločný pre všetky stránky. Tento súbor sa nachádza
   v `<root>/App/Views/root.layout.view.php` . Do tohto súbora vchádza `HTML` kód vybranej stránky v premennej `$contentHTML`.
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

Ak potrebujeme získať dáta z _requestu_, tak môžeme použiť triedu `Request`. Inštancia tejto triedy je doplnená na nasledovné miesto každého
controllera: `$this->app->getRequest()`. Ak chceme teda získať parameter `id` môžeme to zapísať nasledovne:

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

