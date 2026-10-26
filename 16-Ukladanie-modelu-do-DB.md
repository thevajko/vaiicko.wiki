# Ukladanie dát modelu do DB

Hodnoty atribútov modelu, ktorý chcete do DB uložiť, je možné získať napr. z HTML formulára. Hodnoty odoslané z formulára sú dostupné pomocou inštancie triedy
`Request`, ktorú dostane akcia kontroléra ako parameter, a jej metódy `value()` (je to rovnaká metóda, ako sa používa pri čítaní URL _GET_ parametrov). Metóda
nerozlišuje, či boli hodnoty z formulára poslané metódou _GET_, alebo _POST_.

## Pridanie nového modelu

Model je potrebné najskôr vytvoriť a potom do jeho atribútov priradiť hodnoty napr. z formulára. Keď máme vytvorený model a hodnoty jeho atribútov sú
naplnené, je možné model uložiť do DB. Na to slúži metóda `save()`. Metóda použije SQL príkaz `INSERT`. Celý postup je uvedený na nasledovnom príklade 
(úryvok z akcie kontroléra `PostController`, ktorá má parameter `Request $request`):

```php
$post = new Post();
$post->setText($request->value('text'));
$post->save();
```

Po uložení nového modelu framework do atribútu s primárnym kľúčom automaticky doplní hodnotu, ktorú vygeneroval DB server (`AUTO_INCREMENT`).

### Naplnenie modelu z formulára metódou setFromRequest()

Ak sa názvy prvkov formulára zhodujú s názvami atribútov modelu, môžete namiesto volania jednotlivých _set_ metód použiť metódu `setFromRequest()`.
Tá naplní atribúty modelu hodnotami parametrov s rovnakým názvom (z _POST_, alebo z _GET_, ak nejde o _POST_ žiadosť).

Používateľ však môže do žiadosti pridať aj parametre, ktoré vo formulári nie sú (napr. autora príspevku). Preto musíte uviesť, ktoré atribúty
je možné takto nastaviť. Zoznam môžete uviesť v modeli v statickom atribúte `$fillable`:

```php
class Post extends Model
{
    protected static ?array $fillable = ['title', 'text']; // atribúty, ktoré môže nastaviť setFromRequest()

    protected ?int $id = null;
    protected ?string $title = null;
    protected ?string $text = null;
    protected ?int $userId = null;  // autora nastavuje kontrolér, nie formulár
}
```

```php
$post = new Post();
$post->setFromRequest($request);           // nastaví len title a text
$post->setUserId($this->user->getId());
$post->save();
```

Alebo zoznam pošlete priamo pri volaní (má prednosť pred `$fillable`):

```php
$post->setFromRequest($request, ['title', 'text']);
```

Metóda `setFromRequest()` dodržiava tieto pravidlá:

* Ak nie je uvedený zoznam povolených atribútov, vyhodí výnimku. Toto správanie určuje konfiguračná konštanta `MODEL_REQUIRE_FILLABLE` (štandardne
  `true`). Ak ju nastavíte na `false`, bez zoznamu sa nastavia všetky atribúty, čo neodporúčame.
* Nikdy nenastaví primárny kľúč. Pri úprave záznamu preto model najskôr načítajte metódou `getOne()` a až potom zavolajte `setFromRequest()`.
* Nenastaví statické atribúty ani hodnoty, ktoré sú poľom (napr. parameter `title[]=...`).
* Parametre, ktoré v žiadosti nie sú (napr. nezaškrtnuté zaškrtávacie pole), nezmení.
* Hodnoty nijako nekontroluje. Ak do atribútu typu `?int` príde text, ktorý nie je číslo (alebo prázdny reťazec), PHP vyhodí chybu. Číselné atribúty
  preto radšej nastavujte cez _set_ metódy po kontrole hodnoty a po volaní `setFromRequest()` vždy vykonajte validáciu.

