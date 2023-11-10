# Tvorba vlastného modelu

Ak chcete, aby Vaša aplikáciaspolupracovala s databázou, je potrebné si vytvoriť __model__. Model predstavuje entitu, ktoré má zvyčajne
reprezentáciu v databáze vo forme __tabuľky__. Jedna aplikácia zvyčajne obsahuje viacero modelov a aj databáze sa bude nachádzať viacero DB tabuliek.

## Ako si vytvoriť vlastný model

Model je trieda, ktorú je potrebné umiestniť do adresára `App\Models`. Ak chcete, aby model mal schopnosť čítať a zapisovať z/do databázy, je potrebné, aby
mal predka `App\Core\Model`. Trieda modelu musí spĺňať tieto požiadavky:

* Model musí mať konštruktor bez parametrov (alebo žiadny),
* atribúty modelov musia byť označené `protected`,
* všetky atribúty sa musia volať rovnako ako sú nazvané zodpovedajúce stĺpce v DB tabuľke.

Ďalšie konvencie nie sú povinné, ale značne Vám zjednodušia prácu s modelom:

* Atribút modelu predstavujúci primárny kľúč je vhodné pomenovať `id`, v DB tabuľke by mal byť primárny kľúč označený atribútom  `autoincrement`, ak sa atribút
  primárneho kľúča volá inak, je potrebné v modeli prekryť metódu `getPkColumnName()`,
* názov triedy by mal byť v angličtine a v jednotnom čísle,
* názov tabuľky v DB by mal byť v angličtine a v množnom čísle malými písmenami, potom je framework schopný automaticky prepojiť model a DB tabuľku,
* ak si pomenujete model alebo tabuľku svojím názvom, potom je nutné v modeli prekryť metódu vracajúcu meno tabuľky `getTableName()`.

> Poznámka: Model nemusí nutne spolupracovať s databázou. Potom ani nemusí mať predka `App\Core\Model`.

Model by mal obsahovať všetky atribúty a ich _get_ a _set_ metódy. Okrem toho môže obsahovať daľšie metódy, ktorých úlohou je pripraviť dáta pre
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

> Poznámka: `setId()` metódu zvyčajne vytvárame, pretože o vkladanie správnej hodnoty do tohto atribútu sa stará DB server pri vkladaní modelu do DB.

## Práca s modelom v kontroléri

Všetky operácie s modelom by sa mali vykonávať v samostatnom kontroléri určenom pre daný model. Preto je napríklad vhodné, aby model `Post` mal svoj
kontrolér `PostController`, ktorý bude obsahovať všetku aplikačnú logiku spojenú s týmto modelom.

> Nezabudnite, že aplikačnú logiku by ste mali v architektúre MVC vždy riešiť vo vrstve kontrolérov!