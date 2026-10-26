# Prehľad tried Request a Response

Táto kapitola slúži ako prehľad metód, ktoré budete pri práci s frameworkom používať najčastejšie. Podrobný popis nájdete v PHPDoc komentároch
zdrojových kódov frameworku.

## Request

Inštanciu triedy `Framework\Http\Request` dostane každá akcia kontroléra ako parameter `$request`. Obsahuje všetky údaje o žiadosti.

### Údaje zo žiadosti

| Metóda | Návratová hodnota |
|---|---|
| `value($kľúč)` | Hodnota parametra z POST, ak neexistuje, tak z GET. `null`, ak parameter neexistuje. |
| `hasValue($kľúč)` | `true`, ak parameter existuje v POST alebo GET. |
| `get($kľúč)` | Hodnota GET parametra (z URL adresy). Bez parametra vráti pole všetkých GET parametrov. |
| `post($kľúč)` | Hodnota POST parametra (z formulára). Bez parametra vráti pole všetkých POST parametrov. |
| `file($kľúč)` | Nahraný súbor ako `UploadedFile`, alebo `null`. Pozri [Nahrávanie súborov](21-Nahrávanie-súborov). |
| `cookie($kľúč)` | Hodnota cookie, alebo `null`. Pozri [Session a cookies](22-Session-a-cookies). |
| `json()` | Telo žiadosti dekódované z JSON (objekty ako `stdClass`). Pri neplatnom JSON vyhodí `JsonException`. |
| `server($kľúč)` | Hodnota z poľa `$_SERVER`, napr. `server('REQUEST_METHOD')`, `server('REQUEST_URI')`, `server('HTTP_USER_AGENT')`. |
| `getBaseUrl()` | Absolútna URL adresa vstupného skriptu, napr. `http://localhost/index.php`. |

### Informácie o žiadosti

| Metóda | Vráti `true`, ak |
|---|---|
| `isGet()` | žiadosť bola odoslaná metódou GET. |
| `isPost()` | žiadosť bola odoslaná metódou POST. |
| `isJson()` | telo žiadosti je vo formáte JSON (hlavička `Content-Type: application/json`). |
| `wantsJson()` | klient chce odpoveď vo formáte JSON (hlavička `Accept: application/json`). |
| `isAjax()` | žiadosť obsahuje hlavičku `X-Requested-With: XMLHttpRequest` (posiela ju napr. knižnica jQuery, funkcia `fetch()` nie). |

Zistenie inej HTTP metódy (PUT, DELETE, ...): `$request->server('REQUEST_METHOD') === 'DELETE'`.

## Response

Každá akcia musí vrátiť inštanciu niektorého potomka triedy `Framework\Http\Responses\Response`:

| Trieda | Vytvorenie v kontroléri | Použitie |
|---|---|---|
| `ViewResponse` | `$this->html($dáta, $pohľad)` | HTML stránka vytvorená z pohľadu a rozloženia. |
| `JsonResponse` | `$this->json($dáta)` | Dáta vo formáte JSON. |
| `RedirectResponse` | `$this->redirect($url)` | Presmerovanie na inú URL adresu. |
| `EmptyResponse` | `new EmptyResponse()` | Prázdna odpoveď so stavovým kódom _204 No Content_. |

Metódy spoločné pre všetky odpovede:

| Metóda | Význam |
|---|---|
| `setStatusCode($kód)` | Nastaví HTTP stavový kód odpovede a vráti odpoveď, takže volania je možné reťaziť: `return $this->json($post)->setStatusCode(201);` |
| `setCookie($názov, $hodnota, $platnosť, $cesta, ...)` | Nastaví cookie (parametre ako PHP funkcia `setcookie()`). Vráti `bool`, nie odpoveď. |

> __Poznámka:__ `RedirectResponse` štandardne používa stavový kód _301 Moved Permanently_. Pri presmerovaní po spracovaní formulára je významovo
> správnejší kód _303 See Other_, ktorý môžete nastaviť: `return $this->redirect($this->url('post.index'))->setStatusCode(303);`

> __Poznámka:__ Chyby nevracajte ako odpoveď, ale vyhoďte výnimku `Framework\Http\HttpException` s HTTP stavovým kódom, napr.
> `throw new HttpException(404);`. Framework z nej vytvorí chybovú stránku alebo JSON (pozri [Ošetrovanie chýb](23-Ošetrovanie-chýb)).

## Pomocné metódy kontroléra

Trieda `Framework\Core\BaseController`, z ktorej dedia všetky kontroléry, poskytuje tieto metódy a atribúty:

| Metóda / atribút | Význam |
|---|---|
| `html($dáta = [], $pohľad = null)` | Vytvorí `ViewResponse`. Bez názvu pohľadu sa použije pohľad s názvom akcie. |
| `json($dáta)` | Vytvorí `JsonResponse`. |
| `redirect($url)` | Vytvorí `RedirectResponse`. |
| `url($cieľ, $parametre = [], $absolútna = false, $pripojiťParametre = false)` | Vytvorí URL adresu akcie (pozri [Vytváranie URL adries](09-Vytváranie-URL-adries)). |
| `authorize($request, $akcia)` | Rozhoduje, či sa akcia môže vykonať (pozri [Autorizácia](26-Autorizácia)). Štandardne vráti `true`. |
| `$this->user` | Aktuálny používateľ (`AppUser`): `isLoggedIn()`, `getName()`, `getIdentity()` a metódy identity. |
| `$this->app` | Inštancia aplikácie: `getSession()`, `getAuthenticator()`, `getRequest()`, `getLinkGenerator()`. |

## Premenné dostupné v pohľadoch

| Premenná | Typ | Význam |
|---|---|---|
| `$user` | `Framework\Auth\AppUser` | Aktuálny používateľ. |
| `$link` | `Framework\Support\LinkGenerator` | Vytváranie URL adries: `url()`, `asset()`. |
| `$view` | `Framework\Support\View` | Nastavenie rozloženia: `setLayout()`. |
| ďalšie | podľa dát | Prvky poľa, ktoré kontrolér poslal metóde `html()`. |

V pohľadoch (aj v celej aplikácii) je dostupná funkcia `e($hodnota)`, ktorá ošetrí hodnotu na bezpečný výpis do HTML (pozri [Bezpečnosť](27-Bezpečnosť)).
