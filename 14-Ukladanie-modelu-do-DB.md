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

> __Poznámka:__ Ak sa názvy prvkov formulára zhodujú s názvami atribútov modelu, môžete namiesto volania jednotlivých _set_ metód použiť metódu
> `$post->setFromRequest($request)`, ktorá naplní všetky atribúty s rovnakým názvom. Dajte si však pozor, používateľ môže takto nastaviť aj atribúty,
> ktoré by meniť nemal (napr. `id` alebo autora príspevku).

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

Viac o spôsobe ošetrovania chýb vo frameworku sa dozviete v článku [Ošetrovanie chýb](18-Ošetrovanie-chýb).