> __Pozor!__ Framework hodnoty pred uložením nijako nekontroluje. Kontrolu (validáciu) údajov od používateľa musíte vykonať sami ešte pred volaním
> `save()`. Ako na to, sa dozviete v článku [Spracovanie formulárov](20-Spracovanie-formulárov).

## Ukladanie zmien v modeli

Ak potrebujete zmeniť hodnoty modelu v DB tabuľke, musíte použiť mierne odlišný postup. Model, ktorý chcete zmeniť, najskôr načítate z DB, aby ste naplnili jeho
atribúty hodnotami z DB. Potom zmeníte atribúty, ktoré potrebujete a celý model uložíte rovnakou metódou `save()` ako pri vkladaní nového modelu. Teraz však 
metóda použije SQL príkaz `UPDATE`. Tu je ukážka kódu:

```php
$id = (int)$request->value('id'); // pre istotu pretypujte vstup od používateľa na int
$post = Post::getOne($id);
$post->setText($request->value('text'));
$post->save();
```

> __Poznámka:__ Ako framework vie, či má ukladať nový záznam, alebo zmeniť existujúci, keď volá rovnakú metódu `save()`? Na tento účel používa privátny atribút 
> `$_dbId` v triede `Framework\Core\Model`, ktorý sa nastaví pri načítaní modelu z DB.

### Kontrola, či záznam v DB existuje

Keďže parameter `id` prichádza od používateľa, ktorý s ním môže manipulovať, aplikácia by sa mala vysporiadať so situáciou, že záznam, ktorý sa používateľ
pokúša zmeniť, neexistuje. Na korektnú detekciu stačí zistiť, či metóda `getOne()` vrátila inštanciu modelu, alebo hodnotu `null`. Obsluha chyby je potom
jednoduchá (kontrolu je potrebné vykonať ešte pred prácou s modelom):

```php
use Framework\Http\HttpException;

// ...

$post = Post::getOne($id);
if (is_null($post)) {
    throw new HttpException(404); // Not found
}
```

> __Pozor!__ Názov triedy `HttpException` píšte presne takto. PHP síce pri názvoch tried nerozlišuje veľké a malé písmená, ale súbor s triedou sa
> v OS Linux (aj v _Docker_ kontajneri) pri inom zápise (napr. `HTTPException`) nenájde.

Viac o spôsobe ošetrovania chýb vo frameworku sa dozviete v článku [Ošetrovanie chýb](23-Ošetrovanie-chýb).

## Chyby pri ukladaní

Ak databázový server odmietne príkaz vykonať (napr. hodnota porušuje obmedzenie `UNIQUE` alebo cudzí kľúč), metóda `save()` vyhodí výnimku. Pôvodná
výnimka `PDOException` s kódom chyby databázy je dostupná metódou `getPrevious()`. Ak chcete takúto situáciu oznámiť používateľovi, výnimku zachyťte:

```php
try {
    $user->save();
} catch (\Exception $e) {
    $pdoException = $e->getPrevious();
    if ($pdoException instanceof \PDOException && $pdoException->errorInfo[1] == 1062) { // 1062 = duplicitná hodnota
        $errors[] = 'Používateľ s týmto loginom už existuje.';
    } else {
        throw $e;
    }
}
```

Lepšie je však takýmto chybám predchádzať kontrolou pred uložením, napr. `` User::getCount('`login` = ?', [$login]) > 0 ``.

## Transakcie

Ak potrebujete uložiť viacero modelov naraz a chcete, aby sa uložili buď všetky, alebo žiadny, použite transakciu. Spojenie na databázu získate metódou
`Connection::getInstance()` (trieda `Framework\DB\Connection`), ktorá sprístupňuje metódy triedy `PDO`:

```php
$db = Connection::getInstance();
$db->beginTransaction();
try {
    $order->save();
    foreach ($items as $item) {
        $item->setOrderId($order->getId());
        $item->save();
    }
    $db->commit();
} catch (\Exception $e) {
    $db->rollBack();
    throw $e;
}
```

