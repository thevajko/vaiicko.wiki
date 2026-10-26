# Tvorba Web API

## Poslanie JSON dát na klienta

Ak má byť odpoveď z nejakej akcie kontroléra vo formáte __JSON__, môžete na jej vytvorenie použiť pripravenú triedu `JsonResponse`, prípadne _helper_
metódu `json()`, ktorá je implementovaná v triede `Framework\Core\BaseController`. Z dát, ktoré metóde pošlete formou parametra, framework s pomocou PHP
funkcie `json_encode()` vytvorí JSON reprezentáciu a túto potom odošle na klienta ako odpoveď. Ak napr. potrebujete vytvoriť objekt, ktorý chcete poslať ako
JSON reprezentáciu, môžete využiť PHP prázdnu generickú triedu `stdClass` a dynamicky definovať jej atribúty bez nutnosti deklarovania triedy.

```php
$object = new \stdClass();
$object->foo = 'bar';

return $this->json($object);
```

## Vytvorenie JSON reprezentácie modelu

Každá trieda modelu, ktorá dedí z framework triedy `Model`, implementuje rozhranie `JsonSerializable` (jeho jedinú metódu `jsonSerialize()`). Ak PHP
funkcii `json_encode()` pošlete ako parameter inštanciu modelu (alebo pole inštancií modelu), táto metóda sa zavolá. Metóda z modelu na základe jeho atribútov (
okrem interných atribútov frameworku `$_dbId` a `$_resultSet`) vytvorí JSON reprezentáciu. Do JSON sa dostanú len atribúty označené `protected`
alebo `public`.

```php
  $message = new Message();
  $message->setMessage('Ahoj');
  $message->setAuthor('Patrik');

  return $this->json($message);
```

> __Poznámka:__ Ak Vám tento spôsob vytvorenia JSON nevyhovuje (napr. niektoré atribúty chcete vynechať, alebo iné doplniť), môžete si vo svojom modeli
> implementovať vlastnú metódu `jsonSerialize()`.

## Prijatie JSON dát z klienta

Ak klient (napr. skript v jazyku JavaScript) pošle dáta vo formáte JSON, framework ich dokáže spracovať zavolaním metódy `json()` z triedy
`Request`. Metóda vytvorí z dát (pomocou funkcie `json_decode()`) príslušné dátové štruktúry v jazyku PHP, s ktorými môžete potom pracovať. JSON objekty
sa prevedú na objekty triedy `stdClass` (nie na asociatívne polia). Ak dáta nie sú platný JSON, metóda vyhodí výnimku `JsonException`.

```php
$data = $request->json();
$name = $data->name;
```

Či klient poslal dáta vo formáte JSON, zistíte metódou `$request->isJson()` (kontroluje hlavičku `Content-Type: application/json`).

> __Poznámka:__ JSON dáta musí klient poslať v tele žiadosti, napr. metódou `JSON.stringify(data)`.

## Chyby vo Web API

Ak klient v žiadosti uvedie hlavičku `Accept: application/json`, framework mu v prípade chyby (napr. `throw new HttpException(404)`) nevráti HTML stránku,
ale JSON objekt s atribútmi `code` a `status` (a pri povolenom zobrazovaní detailov aj `stack`). HTTP stavový kód odpovede zodpovedá kódu chyby.
Viac v článku [Ošetrovanie chýb](23-Ošetrovanie-chýb).

> __Poznámka:__ Ak akcia nemá vrátiť žiadne dáta (napr. po úspešnom zmazaní), môže vrátiť `new EmptyResponse()` (trieda
> `Framework\Http\Responses\EmptyResponse`), ktorá pošle prázdnu odpoveď so stavovým kódom _204 - No Content_. Stavový kód ľubovoľnej odpovede
> je možné zmeniť metódou `setStatusCode()`, napr. `return $this->json($post)->setStatusCode(201);`.

## Návrh API

Pri návrhu API je zvykom, že druh operácie určuje __HTTP metóda__ žiadosti a výsledok operácie __stavový kód__ odpovede:

| HTTP metóda | Operácia | Stavový kód pri úspechu |
|---|---|---|
| `GET` | načítanie dát | _200 OK_ |
| `POST` | vytvorenie nového záznamu | _201 Created_ |
| `PUT` | zmena existujúceho záznamu | _200 OK_ |
| `DELETE` | zmazanie záznamu | _204 No Content_ |

