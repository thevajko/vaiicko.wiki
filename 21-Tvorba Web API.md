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
Viac v článku [Ošetrovanie chýb](18-Ošetrovanie-chýb).

> __Poznámka:__ Ak akcia nemá vrátiť žiadne dáta (napr. po úspešnom zmazaní), môže vrátiť `new EmptyResponse()` (trieda
> `Framework\Http\Responses\EmptyResponse`), ktorá pošle prázdnu odpoveď so stavovým kódom _204 - No Content_. Stavový kód ľubovoľnej odpovede
> je možné zmeniť metódou `setStatusCode()`, napr. `return $this->json($post)->setStatusCode(201);`.
