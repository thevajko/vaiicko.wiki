# Tvorba vlastného modelu

Ak chcete, aby vaša aplikácia spolupracovala s databázou, je potrebné si vytvoriť __model__. Model predstavuje entitu, ktorá má zvyčajne
reprezentáciu v databáze vo forme __tabuľky__. Jedna aplikácia zvyčajne obsahuje viacero modelov a aj v databáze sa bude nachádzať viacero DB tabuliek.

## Ako si vytvoriť vlastný model

Súbor s triedou modelu je potrebné umiestniť do adresára `App\Models`. Ak chcete, aby model mal schopnosť čítať a zapisovať z/do databázy, je potrebné, aby
mal ako predka triedu `App\Core\Model`. Trieda modelu musí spĺňať tieto požiadavky:

* Model musí mať konštruktor bez parametrov (alebo žiadny),
* atribúty modelov musia byť označené `protected`,
* všetky atribúty sa musia volať rovnako ako sú nazvané zodpovedajúce stĺpce v DB tabuľke.

Ďalšie konvencie nie sú povinné, ale značne vám zjednodušia prácu s modelom:

* Atribút modelu predstavujúci primárny kľúč je vhodné pomenovať `id`, v DB tabuľke by mal byť primárny kľúč označený atribútom  `autoincrement`, ak sa atribút
  primárneho kľúča volá inak, je potrebné v modeli prekryť metódu `getPkColumnName()`,
* názov triedy by mal byť v angličtine a v jednotnom čísle,
* názov tabuľky v DB by mal byť v angličtine, v množnom čísle a malými písmenami, potom je framework schopný automaticky prepojiť model a DB tabuľku,
* ak si pomenujete model alebo tabuľku svojím názvom, je nutné v modeli prekryť metódu vracajúcu meno tabuľky `getTableName()`.

> __Poznámka:__ Model nemusí nutne spolupracovať s databázou. Potom ani nemusí mať predka `App\Core\Model`.

Model by mal obsahovať všetky atribúty a ich _get_ a _set_ metódy. Okrem toho môže obsahovať ďalšie metódy, ktorých úlohou je pripraviť dáta pre
aplikačnú logiku kontroléra. Nemal by však obsahovať žiadnu aplikačnú logiku! Jednoduchú triedu je možné nájsť v nasledovnom príklade:

```php
<?php

namespace App\Models;

use App\Core\Model;

class Post extends Model
{

    protected ?int $id = null;
    protected ?string $text;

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
> (ak má primárny kľúč v DB tabuľke nastavený atribút `autoincrement`).

## Práca s modelom v kontroléri

Všetky operácie s modelom by sa mali vykonávať v samostatnom kontroléri určenom pre daný model. Preto je napríklad vhodné, aby model `Post` mal svoj
kontrolér `PostController`, ktorý bude obsahovať všetku aplikačnú logiku spojenú s týmto modelom.

> __Poznámka:__ Nezabudnite, že aplikačnú logiku by ste mali v architektúre MVC vždy riešiť vo vrstve kontrolérov!