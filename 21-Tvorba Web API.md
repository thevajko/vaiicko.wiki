# Tvorba Web API

## Poslanie JSON dát na klienta

Ak má byť odpoveď z nejakej akcie kontroléra vo formáte __JSON__, môžete na jej vytvorenie použiť pripravenú triedu `JsonResponse`, prípadne _helper_
metódu `json()`, ktorá je implementovaná v triede `AControllerBase`. Z dát, ktoré metóde pošlete formou parametra, framework s pomocou PHP
funkcie `json_encode()` vytvorí JSON reprezentáciu a túto potom odošle na klienta ako odpoveď. Ak napr. potrebujete vytvoriť objekt, ktorý chcete poslať ako
JSON reprezentáciu, môžete využiť PHP prázdnu generickú triedu `StdClass` a dynamicky definovať jej atribúty bez nutnosti deklarovania triedy.

```php
$object = new StdClass();
$object->foo = 'bar';

return $this->json($object);
```

## Vytvorenie JSON reprezentácie modelu

Každá trieda modelu, ktorá dedí z framework triedy `Model`, implementuje rozhranie `JsonSerializable` (jeho jedinú metódu `jsonSerialize()`). Ak PHP
funkcii `json_encode()` pošlete ako parameter inštanciu modelu (alebo pole inštancií modelu), táto metóda sa zavolá. Metóda z modelu na základe jeho atribútov (
okrem atribútu `$_dbId`) vytvorí JSON reprezentáciu.

```php
  $message = new Message();
  $message->setMessage('Ahoj');
  $message->setAuthor('Patrik');

  return $this->json($message);
```

> __Poznámka:__ Ak Vám tento spôsob vytvorenia JSON nevyhovuje (napr. niektoré atribúty chcete vynechať, alebo iné doplniť), môžete si vo svojom modeli
> implementovať vlastnú metódu `jsonSerialize()`.

## Prijatie JSON dát z klienta

Ak klient (napr. skript v jazyku JavaScript) pošle dáta vo formáte JSON, framework ich dokáže spracovať zavolaním metódy `getRawBodyJSON()` z triedy
`Request`. Metóda vytvorí z dát (pomocou funkcie `json_decode()`) príslušné dátové štruktúry v jazyku PHP, s ktorými môžete potom pracovať.

```php
$data = $this->request()->getRawBodyJSON();
```

> __Poznámka:__ JSON dáta musí klient poslať v tele žiadosti, napr. metódou `JSON.stringify(data)`.
