# Tvorba vlastného modelu

Ak chcete, aby vaša aplikácia spolupracovala s databázou, je potrebné si vytvoriť __model__. Model predstavuje entitu, ktorá má zvyčajne
reprezentáciu v databáze vo forme __tabuľky__. Jedna aplikácia zvyčajne obsahuje viacero modelov a aj v databáze sa bude nachádzať viacero DB tabuliek.

## Ako si vytvoriť vlastný model

Súbor s triedou modelu je potrebné umiestniť do adresára `App/Models` (menný priestor `App\Models`). Ak chcete, aby model mal schopnosť čítať a zapisovať
z/do databázy, je potrebné, aby mal ako predka triedu `Framework\Core\Model`. Trieda modelu musí spĺňať tieto požiadavky:

* Model musí mať konštruktor bez parametrov (alebo žiadny),
* atribúty modelov musia byť označené `protected` (alebo `public`), atribúty označené `private` framework nedokáže uložiť do DB,
* pre __každý__ stĺpec DB tabuľky musí model obsahovať atribút s rovnakým názvom. Ak v tabuľke existuje stĺpec, ku ktorému v modeli nie je atribút,
  framework pri načítaní dát vyhodí výnimku so zoznamom chýbajúcich atribútov.

Ďalšie konvencie nie sú povinné, ale značne vám zjednodušia prácu s modelom:

* Atribút modelu predstavujúci primárny kľúč je vhodné pomenovať `id`, v DB tabuľke by mal byť primárny kľúč označený atribútom `AUTO_INCREMENT`,
* názov triedy by mal byť v angličtine a v jednotnom čísle,
* názov tabuľky v DB by mal byť v angličtine, v množnom čísle a malými písmenami (napr. model `Post` a tabuľka `posts`), potom je framework schopný
  automaticky prepojiť model a DB tabuľku.

> __Poznámka:__ Model nemusí nutne spolupracovať s databázou. Potom ani nemusí mať predka `Framework\Core\Model`.

Model by mal obsahovať všetky atribúty a ich _get_ a _set_ metódy. Okrem toho môže obsahovať ďalšie metódy, ktorých úlohou je pripraviť dáta pre
aplikačnú logiku kontroléra. Nemal by však obsahovať žiadnu aplikačnú logiku! Jednoduchú triedu je možné nájsť v nasledovnom príklade:

```php
<?php

namespace App\Models;

use Framework\Core\Model;

class Post extends Model
{
    protected ?int $id = null;
    protected ?string $text = null;

    public function getId(): ?int
    {
        return $this->id;
    }

    public function getText(): ?string
    {
        return $this->text;
    }

    public function setText(string $text): void
    {
        $this->text = $text;
    }
}
```

> __Poznámka:__ `setId()` metódu zvyčajne nevytvárate, pretože o vkladanie správnej hodnoty do tohto atribútu sa stará DB server pri vkladaní modelu do DB, 
> (ak má primárny kľúč v DB tabuľke nastavený atribút `AUTO_INCREMENT`).

> __Pozor!__ Typované atribúty inicializujte (napr. `= null`). Ak by ste napr. pri novom modeli čítali neinicializovaný atribút, PHP vyhodí chybu.

## Odlišné názvy tabuliek a stĺpcov

Ak sa názov tabuľky, primárneho kľúča alebo stĺpcov líši od konvencií, môžete ich v modeli nastaviť pomocou statických atribútov:

```php
class Post extends Model
{
    protected static ?string $tableName = 'blog_posts';      // názov DB tabuľky
    protected static ?string $primaryKey = 'post_id';        // názov stĺpca s primárnym kľúčom
    protected static array $columnsMap = [                   // mapovanie: stĺpec v DB => atribút modelu
        'post_id' => 'id',
        'created_at' => 'createdAt',
    ];

    protected ?int $id = null;
    protected ?string $text = null;
    protected ?string $createdAt = null;
}
```

Ak v DB používate názvy stĺpcov v tvare `snake_case` (napr. `created_at`) a v modeloch `camelCase` (napr. `createdAt`), nemusíte mapovanie uvádzať pre
každý stĺpec. Stačí v súbore `App/Configuration.php` nastaviť konštantu `DB_CONVENTIONS_CLASS` na `Framework\DB\SnakeConventions::class`.

## Práca s modelom v kontroléri

Všetky operácie s modelom by sa mali vykonávať v samostatnom kontroléri určenom pre daný model. Preto je napríklad vhodné, aby model `Post` mal svoj
kontrolér `PostController`, ktorý bude obsahovať všetku aplikačnú logiku spojenú s týmto modelom.

> __Poznámka:__ Nezabudnite, že aplikačnú logiku by ste mali v architektúre MVC vždy riešiť vo vrstve kontrolérov!