Pri chybe API vráti stavový kód 4xx: _400 Bad Request_ (neplatné dáta, napr. poškodený JSON), _401 Unauthorized_ (používateľ nie je prihlásený),
_403 Forbidden_ (nemá oprávnenie), _404 Not Found_ (záznam neexistuje), _405 Method Not Allowed_ (nesprávna HTTP metóda) alebo
_422 Unprocessable Entity_ (dáta nesplnili validáciu).

HTTP metódu žiadosti zistíte volaním `$request->server('REQUEST_METHOD')`. Údaje poslané metódami `PUT` a `DELETE` PHP nespracuje do metódy `post()`,
preto ich klient musí poslať ako JSON a vy ich prečítate metódou `$request->json()`. Parametre z URL adresy (napr. `id`) sú dostupné metódou
`$request->get()` pri všetkých HTTP metódach.

## Príklad API

Kontrolér `PostApiController` (URL adresy `?c=postApi&a=...`) poskytuje operácie s modelom `Post`:

```php
<?php

namespace App\Controllers;

use App\Models\Post;
use Framework\Core\BaseController;
use Framework\Http\HttpException;
use Framework\Http\Request;
use Framework\Http\Responses\EmptyResponse;
use Framework\Http\Responses\Response;

class PostApiController extends BaseController
{
    // GET ?c=postApi – zoznam príspevkov
    public function index(Request $request): Response
    {
        $this->requireMethod($request, 'GET');
        return $this->json(Post::getAll());
    }

    // GET ?c=postApi&a=detail&id=5 – jeden príspevok
    public function detail(Request $request): Response
    {
        $this->requireMethod($request, 'GET');
        return $this->json($this->getPostOr404($request));
    }

    // POST ?c=postApi&a=create, telo: {"text": "..."}
    public function create(Request $request): Response
    {
        $this->requireMethod($request, 'POST');
        $this->requireLogin();
        $post = new Post();
        $this->fillFromJson($post, $request);
        $post->save();
        return $this->json($post)->setStatusCode(201);
    }

    // PUT ?c=postApi&a=update&id=5, telo: {"text": "..."}
    public function update(Request $request): Response
    {
        $this->requireMethod($request, 'PUT');
        $this->requireLogin();
        $post = $this->getPostOr404($request);
        $this->fillFromJson($post, $request);
        $post->save();
        return $this->json($post);
    }

    // DELETE ?c=postApi&a=delete&id=5
    public function delete(Request $request): Response
    {
        $this->requireMethod($request, 'DELETE');
        $this->requireLogin();
        $this->getPostOr404($request)->delete();
        return new EmptyResponse();
    }

    private function requireMethod(Request $request, string $method): void
    {
        if ($request->server('REQUEST_METHOD') !== $method) {
            throw new HttpException(405);
        }
    }

    private function requireLogin(): void
    {
        if (!$this->user->isLoggedIn()) {
            throw new HttpException(401);
        }
    }

    private function getPostOr404(Request $request): Post
    {
        $post = Post::getOne((int)$request->get('id'));
        if ($post === null) {
            throw new HttpException(404);
        }
        return $post;
    }

    private function fillFromJson(Post $post, Request $request): void
    {
        try {
            $data = $request->json();
        } catch (\JsonException $e) {
            throw new HttpException(400, 'Invalid JSON');
        }
        $text = trim((string)($data->text ?? ''));
        if ($text === '' || mb_strlen($text) > 1000) {
            throw new HttpException(422, 'Text must have 1 to 1000 characters');
        }
        $post->setText($text);
    }
}
```

> __Pozor!__ Ak v API kontroléri v metóde `authorize()` vrátite `false`, framework neprihláseného používateľa presmeruje na prihlasovaciu stránku
> a klient (JavaScript) dostane namiesto JSON odpovede HTML stránku. Preto je v príklade metóda `authorize()` ponechaná predvolená (povolí všetko)
> a prihlásenie sa kontroluje priamo v akciách, ktoré pri neprihlásenom používateľovi vrátia chybu _401_.

Ako takéto API volať z JavaScriptu, je popísané v článku [JavaScript a AJAX](29-JavaScript-a-AJAX).

